"""Isolated tests, no external services or credentials required."""
import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from io import BytesIO
import pytest
from botocore.exceptions import ClientError
from botocore.response import StreamingBody
from PIL import Image
from app.services import object_storage as storage
from app.services.worker import bind_worker, worker_endpoint
from app.services.websocket_manager import WebSocketManager


class FakeR2:
    def __init__(self):
        self.objects = {}
        self.fail = False
        self.gets = 0

    def put_object(self, Bucket, Key, Body, **kw):
        if self.fail:
            raise OSError('simulated failure')
        self.objects[(Bucket, Key)] = Body.read()

    def get_object(self, Bucket, Key):
        self.gets += 1
        if (Bucket, Key) not in self.objects:
            raise ClientError({'Error': {'Code': 'NoSuchKey'}}, 'GetObject')
        b = self.objects[(Bucket, Key)]
        return {'Body': StreamingBody(BytesIO(b), len(b)), 'ContentLength': len(b)}


@pytest.fixture
def simulated(tmp_path, monkeypatch):
    settings = SimpleNamespace(storage_backend='r2', upload_dir=tmp_path/'uploads',
                               private_storage_dir=tmp_path/'private_storage', r2_bucket_name='fake-bucket')
    fake = FakeR2()
    monkeypatch.setattr(storage, 'get_settings', lambda: settings)
    monkeypatch.setattr(storage, 'client', lambda: fake)
    return settings, fake


def test_signature_restored_after_restart(simulated):
    s, fake = simulated
    f = s.upload_dir/'authority_signatures'/'example.png'
    f.parent.mkdir(parents=True)
    Image.new('RGB', (100, 50), 'white').save(f)
    original = f.read_bytes()
    storage.persist(f)
    assert storage.object_key(f) == 'rsu/uploads/authority_signatures/example.png'
    f.unlink()
    assert storage.restore('uploads/authority_signatures/example.png').read_bytes() == original
    assert fake.gets == 1
    storage.restore(f)
    assert fake.gets == 1


def test_real_generated_pdf_with_recovered_signature(simulated):
    from app.services.volunteer_documents import generate_annex1_pdf
    s, fake = simulated
    f = s.upload_dir/'authority_signatures'/'test.png'
    f.parent.mkdir(parents=True)
    Image.new('RGB', (100, 50), 'white').save(f)
    storage.persist(f)
    f.unlink()
    out = s.private_storage_dir/'voluntariados'/'demo'/'anexo1.pdf'
    generate_annex1_pdf(out, responsible={'nombre_completo':'Prueba ficticia'}, project={'titulo':'Piloto'}, content={}, signature_path=f)
    assert out.read_bytes().startswith(b'%PDF')
    assert f.is_file()
    original = out.read_bytes()
    out.unlink()
    assert storage.restore(out).read_bytes() == original


def test_missing_and_outside_path(simulated, tmp_path):
    s, fake = simulated
    assert not storage.restore(s.upload_dir/'missing.png').exists()
    outside = tmp_path/'other.txt'
    outside.write_text('not public')
    with pytest.raises(ValueError):
        storage.object_key(outside)
    assert storage.restore(outside) != outside
    assert not storage.restore('../other.txt').exists()


def test_write_failure_is_not_success(simulated):
    s, fake = simulated
    f = s.upload_dir/'test.png'
    f.parent.mkdir(parents=True)
    f.write_bytes(b'abc')
    fake.fail = True
    with pytest.raises(RuntimeError):
        storage.persist(f)
    assert not f.exists()
    assert not fake.objects


def test_local_mode(simulated):
    s, fake = simulated
    s.storage_backend = 'local'
    f = s.upload_dir/'test.png'
    f.parent.mkdir(parents=True)
    f.write_bytes(b'abc')
    assert storage.persist(f) == f
    assert storage.restore(f) == f
    assert not fake.objects


def test_worker_and_websocket_bridge():
    import time
    from threading import get_ident
    async def scenario():
        bind_worker()
        manager = WebSocketManager()
        manager.bind_loop()
        main = get_ident()
        received = []
        class Socket:
            async def accept(self): pass
            async def send_json(self, data): received.append((get_ident(), data))
        await manager.connect('x', Socket())
        @worker_endpoint
        async def work(value: int) -> int:
            time.sleep(.1)
            assert get_ident() != main
            await manager.send_to_user('x', {'ok': value})
            return value
        task = asyncio.create_task(work(42))
        await asyncio.sleep(.01)
        assert not task.done()
        assert await task == 42
        assert received == [(main, {'ok': 42})]
    asyncio.run(scenario())
