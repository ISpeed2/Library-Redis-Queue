"""
app.py — Главное приложение: консольное меню демонстраций Redis Queue (RQ).

Запуск:
    pip install rq fakeredis
    python app.py

При наличии локального Redis можно выбрать реальное подключение.
По умолчанию используется fakeredis — не требует установки сервера.
"""

from core import get_connection
from logic import (
    demo_basic,
    demo_batch,
    demo_priorities,
    demo_errors,
    demo_full,
)


def show_menu():
    """Выводит главное меню демонстраций."""
    print("\n")
    print("=" * 50)
    print("  📋 RQ (Redis Queue) ДЕМОНСТРАЦИОННЫЙ ПРОЕКТ")
    print("=" * 50)
    print("  1. 📥  Базовая очередь задач")
    print("  2. 📦  Пакетная постановка задач")
    print("  3. 🔝  Приоритетные очереди")
    print("  4. ❗  Обработка ошибок")
    print("  5. 🚀  Полная демонстрация всех возможностей")
    print("  0. ❌  Выход")
    print("-" * 50)
    print("  Выберите пункт (0–5): ", end="")


def select_connection():
    """
    Предлагает пользователю выбрать тип подключения к Redis.

    Returns:
        Объект подключения (FakeRedis или Redis).
    """
    print("\n  Выберите режим подключения:")
    print("  1 — fakeredis (без сервера, рекомендуется для демонстрации)")
    print("  2 — реальный Redis (localhost:6379)")
    choice = input("  Ваш выбор (1/2): ").strip()

    use_fake = (choice != '2')
    try:
        return get_connection(use_fake=use_fake)
    except Exception as e:
        print(f"\n  ⚠️  Не удалось подключиться: {e}")
        print("  Переключаемся на fakeredis...")
        return get_connection(use_fake=True)


def main():
    """Главный цикл приложения."""
    print("\n  Добро пожаловать в демонстрационный стенд RQ!")
    print("  RQ — библиотека Python для очередей задач на базе Redis.")

    connection = select_connection()

    while True:
        show_menu()
        raw = input().strip()

        try:
            choice = int(raw)
        except ValueError:
            print("  ⚠️  Неверный ввод. Введите число от 0 до 5.")
            continue

        if choice == 0:
            print("\n  До свидания!\n")
            break
        elif choice == 1:
            demo_basic(connection)
        elif choice == 2:
            demo_batch(connection)
        elif choice == 3:
            demo_priorities(connection)
        elif choice == 4:
            demo_errors(connection)
        elif choice == 5:
            demo_full(connection)
        else:
            print("  ⚠️  Выберите число от 0 до 5.")


if __name__ == "__main__":
    main()
