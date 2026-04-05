"""
utils.py — Вспомогательные функции: задачи для постановки в очередь,
замер времени, форматированный вывод.

Все функции этого модуля предназначены для передачи в rq.Queue.enqueue().
Они выполняются в контексте воркера (или симулируются через SimpleWorker).
"""

import time
import math


# ──────────────────────────────────────────────
# Задачи для постановки в очередь
# ──────────────────────────────────────────────

def task_add(a: float, b: float) -> float:
    """
    Простая задача: сложение двух чисел.

    Args:
        a: Первое слагаемое.
        b: Второе слагаемое.

    Returns:
        Сумма a + b.
    """
    time.sleep(0.1)  # симуляция работы
    return a + b


def task_factorial(n: int) -> int:
    """
    Задача: вычисление факториала числа n.

    Args:
        n: Неотрицательное целое число.

    Returns:
        n!
    """
    time.sleep(0.15)
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def task_fibonacci(n: int) -> int:
    """
    Задача: вычисление n-го числа Фибоначчи (рекурсия, для демонстрации).

    Args:
        n: Индекс числа Фибоначчи.

    Returns:
        Число Фибоначчи F(n).
    """
    time.sleep(0.1)
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def task_slow(seconds: float) -> str:
    """
    Задача: имитирует долгую работу (sleep).

    Args:
        seconds: Время ожидания в секундах.

    Returns:
        Строка с подтверждением выполнения.
    """
    time.sleep(seconds)
    return f"Задача выполнена за {seconds:.1f} сек."


def task_failing() -> None:
    """
    Задача, которая всегда завершается с ошибкой.
    Используется для демонстрации обработки ошибок RQ.

    Raises:
        ValueError: Всегда.
    """
    time.sleep(0.1)
    raise ValueError("Намеренная ошибка для демонстрации!")


def task_priority(priority: str, value: int) -> str:
    """
    Задача для демонстрации приоритетных очередей.

    Args:
        priority: Название приоритета ('high', 'default', 'low').
        value:    Порядковый номер задачи.

    Returns:
        Строка с описанием выполненной задачи.
    """
    time.sleep(0.05)
    return f"[{priority.upper()}] задача #{value} выполнена"


# ──────────────────────────────────────────────
# Вспомогательные функции вывода
# ──────────────────────────────────────────────

def print_separator():
    """Печатает разделитель секций."""
    print("  " + "-" * 46)


def print_job_result(label: str, result: object):
    """
    Форматированный вывод результата задачи.

    Args:
        label:  Подпись задачи.
        result: Результат выполнения.
    """
    print(f"  ✔  {label}: {result}")


class Timer:
    """Простой таймер для замера времени выполнения."""

    def __init__(self):
        self._start = None

    def start(self):
        """Запускает таймер."""
        self._start = time.perf_counter()

    def elapsed(self) -> float:
        """Возвращает прошедшее время в секундах."""
        return time.perf_counter() - self._start

    def print_elapsed(self, label: str = "Время"):
        """Выводит прошедшее время."""
        print(f"  ⏱  {label}: {self.elapsed():.4f} сек.")
