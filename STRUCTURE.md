# 📂 Структура проекта

## Дерево файлов

```
telegram-bot-traffer/
│
├── 📄 Python модули (исходный код)
│   ├── main.py              # 🚀 Точка входа приложения
│   ├── config.py            # ⚙️  Конфигурация и константы
│   ├── database.py          # 💾 ORM модели и функции БД
│   ├── telegram_bot.py      # 🤖 Bot API (Aiogram handlers)
│   ├── user_account.py      # 👤 User Bot (Telethon управление)
│   ├── vsegpt_client.py     # 🧠 VsGPT API клиент
│   ├── test_config.py       # ✅ Тесты конфигурации
│   └── examples.py          # 📚 Примеры использования API
│
├── 📖 Документация
│   ├── README.md            # Основная документация
│   ├── QUICKSTART.md        # Быстрый старт (5 минут)
│   ├── USAGE.md             # Подробное руководство
│   ├── DEVELOPMENT.md       # Для разработчиков
│   ├── FAQ.md               # Частые вопросы
│   ├── PROJECT_SUMMARY.md   # Обзор проекта
│   └── STRUCTURE.md         # Этот файл
│
├── 🛠️  Скрипты
│   ├── setup.sh             # Автоматическая установка
│   └── run.sh               # Быстрый запуск
│
├── ⚙️  Конфигурация
│   ├── .env.example         # Пример переменных окружения
│   ├── .gitignore           # Git ignore правила
│   ├── requirements.txt     # Python зависимости
│   └── LICENSE              # MIT лицензия
│
└── 📁 Директории
    ├── sessions/            # Telethon session files
    ├── __pycache__/         # Python bytecode (автогенерация)
    └── .git/                # Git репозиторий
```

## Размеры и метрики

| Категория | Количество | Строк кода | Размер |
|-----------|------------|------------|--------|
| **Python модули** | 8 файлов | ~1200 строк | ~35 KB |
| **Документация** | 7 файлов | ~1500 строк | ~57 KB |
| **Скрипты** | 2 файла | ~100 строк | ~3 KB |
| **Конфигурация** | 4 файла | ~50 строк | ~2 KB |
| **ИТОГО** | **21 файл** | **~2850 строк** | **~97 KB** |

## Описание модулей

### main.py (802 bytes)
- Точка входа приложения
- Настройка логирования
- Создание директорий
- Запуск бота

### config.py (1.2 KB)
- Загрузка переменных окружения (.env)
- Константы (токены, API ключи)
- Промпт для генерации комментариев
- Настройки задержек

### database.py (3.1 KB)
- Peewee ORM модели
- Инициализация БД
- Helper функции (CRUD)
- Таблицы: accounts, tasks, comments_log

### telegram_bot.py (12 KB)
- Aiogram 3 handlers
- Команды: /start, /add_account, /new_task, /status, /help
- FSM (Finite State Machine)
- Inline keyboards
- Обработка callbacks

### user_account.py (7.2 KB)
- Telethon клиент
- Создание сессий (авторизация)
- Получение диалогов/каналов
- Получение постов
- Отправка комментариев
- Обработка задач

### vsegpt_client.py (2.0 KB)
- HTTP клиент для VsGPT API
- Генерация комментариев
- Обработка ошибок
- Fallback комментарии

### test_config.py (2.8 KB)
- Проверка импортов
- Проверка .env файла
- Проверка БД моделей
- Вывод результатов

### examples.py (4.5 KB)
- Примеры использования VsGPT клиента
- Примеры работы с БД
- Примеры конфигурации
- Демонстрация API

## Зависимости (requirements.txt)

```
aiogram==3.3.0        # Telegram Bot API framework
telethon==1.34.0      # Telegram User Bot (MTProto)
aiohttp==3.9.1        # Async HTTP client
python-dotenv==1.0.0  # .env файлы
peewee==3.17.0        # ORM для SQLite
cryptography==41.0.7  # Криптография для Telethon
```

## Workflow файлов

### Запуск приложения
```
main.py
  ↓
config.py (загрузка настроек)
  ↓
database.py (инициализация БД)
  ↓
telegram_bot.py (запуск бота)
```

### Добавление аккаунта
```
telegram_bot.py (команда /add_account)
  ↓
user_account.py (create_session)
  ↓
database.py (create_account)
```

### Создание задачи
```
telegram_bot.py (команда /new_task)
  ↓
user_account.py (get_dialogs)
  ↓
telegram_bot.py (показ каналов)
  ↓
user_account.py (process_commenting_task)
  ↓
vsegpt_client.py (generate_comment)
  ↓
user_account.py (send_comment)
  ↓
database.py (log_comment)
```

## Генерируемые файлы (runtime)

| Файл | Описание | В .gitignore |
|------|----------|--------------|
| `bot_database.db` | SQLite база данных | ✅ Да |
| `bot.log` | Лог файл | ✅ Да |
| `sessions/*.session` | Telethon сессии | ✅ Да |
| `.env` | Секретные данные | ✅ Да |
| `__pycache__/` | Python bytecode | ✅ Да |

## Документация - быстрый доступ

### Для пользователя
1. **Начать сейчас** → `QUICKSTART.md`
2. **Подробная инструкция** → `USAGE.md`
3. **Проблемы?** → `FAQ.md`

### Для разработчика
1. **Архитектура** → `DEVELOPMENT.md`
2. **API примеры** → `examples.py`
3. **Обзор проекта** → `PROJECT_SUMMARY.md`

### Общее
1. **README** → `README.md`
2. **Структура** → `STRUCTURE.md` (этот файл)

## Точки расширения

### Добавление новой команды
→ Редактировать: `telegram_bot.py`

### Добавление новой таблицы БД
→ Редактировать: `database.py`

### Изменение промпта AI
→ Редактировать: `config.py` → `COMMENT_PROMPT`

### Добавление нового типа задачи
→ Редактировать: `telegram_bot.py`, `user_account.py`

### Интеграция другого AI API
→ Редактировать: `vsegpt_client.py`

## Git ветки

- `main` - стабильная версия (продакшн)
- `feature/mvp-telegram-traffer-vsgpt` - текущая разработка (MVP)

## Лицензия

MIT License - см. `LICENSE`

---

📌 **Навигация:** [README](README.md) | [Quick Start](QUICKSTART.md) | [Usage](USAGE.md) | [Development](DEVELOPMENT.md) | [FAQ](FAQ.md)
