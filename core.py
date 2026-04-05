"""
core.py — Ядро системы: подключение к Redis и управление очередью RQ.

Содержит класс QueueCore, который инкапсулирует подключение к Redis
и создание очередей RQ. Поддерживает как реальный Redis, так и
fakeredis для запуска без установки сервера.
"""

import time
from rq import Queue
from rq.job import Job


def get_connection(use_fake: bool = False):
    """
    Возвращает подключение к Redis.

    Args:
        use_fake: Если True — использует fakeredis (не требует сервера).

    Returns:
        Объект подключения Redis или FakeRedis.
    """
    if use_fake:
        import fakeredis
        conn = fakeredis.FakeRedis()
        print("  [INFO] Используется fakeredis (без реального сервера Redis).")
        return conn
    else:
        import redis
        conn = redis.Redis(host='localhost', port=6379)
        conn.ping()
        print("  [INFO] Подключение к Redis: localhost:6379.")
        return conn


def create_queue(connection, name: str = 'default') -> Queue:
    """
    Создаёт очередь RQ с заданным именем.

    Args:
        connection: Подключение к Redis.
        name: Имя очереди ('default', 'high', 'low').

    Returns:
        Объект Queue.
    """
    return Queue(name, connection=connection)


def wait_for_job(job: Job, timeout: float = 10.0) -> object:
    """
    Ожидает завершения задачи и возвращает результат.

    Args:
        job:     Объект задачи RQ.
        timeout: Максимальное время ожидания в секундах.

    Returns:
        Результат выполнения задачи или None при таймауте.
    """
    start = time.time()
    while time.time() - start < timeout:
        job.refresh()
        if job.is_finished:
            return job.result
        if job.is_failed:
            return f"[ОШИБКА] {job.exc_info}"
        time.sleep(0.05)
    return "[ТАЙМАУТ] Задача не завершена."
