# 🚀 Быстрый старт - 5 минут

## Шаг 1: Установка (2 минуты)

```bash
# Клонировать и войти в директорию
git clone <your-repo-url>
cd telegram-bot-traffer

# Запустить автоматическую установку
./setup.sh
```

## Шаг 2: Настройка (2 минуты)

### 2.1 Создать Telegram бота

1. Найти в Telegram: **@BotFather**
2. Отправить: `/newbot`
3. Следовать инструкциям
4. Скопировать токен

### 2.2 Получить Telegram API ключи

1. Открыть: https://my.telegram.org
2. Войти → API development tools
3. Создать приложение
4. Скопировать `api_id` и `api_hash`

### 2.3 Получить VsGPT ключ

1. Зарегистрироваться: https://api.vsegpt.ru
2. Получить API ключ

### 2.4 Заполнить .env

```bash
nano .env
```

Минимальная конфигурация:
```env
BOT_TOKEN=your_bot_token_from_botfather
API_ID=your_api_id
API_HASH=your_api_hash
VSGPT_API_KEY=your_vsgpt_key
```

## Шаг 3: Запуск (1 минута)

```bash
# Активировать окружение
source venv/bin/activate

# Запустить бота
python main.py
```

Или:
```bash
./run.sh
```

## Шаг 4: Использование

### В Telegram:

1. Найти вашего бота
2. Отправить: `/start`
3. Отправить: `/add_account`
4. Ввести номер телефона: `+79991234567`
5. Ввести код из Telegram
6. Отправить: `/new_task`
7. Выбрать "Комментирование"
8. Выбрать каналы
9. Нажать "Начать комментирование"

✅ Готово! Бот начнет комментировать посты.

## Проверка работоспособности

```bash
# Тест конфигурации
python test_config.py
```

## Что дальше?

- 📖 Полная документация: `README.md`
- 👤 Руководство пользователя: `USAGE.md`
- 💻 Руководство разработчика: `DEVELOPMENT.md`
- ❓ Частые вопросы: `FAQ.md`

## Структура проекта

```
.
├── main.py              # 🚀 Точка входа
├── config.py            # ⚙️  Конфигурация
├── database.py          # 💾 База данных
├── telegram_bot.py      # 🤖 Bot API (Aiogram)
├── user_account.py      # 👤 User Bot (Telethon)
├── vsegpt_client.py     # 🧠 AI клиент
├── requirements.txt     # 📦 Зависимости
├── .env                 # 🔐 Секреты
├── setup.sh             # 🛠️  Установка
└── run.sh               # ▶️  Запуск
```

## Основные команды

| Команда | Описание |
|---------|----------|
| `python main.py` | Запуск бота |
| `python test_config.py` | Проверка настроек |
| `./setup.sh` | Автоматическая установка |
| `./run.sh` | Быстрый запуск |

## Помощь

🐛 Проблемы? Читайте: `FAQ.md`

📊 Логи: `bot.log`

💬 База данных: `bot_database.db` (SQLite)

---

**Удачи с траффиком! 🎉**
