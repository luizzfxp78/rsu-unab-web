"""Run legacy async handlers that contain synchronous I/O off the ASGI loop.
WebSocket sends are dispatched back to the owning loop by WebSocketManager.
A small limiter bounds concurrent write/notification jobs on Render Free.
"""
import asyncio
import inspect
from functools import wraps
from typing import get_type_hints
from anyio import CapacityLimiter, to_thread

_limiter = None


def bind_worker():
    global _limiter
    _limiter = CapacityLimiter(2)


async def run_blocking_coroutine(fn, *args, **kwargs):
    def run():
        return asyncio.run(fn(*args, **kwargs))
    # AnyIO waits for completion even if the HTTP caller is cancelled; a write
    # must not be silently abandoned while a transaction is in progress.
    return await to_thread.run_sync(run, limiter=_limiter)


def worker_endpoint(fn):
    @wraps(fn)
    async def wrapped(*args, **kwargs):
        return await run_blocking_coroutine(fn, *args, **kwargs)
    # Resolve annotations in the original module, not this decorator's globals.
    hints = get_type_hints(fn)
    signature = inspect.signature(fn)
    wrapped.__signature__ = signature.replace(
        parameters=[p.replace(annotation=hints.get(p.name, p.annotation)) for p in signature.parameters.values()],
        return_annotation=hints.get('return', signature.return_annotation),
    )
    return wrapped
