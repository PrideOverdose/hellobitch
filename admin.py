from sqladmin import ModelView
from models import Profile

# Описываем, как будет выглядеть раздел управления Анкетами
class ProfileAdmin(ModelView, model=Profile):
    # Название в меню
    name = "Анкета"
    name_plural = "Анкеты"
    icon = "fa-solid fa-user-check" # Иконка

    # Какие колонки показывать в общем списке анкет
    column_list = [
        Profile.id, 
        Profile.name, 
        Profile.city, 
        Profile.is_active, # <-- Статус "Одобрено"
        Profile.is_verified
    ]

    # Какие поля можно редактировать при открытии анкеты
    form_columns = [
        Profile.name,
        Profile.city,
        Profile.age,
        Profile.height_cm,
        Profile.weight_kg,
        Profile.bust_size,
        Profile.hips_size,
        Profile.description,
        
        # --- Секция для управления ---
        "Управление статусами", # Это просто заголовок
        Profile.is_active,      # Галочка "Одобрено к публикации"
        Profile.is_verified,
        Profile.is_vip,

        # --- Секция для заметок ---
        "Заметки администратора",
        Profile.admin_comment,  # <-- Твое поле для комментариев
        Profile.tags            # <-- Твое поле для меток
    ]

    # Какие поля показывать в режиме просмотра (нередактируемые детали)
    column_details_list = [
        Profile.id,
        Profile.name,
        Profile.verification_image_path, # <-- Здесь будет путь к фото для верификации
        Profile.admin_comment,
        Profile.tags
    ]