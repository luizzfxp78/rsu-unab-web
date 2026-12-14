"""Test bounded pool with fake connections, no MySQL server required."""
import importlib.util
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
import pytest


@pytest.fixture
def pool(monkeypatch):
    mysql = ModuleType('mysql'); mysql.__path__ = []
    connector = ModuleType('mysql.connector'); connector.MySQLConnection = object
    mysql.connector = connector
    monkeypatch.setitem(sys.modules, 'mysql', mysql)
    monkeypatch.setitem(sys.modules, 'mysql.connector', connector)
    spec = importlib.util.spec_from_file_location('pool_isolated', Path(__file__).parents[1]/'app/db/mysql.py')
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    settings = SimpleNamespace(db_pool_size=2, db_pool_wait_seconds=.01)
    made = []
    class Conn:
        def __init__(self): self.closed = False; self.pings=0; self.rollbacks=0; self.dead=False
        def ping(self, reconnect=False):
            self.pings+=1
            if self.dead: raise OSError('dead')
        def close(self): self.closed = True
        def rollback(self): self.rollbacks+=1
    def new():
        conn = Conn(); made.append(conn); return conn
    monkeypatch.setattr(module, 'get_settings', lambda:settings)
    monkeypatch.setattr(module, '_new_connection', new)
    return module, made


def test_reuses_and_rolls_back(pool):
    m, made = pool
    with m.get_connection() as a: pass
    with m.get_connection() as b: assert a is b
    assert len(made)==1 and a.rollbacks==2 and a.pings==1


def test_replaces_disconnected_connection(pool):
    m, made=pool
    with m.get_connection() as a: a.dead=True
    with m.get_connection() as b: assert b is not a
    assert a.closed and len(made)==2


def test_bounded_and_release_after_exception(pool):
    m, made=pool
    with m.get_connection() as a:
        with m.get_connection() as b:
            with pytest.raises(m.DatabaseError):
                with m.get_connection(): pass
    with pytest.raises(ValueError):
        with m.get_connection() as c: raise ValueError('failed transaction')
    assert c.closed
    with m.get_connection() as d: assert not d.closed
