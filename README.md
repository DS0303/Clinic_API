# 1. Клонировать
git clone https://github.com/DS0303/Clinic_API.git
cd clinic-api

# 2. Создать виртуальное окружение
python -m venv venv
venv\Scripts\activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Настроить БД (PostgreSQL)
Изменить в clinic/settings.py:
DATABASES -> NAME, USER, PASSWORD

# 5. Миграции
python manage.py migrate

# 6. Создать суперюзера
python manage.py createsuperuser

# 7. Запустить
python manage.py runserver