from __future__ import annotations

import threading
from collections.abc import Callable
from typing import TypeVar


T = TypeVar("T")


class ActionTimeout(TimeoutError):
    pass


def run_with_timeout(func: Callable[[], T], timeout_seconds: float) -> T:
    result: list[T] = []
    errors: list[BaseException] = []

    def target() -> None:
        try:
            result.append(func())
        except BaseException as exc:
            errors.append(exc)

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(timeout_seconds)

    if thread.is_alive():
        raise ActionTimeout(f"Action timed out after {timeout_seconds:g} seconds.")
    if errors:
        raise errors[0]
    return result[0]
