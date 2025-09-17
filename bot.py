import os
import time
import asyncio
import traceback # <-- ДОБАВЛЯЕМ НОВЫЙ МОДУЛЬ
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.attributes import flag_modified

from database import Base
from models import SupportTicket

# --- DATABASE SETUP ---
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise Exception("DATABASE_URL is not set")

engine = None
for _ in range(10):
    try:
        engine = create_engine(DATABASE_URL)
        engine.connect()
        print("✅ Bot successfully connected to the database.")
        break
    except Exception as e:
        print(f"❌ Bot failed to connect to db, retrying in 5 seconds... Error: {e}")
        time.sleep(5)

if not engine:
    print("CRITICAL: Could not connect to the database. Exiting.")
    exit(1)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

async def post_init(application: Application) -> None:
    application.bot_data["db_session_factory"] = SessionLocal

# --- СИНХРОННАЯ ФУНКЦИЯ ДЛЯ РАБОТЫ С БД ---
def save_message_to_db(chat_id: int, username: str, text: str):
    Session = SessionLocal()
    db = Session()
    try:
        ticket = db.query(SupportTicket).filter_by(chat_id=chat_id).first()
        new_message = {"sender": "user", "text": text}

        if not ticket:
            ticket = SupportTicket(
                chat_id=chat_id,
                username=username,
                messages=[new_message]
            )
            db.add(ticket)
        else:
            if ticket.messages is None:
                ticket.messages = []
            ticket.messages.append(new_message)
            flag_modified(ticket, "messages")
        
        db.commit()
        print(f"✅ SUCCESS: Saved message from @{username} (chat_id: {chat_id})")
    except Exception as e:
        print(f"❌ ERROR inside save_message_to_db. Rolling back. Error: {e}")
        db.rollback()
        raise e
    finally:
        db.close()

# --- АСИНХРОННЫЕ ОБРАБОТЧИКИ БОТА ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Здравствуйте! Напишите ваше сообщение, и мы скоро ответим.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await asyncio.to_thread(
            save_message_to_db, 
            update.message.chat_id, 
            update.message.from_user.username, 
            update.message.text
        )
        await update.message.reply_text("Спасибо! Ваше сообщение принято в обработку.")
    except Exception as e:
        # --- УЛУЧШЕННОЕ ЛОГГИРОВАНИЕ ОШИБКИ ---
        error_details = traceback.format_exc()
        print(f"❌ CRITICAL ERROR in handle_message: {e}")
        print(error_details)
        # ------------------------------------
        await update.message.reply_text("Произошла ошибка при сохранении вашего сообщения. Попробуйте позже.")

def main() -> None:
    TOKEN = os.getenv("TELEGRAM_TOKEN")
    if not TOKEN:
        print("❌ Error: TELEGRAM_TOKEN environment variable not set!")
        return

    application = Application.builder().token(TOKEN).post_init(post_init).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Bot is starting...")
    application.run_polling()

if __name__ == "__main__":
    main()