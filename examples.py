#!/usr/bin/env python3
"""
Примеры использования API бота
Эти примеры показывают, как можно использовать компоненты бота программно
"""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)


async def example_vsegpt_client():
    """Пример использования VsGPT клиента"""
    from vsegpt_client import VsGPTClient

    client = VsGPTClient()

    posts = [
        "Сегодня вышла новая версия Python 3.13 с улучшениями производительности",
        "В Москве сейчас идёт снег",
        "Apple представила новый iPhone 16 Pro"
    ]

    print("=" * 50)
    print("Пример генерации комментариев:")
    print("=" * 50)

    for post in posts:
        comment = await client.generate_comment(post)
        print(f"\nПост: {post}")
        print(f"Комментарий: {comment}")


async def example_database():
    """Пример работы с базой данных"""
    import database

    database.init_database()

    user_id = 123456789

    account = database.create_account(
        user_id=user_id,
        phone="+79991234567",
        session_data="mock_session_data"
    )
    print(f"Создан аккаунт: {account.phone}")

    active_account = database.get_active_account(user_id)
    print(f"Активный аккаунт: {active_account.phone if active_account else 'None'}")

    task = database.create_task(user_id, account.id)
    print(f"Создана задача ID: {task.id}")

    channels = [
        {'id': 123, 'title': 'Python Channel'},
        {'id': 456, 'title': 'Tech News'}
    ]
    task.set_channels(channels)
    task.save()

    print(f"Выбранные каналы: {task.get_channels()}")

    database.log_comment(
        task_id=task.id,
        channel_id=123,
        post_id=1,
        comment_text="интересно",
        status="success"
    )

    stats = database.get_task_stats(task.id)
    print(f"Статистика задачи: {stats}")


async def example_user_account():
    """Пример работы с пользовательским аккаунтом (требует реальные credentials)"""
    from user_account import UserAccount

    print("\n" + "=" * 50)
    print("Пример работы с User Account")
    print("=" * 50)
    print("⚠️  Этот пример требует реального аккаунта в базе данных")
    print("Запустите бота и добавьте аккаунт через /add_account")


def example_config():
    """Пример работы с конфигурацией"""
    import config

    print("\n" + "=" * 50)
    print("Пример конфигурации:")
    print("=" * 50)

    print(f"BOT_TOKEN: {'✅ Установлен' if config.BOT_TOKEN else '❌ Не установлен'}")
    print(f"API_ID: {'✅ Установлен' if config.API_ID else '❌ Не установлен'}")
    print(f"API_HASH: {'✅ Установлен' if config.API_HASH else '❌ Не установлен'}")
    print(f"VSGPT_API_KEY: {'✅ Установлен' if config.VSGPT_API_KEY else '❌ Не установлен'}")
    print(f"DATABASE_PATH: {config.DATABASE_PATH}")
    print(f"Задержки комментариев: {config.MIN_COMMENT_DELAY}-{config.MAX_COMMENT_DELAY} сек")

    print(f"\nПромпт для генерации (первые 100 символов):")
    print(config.COMMENT_PROMPT[:100] + "...")


async def main():
    """Запуск всех примеров"""
    print("🚀 Примеры использования Telegram бота-траффера")
    print()

    example_config()

    print("\n" + "=" * 50)
    print("База данных:")
    print("=" * 50)
    await example_database()

    print("\n" + "=" * 50)
    print("VsGPT клиент:")
    print("=" * 50)
    print("⚠️  Требуется валидный VSGPT_API_KEY в .env")
    print("Раскомментируйте строку ниже для тестирования:")
    print("# await example_vsegpt_client()")

    await example_user_account()

    print("\n" + "=" * 50)
    print("✅ Примеры завершены!")
    print("=" * 50)


if __name__ == '__main__':
    asyncio.run(main())
