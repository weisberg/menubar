from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Callable

from .models import ActionContext, ActionResult, MenuAction


@dataclass(frozen=True)
class DecoratedActionSpec:
    id: str
    title: str
    category: str
    requires: tuple[str, ...]
    enabled_by_default: bool = True


def menubar_action(
    *,
    id: str,
    title: str,
    category: str = "Local",
    requires: tuple[str, ...] = ("text",),
    enabled_by_default: bool = True,
):
    def decorate(func: Callable):
        func.__menubar_action__ = DecoratedActionSpec(
            id=id,
            title=title,
            category=category,
            requires=requires,
            enabled_by_default=enabled_by_default,
        )
        return func

    return decorate


def action_from_decorated_function(func: Callable) -> MenuAction:
    spec = getattr(func, "__menubar_action__", None)
    if spec is None:
        raise ValueError(
            f"{func.__qualname__} is not decorated with @menubar_action"
        )

    def run(context: ActionContext) -> ActionResult:
        result = _call_decorated_function(func, spec, context)
        if isinstance(result, ActionResult):
            return result
        if isinstance(result, str):
            context.clipboard.write_text(result)
            return ActionResult.success(
                "Clipboard Updated",
                f"{spec.title} wrote text to the clipboard.",
            )
        if result is None:
            return ActionResult.success("Action Complete", f"{spec.title} finished.")
        return ActionResult.failure(
            "Invalid Action Result",
            f"{spec.title} returned {type(result).__name__}, not text or ActionResult.",
        )

    return MenuAction(
        id=spec.id,
        title=spec.title,
        category=spec.category,
        requires=spec.requires,
        run=run,
        enabled_by_default=spec.enabled_by_default,
    )


def _call_decorated_function(
    func: Callable,
    spec: DecoratedActionSpec,
    context: ActionContext,
):
    parameters = list(inspect.signature(func).parameters.values())
    if not parameters:
        return func()

    first = parameters[0]
    if first.annotation is ActionContext or first.name in {"context", "ctx"}:
        return func(context)

    if "text" in spec.requires:
        text = context.clipboard.read_text()
        if text is None or text == "":
            return ActionResult.failure(
                "No Text Found",
                f"{spec.title} needs text on the clipboard.",
            )
        return func(text)

    return func(context)
