# 📚 Библиотека — веб-приложение на Flask

Приложение для управления базой данных библиотеки: должности, сотрудники, книги, экземпляры, пользователи, выдачи и штрафы. Реализовано на Flask + SQLAlchemy с поддержкой экспорта в PDF и Excel.

## 📋 Требования

- Python 3.10+
- PostgreSQL 13+ (или другая СУБД, поддерживаемая SQLAlchemy)
- pip

## 🗄️ 1. Подключение базы данных

Приложение использует переменные окружения из файла `.env` в корне проекта.

### Параметры подключения

| Параметр | Значение (пример) |
|----------|-------------------|
| Хост | `localhost` |
| Порт | `5432` |
| Имя базы | `library_db` |
| Пользователь | `library_user` |
| Пароль | `library_pass` |

### Строка подключения

```
postgresql+psycopg2://library_user:library_pass@localhost:5432/library_db
```

### Создание файла `.env`

Скопируйте пример и подставьте свои значения:

```bash
cp .env.example .env
```

Содержимое `.env`:

```env
DATABASE_URL=postgresql+psycopg2://library_user:library_pass@localhost:5432/library_db
SECRET_KEY=change-me-to-random-string
```

### Создание базы и пользователя PostgreSQL

```sql
CREATE USER library_user WITH PASSWORD 'library_pass';
CREATE DATABASE library_db OWNER library_user;
GRANT ALL PRIVILEGES ON DATABASE library_db TO library_user;
```

### Установка зависимостей

```bash
pip install -r requirements.txt
```

`requirements.txt`:

```
Flask
Flask-SQLAlchemy
psycopg2-binary
python-dotenv
openpyxl
reportlab
```

## 🏗️ 2. Создание таблиц

Таблицы создаются автоматически при первом запуске приложения через `db.create_all()`.

**Файл:** `app.py` (блок `if __name__ == '__main__':`)

**Команда:**

```bash
python app.py
```

При старте выполняется:

```python
with app.app_context():
    db.create_all()
```

После этого в базе появятся таблицы: `position`, `employee`, `book`, `book_copy`, `library_user`, `loan`, `fine`.

> ⚠️ Если нужно пересоздать таблицы с нуля — удалите их вручную в PostgreSQL и запустите `python app.py` снова.

## 🚀 3. Запуск приложения

```bash
python app.py
```

Приложение будет доступно по адресу:

```
http://127.0.0.1:5000
```

### Разделы приложения

| Раздел | URL |
|--------|-----|
| Главная | `/` |
| Должности | `/positions` |
| Сотрудники | `/employees` |
| Книги | `/books` |
| Экземпляры | `/book_copies` |
| Пользователи | `/users` |
| Выдачи | `/loans` |
| Штрафы | `/fines` |

### Экспорт данных

Для каждой таблицы доступен экспорт всех записей:

- **PDF:** `/export/<table>/pdf`
- **Excel:** `/export/<table>/xlsx`

Пример: `/export/books/xlsx`

## 📁 Структура проекта

```
.
├── app.py              # Маршруты и логика приложения
├── models.py           # Модели SQLAlchemy
├── .env                # Переменные окружения (не коммитить!)
├── requirements.txt    # Зависимости
├── static/
│   └── style.css       # Стили
└── templates/
    ├── base.html       # Базовый шаблон
    ├── index.html      # Главная
    ├── list.html       # Список записей
    └── form.html       # Форма добавления/редактирования
```

## ⚠️ Примечания

- Файл `.env` добавьте в `.gitignore` — он содержит секреты.
