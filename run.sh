#!/bin/bash

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Файл .env не найден!"
    echo "Скопируйте .env.example в .env и заполните необходимые данные:"
    echo "  cp .env.example .env"
    echo "  nano .env"
    exit 1
fi

# Run the bot
echo "🚀 Запуск Telegram бота-траффера..."
python main.py
