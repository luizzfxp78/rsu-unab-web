from contextlib import contextmanager
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import mysql.connector
from mysql.connector import MySQLConnection

from app.core.config import get_settings


class DatabaseError(RuntimeError):
    pass


import threading
import queue
from functools import lru_cache


def _new_connection():
    settings = get_settings()
    tls = {}
    if settings.db_ssl_verify:
        tls = {"ssl_ca": settings.db_ssl_ca, "ssl_verify_cert": True, "ssl_verify_identity": True, "ssl_disabled": False}
    return mysql.connector.connect(
        host=settings.db_host, port=settings.db_port, user=settings.db_user,
        password=settings.db_password, database=settings.db_name,
        charset="utf8mb4", collation="utf8mb4_unicode_ci", use_unicode=True,
        autocommit=False, connection_timeout=10, read_timeout=30, write_timeout=30, **tls,
    )


@lru_cache(maxsize=1)
def _pool():
    size = get_settings().db_pool_size
    return threading.BoundedSemaphore(size), queue.LifoQueue(maxsize=size)


def _discard(conn):
    try:
        conn.close()
    except Exception:
        pass


@contextmanager
def get_connection() -> Iterable[MySQLConnection]:
    slots, idle = _pool()
    if not slots.acquire(timeout=get_settings().db_pool_wait_seconds):
        raise DatabaseError("Pool MySQL ocupado; vuelva a intentar.")
    conn = None
    reusable = False
    try:
        try:
            conn = idle.get_nowait()
        except queue.Empty:
            conn = _new_connection()
        else:
            try:
                conn.ping(reconnect=False)
            except Exception:
                _discard(conn)
                conn = None
                conn = _new_connection()
        yield conn
        reusable = True
    finally:
        try:
            if conn is not None:
                # Never return a connection with an open transaction or unread results.
                try:
                    conn.rollback()
                    if reusable:
                        idle.put_nowait(conn)
                    else:
                        _discard(conn)
                except Exception:
                    _discard(conn)
        finally:
            slots.release()


def fetch_all(query: str, params: Sequence[Any] | None = None) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, tuple(params or ()))
        rows = cursor.fetchall()
        cursor.close()
        return rows


def fetch_one(query: str, params: Sequence[Any] | None = None) -> Optional[Dict[str, Any]]:
    """Devuelve la primera fila sin dejar resultados pendientes en MySQL.

    mysql-connector usa cursores no almacenados en búfer de forma predeterminada.
    Si una consulta que conceptualmente se usa como existencia devuelve varias
    filas (por ejemplo, information_schema.statistics para un índice compuesto),
    cerrar el cursor después de ``fetchone()`` produce ``Unread result found``.
    El cursor almacenado en búfer consume el conjunto completo antes de cerrarse.
    """
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True, buffered=True)
        try:
            cursor.execute(query, tuple(params or ()))
            return cursor.fetchone()
        finally:
            cursor.close()


def execute(query: str, params: Sequence[Any] | None = None) -> int:
    with get_connection() as conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, tuple(params or ()))
            affected = cursor.rowcount
            conn.commit()
            cursor.close()
            return affected
        except Exception as exc:  # noqa: BLE001
            conn.rollback()
            raise DatabaseError(str(exc)) from exc


def execute_many(query: str, values: Sequence[Sequence[Any]]) -> int:
    with get_connection() as conn:
        try:
            cursor = conn.cursor()
            cursor.executemany(query, values)
            affected = cursor.rowcount
            conn.commit()
            cursor.close()
            return affected
        except Exception as exc:  # noqa: BLE001
            conn.rollback()
            raise DatabaseError(str(exc)) from exc
