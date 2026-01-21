#!/bin/bash

echo "=========================================="
echo "Telegram Bot-Траффер MVP - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Проверка версии Python..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 не найден. Установите Python 3.10 или выше."
    exit 1
fi

# Create virtual environment
echo ""
echo "Создание виртуального окружения..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Не удалось создать виртуальное окружение."
    exit 1
fi

echo "✅ Виртуальное окружение создано"

# Activate virtual environment
echo ""
echo "Активация виртуального окружения..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Установка зависимостей..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Не удалось установить зависимости."
    exit 1
fi

echo "✅ Зависимости установлены"

# Create sessions directory
echo ""
echo "Создание директории для сессий..."
mkdir -p sessions
echo "✅ Директория sessions создана"

# Create .env if not exists
if [ ! -f .env ]; then
    echo ""
    echo "Создание файла .env..."
    cp .env.example .env
    echo "✅ Файл .env создан"
    echo ""
    echo "⚠️  ВАЖНО: Отредактируйте файл .env и добавьте:"
    echo "   - BOT_TOKEN (получить у @BotFather)"
    echo "   - API_ID и API_HASH (получить на https://my.telegram.org)"
    echo "   - VSGPT_API_KEY (ваш ключ VsGPT API)"
else
    echo ""
    echo "ℹ️  Файл .env уже существует, пропускаю..."
fi

# Display next steps
echo ""
echo "=========================================="
echo "✅ Установка завершена!"
echo "=========================================="
echo ""
echo "Следующие шаги:"
echo ""
echo "1. Отредактируйте файл .env:"
echo "   nano .env"
echo ""
echo "2. Активируйте виртуальное окружение:"
echo "   source venv/bin/activate"
echo ""
echo "3. Запустите бота:"
echo "   python main.py"
echo ""
echo "4. Откройте вашего бота в Telegram и отправьте /start"
echo ""
echo "Документация:"
echo "  - README.md - Общая информация"
echo "  - USAGE.md - Руководство пользователя"
echo "  - DEVELOPMENT.md - Руководство разработчика"
echo ""
