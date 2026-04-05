"""
logic.py — Логика демонстраций возможностей Redis Queue (RQ).

Каждая функция демонстрирует конкретный аспект работы с RQ:
постановку задач, получение результатов, приоритеты, ошибки.
"""

from rq import Queue, SimpleWorker
from rq.job import Job

from core import create_queue, wait_for_job
from utils import (
    task_add, task_factorial, task_fibonacci,
    task_slow, task_failing, task_priority,
    print_separator, print_job_result, Timer
)


def _run_worker(queue: Queue):
    """
    Запускает SimpleWorker для выполнения всех задач в очереди.
    SimpleWorker выполняет задачи синхронно в том же процессе.

    Args:
        queue: Очередь задач RQ.
    """
    worker = SimpleWorker([queue], connection=queue.connection)
    worker.work(burst=True)


# ──────────────────────────────────────────────
# Демонстрация 1: Базовая очередь
# ──────────────────────────────────────────────

def demo_basic(connection):
    """
    Демонстрирует базовую постановку задач в очередь и получение результатов.

    Показывает: Queue.enqueue(), job.result, статусы задачи.
    """
    print("\n" + "=" * 50)
    print("  ДЕМО 1: Базовая очередь задач")
    print("=" * 50)
    print("  Ставим задачи в очередь → запускаем воркер → получаем результаты.\n")

    q = create_queue(connection)
    timer = Timer()

    # Постановка задач
    print("  📥 Постановка задач в очередь...")
    job1 = q.enqueue(task_add, 10, 25)
    job2 = q.enqueue(task_factorial, 7)
    job3 = q.enqueue(task_fibonacci, 15)
    print(f"  Задач в очереди: {len(q)}")
    print_separator()

    # Запуск воркера
    print("  ⚙️  Воркер выполняет задачи...")
    timer.start()
    _run_worker(q)
    timer.print_elapsed("Всё выполнено за")
    print_separator()

    # Результаты
    print("  📤 Результаты:")
    print_job_result("10 + 25", job1.result)
    print_job_result("7!     ", job2.result)
    print_job_result("F(15)  ", job3.result)


# ──────────────────────────────────────────────
# Демонстрация 2: Пакетная постановка задач
# ──────────────────────────────────────────────

def demo_batch(connection):
    """
    Демонстрирует пакетную постановку множества задач и мониторинг очереди.

    Показывает: len(queue), queue.job_ids, последовательное выполнение.
    """
    print("\n" + "=" * 50)
    print("  ДЕМО 2: Пакетная постановка задач")
    print("=" * 50)
    print("  Добавляем 10 задач одновременно и отслеживаем очередь.\n")

    q = create_queue(connection)

    print("  📥 Добавляем 10 задач вычисления факториала...")
    jobs = []
    for i in range(1, 11):
        job = q.enqueue(task_factorial, i)
        jobs.append(job)

    print(f"  Задач в очереди: {len(q)}")
    print(f"  ID первой задачи: {jobs[0].id[:16]}...")
    print_separator()

    print("  ⚙️  Воркер обрабатывает очередь...")
    timer = Timer()
    timer.start()
    _run_worker(q)
    timer.print_elapsed("Пакет выполнен за")
    print_separator()

    print("  📤 Результаты (n → n!):")
    for i, job in enumerate(jobs, 1):
        print_job_result(f"  {i:2d}!", job.result)


# ──────────────────────────────────────────────
# Демонстрация 3: Приоритетные очереди
# ──────────────────────────────────────────────

def demo_priorities(connection):
    """
    Демонстрирует работу с приоритетными очередями RQ.

    Показывает: именованные очереди 'high', 'default', 'low',
    порядок обработки при наличии нескольких очередей.
    """
    print("\n" + "=" * 50)
    print("  ДЕМО 3: Приоритетные очереди")
    print("=" * 50)
    print("  RQ поддерживает именованные очереди с разным приоритетом.\n")

    q_high    = create_queue(connection, 'high')
    q_default = create_queue(connection, 'default')
    q_low     = create_queue(connection, 'low')

    # Добавляем задачи в обратном порядке приоритета
    print("  📥 Добавляем задачи во все три очереди...")
    jobs_low  = [q_low.enqueue(task_priority, 'low', i)    for i in range(1, 4)]
    jobs_def  = [q_default.enqueue(task_priority, 'default', i) for i in range(1, 4)]
    jobs_high = [q_high.enqueue(task_priority, 'high', i)  for i in range(1, 4)]

    print(f"  high:    {len(q_high)} задачи")
    print(f"  default: {len(q_default)} задачи")
    print(f"  low:     {len(q_low)} задачи")
    print_separator()

    # Воркер обрабатывает в порядке: high → default → low
    print("  ⚙️  Воркер обрабатывает очереди в порядке приоритета...")
    for q in [q_high, q_default, q_low]:
        worker = SimpleWorker([q], connection=connection)
        worker.work(burst=True)

    print_separator()
    print("  📤 Порядок выполнения:")
    for job in jobs_high:
        print_job_result("  ", job.result)
    for job in jobs_def:
        print_job_result("  ", job.result)
    for job in jobs_low:
        print_job_result("  ", job.result)


# ──────────────────────────────────────────────
# Демонстрация 4: Обработка ошибок
# ──────────────────────────────────────────────

def demo_errors(connection):
    """
    Демонстрирует обработку ошибочных задач в RQ.

    Показывает: статус job.is_failed, FailedJobRegistry,
    смешанную очередь с успешными и ошибочными задачами.
    """
    print("\n" + "=" * 50)
    print("  ДЕМО 4: Обработка ошибок")
    print("=" * 50)
    print("  Ставим задачи — одна намеренно упадёт. Смотрим как RQ это обрабатывает.\n")

    q = create_queue(connection)

    print("  📥 Постановка задач (одна с ошибкой)...")
    job_ok1    = q.enqueue(task_add, 5, 5)
    job_fail   = q.enqueue(task_failing)
    job_ok2    = q.enqueue(task_factorial, 5)
    print(f"  Задач в очереди: {len(q)}")
    print_separator()

    print("  ⚙️  Воркер выполняет задачи...")
    _run_worker(q)
    print_separator()

    print("  📤 Результаты:")
    print_job_result("5 + 5         ", job_ok1.result)

    job_fail.refresh()
    status = "❌ FAILED" if job_fail.is_failed else "✔ OK"
    print(f"  ✔  task_failing(): {status}")
    if job_fail.is_failed:
        exc = str(job_fail.exc_info).strip().split('\n')[-1]
        print(f"     └─ {exc}")

    print_job_result("5!            ", job_ok2.result)
    print("\n  💡 Ошибка в одной задаче не прерывает обработку очереди.")


# ──────────────────────────────────────────────
# Демонстрация 5: Полный стенд
# ──────────────────────────────────────────────

def demo_full(connection):
    """
    Запускает все демонстрации последовательно.
    """
    print("\n" + "=" * 50)
    print("  ДЕМО 5: Полная демонстрация всех возможностей")
    print("=" * 50)
    print("  Запускаем демонстрации 1–4 последовательно...\n")

    demo_basic(connection)
    demo_batch(connection)
    demo_priorities(connection)
    demo_errors(connection)

    print("\n" + "=" * 50)
    print("  ✅ Полный стенд завершён.")
    print("=" * 50)
