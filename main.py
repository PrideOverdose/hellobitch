from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError
import os
import time

from database import Base
import models
from auth import get_current_admin
# --- ИСПРАВЛЕНИЕ: Убираем импорт support ---
from routers import profiles, auth, models as models_router

# --- НАСТРОЙКА ШАБЛОНОВ HTML ---
templates = Jinja2Templates(directory="templates")

# --- НАСТРОЙКА БАЗЫ ДАННЫХ ---
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")
engine = None
for _ in range(10):
    try:
        engine = create_engine(SQLALCHEMY_DATABASE_URL)
        engine.connect()
        print("✅ API successfully connected to the database.")
        break
    except OperationalError as e:
        print(f"❌ API failed to connect to db, retrying in 5 seconds... Error: {e}")
        time.sleep(5)

if not engine:
    print("CRITICAL: Could not connect to the database. Exiting.")
    exit(1)

Base.metadata.create_all(bind=engine)
os.makedirs("uploads", exist_ok=True)

# --- ПРИЛОЖЕНИЕ FASTAPI ---
app = FastAPI(title="The A-List API")

@app.get("/admin", response_class=HTMLResponse)
async def read_admin_panel(request: Request, user: str = Depends(get_current_admin)):
    return templates.TemplateResponse("admin.html", {"request": request})

# Подключаем все наши API маршруты
app.include_router(profiles.router)
# --- ИСПРАВЛЕНИЕ: Убираем роутер support ---
# app.include_router(support.router) 
app.include_router(auth.router)
app.include_router(models_router.router)

@app.get("/api/health", tags=["system"])
def health_check():
    """Проверка работоспособности API"""
    return {"status": "ok"}