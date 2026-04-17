from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable, Protocol


class ClipboardLike(Protocol):
    def read_html(self) -> str | None: ...

    def read_text(self) -> str | None: ...

    def write_text(self, text: str) -> None: ...

    def available_types(self) -> list[str]: ...


@dataclass(frozen=True)
class ActionResult:
    ok: bool
    title: str
    message: str

    @classmethod
    def success(cls, title: str, message: str) -> "ActionResult":
        return cls(True, title, message)

    @classmethod
    def failure(cls, title: str, message: str) -> "ActionResult":
        return cls(False, title, message)


@dataclass(frozen=True)
class ActionContext:
    clipboard: ClipboardLike
    preferences: object
    logger: logging.Logger


@dataclass(frozen=True)
class MenuAction:
    id: str
    title: str
    category: str
    requires: tuple[str, ...]
    run: Callable[[ActionContext], ActionResult]
    enabled_by_default: bool = True
