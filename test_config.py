#!/usr/bin/env python3

import sys
import os

def test_imports():
    print("Проверка импортов...")
    try:
        import config
        print("✅ config.py")
    except Exception as e:
        print(f"❌ config.py: {e}")
        return False

    try:
        import database
        print("✅ database.py")
    except Exception as e:
        print(f"❌ database.py: {e}")
        return False

    try:
        import vsegpt_client
        print("✅ vsegpt_client.py")
    except Exception as e:
        print(f"❌ vsegpt_client.py: {e}")
        return False

    try:
        import user_account
        print("✅ user_account.py")
    except Exception as e:
        print(f"❌ user_account.py: {e}")
        return False

    try:
        import telegram_bot
        print("✅ telegram_bot.py")
    except Exception as e:
        print(f"❌ telegram_bot.py: {e}")
        return False

    return True


def test_env():
    print("\nПроверка .env файла...")
    if not os.path.exists('.env'):
        print("⚠️  Файл .env не найден (это нормально для первого запуска)")
        print("   Скопируйте .env.example в .env и заполните данные")
        return True

    print("✅ Файл .env существует")
    return True


def test_database():
    print("\nПроверка структуры базы данных...")
    try:
        from database import Account, Task, CommentLog
        print("✅ Все модели определены корректно")
        return True
    except Exception as e:
        print(f"❌ Ошибка в моделях: {e}")
        return False


def main():
    print("=" * 50)
    print("Тест конфигурации Telegram бота-траффера")
    print("=" * 50)
    print()

    tests = [
        ("Импорты", test_imports),
        ("Конфигурация", test_env),
        ("База данных", test_database)
    ]

    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))

    print("\n" + "=" * 50)
    print("Результаты тестов:")
    print("=" * 50)

    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
        if not result:
            all_passed = False

    print()
    if all_passed:
        print("✅ Все тесты пройдены!")
        print("Бот готов к запуску: python main.py")
        return 0
    else:
        print("❌ Некоторые тесты не прошли")
        print("Проверьте ошибки выше")
        return 1


if __name__ == '__main__':
    sys.exit(main())
