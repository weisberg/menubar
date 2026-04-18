from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable, Protocol


if TYPE_CHECKING:
    from .preferences import Preferences


class ClipboardLike(Protocol):
    def read_html(self) -> str | None: ...

    def read_text(self) -> str | None: ...

    def write_text(self, text: str) -> None: ...

    def read_image_bytes(self) -> tuple[bytes, str] | None: ...

    def write_png(self, png_bytes: bytes) -> None: ...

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
    preferences: "Preferences"
    logger: logging.Logger


@dataclass(frozen=True)
class MenuAction:
    id: str
    title: str
    category: str
    requires: tuple[str, ...]
    run: Callable[[ActionContext], ActionResult] | None = None
    enabled_by_default: bool = True
    children: tuple["MenuAction", ...] = ()
    checked: Callable[[ActionContext], bool] | None = None
    separator: bool = False
    rebuild_menu_after: bool = False
