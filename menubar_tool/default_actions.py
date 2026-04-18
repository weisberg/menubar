from __future__ import annotations

import logging
from pathlib import Path

from . import __version__
from .conversions import (
    ConversionError,
    clean_markdown,
    html_to_markdown,
    markdown_link_from_text,
    normalize_whitespace,
)
from .extensions import register_sample_extensions
from .discovery import discover_decorated_actions
from .image_actions import register_image_actions
from .logging_config import LOGGER_NAME, default_log_path
from .models import ActionContext, ActionResult, MenuAction
from .preferences import Preferences
from .registry import ActionRegistry
from .runtime import ActionTimeout, run_with_timeout


def build_registry(
    root: Path | None = None,
    logger: logging.Logger | None = None,
    preferences: Preferences | None = None,
) -> ActionRegistry:
    registry = ActionRegistry()
    register_image_actions(
        registry,
        palette_path=preferences.image_palette_path() if preferences else None,
    )
    for action in (
        MenuAction(
            id="clipboard.html_to_markdown",
            title="HTML -> Markdown",
            category="Clipboard",
            requires=("html",),
            run=html_to_markdown_action,
        ),
        MenuAction(
            id="clipboard.clean_markdown",
            title="Clean Markdown",
            category="Clipboard",
            requires=("text",),
            run=clean_markdown_action,
        ),
        MenuAction(
            id="clipboard.normalize_whitespace",
            title="Normalize Whitespace",
            category="Clipboard",
            requires=("text",),
            run=normalize_whitespace_action,
        ),
        MenuAction(
            id="clipboard.rich_text_to_plain_text",
            title="Rich Text -> Plain Text",
            category="Clipboard",
            requires=("text",),
            run=rich_text_to_plain_text_action,
        ),
        MenuAction(
            id="clipboard.url_to_markdown_link",
            title="URL -> Markdown Link",
            category="Links",
            requires=("text",),
            run=url_to_markdown_link_action,
        ),
        MenuAction(
            id="tools.copy_diagnostics",
            title="Copy Diagnostics",
            category="Tools",
            requires=(),
            run=copy_diagnostics_action,
        ),
    ):
        registry.register(action)
    register_sample_extensions(registry)
    if root is None:
        root = Path.cwd()
    if logger is None:
        logger = logging.getLogger(LOGGER_NAME)
    for action in discover_decorated_actions(root, logger):
        try:
            registry.register(action)
        except Exception:
            logger.exception("could not register discovered action: %s", action.id)
    return registry


def default_registry() -> ActionRegistry:
    return build_registry()


def html_to_markdown_action(context: ActionContext) -> ActionResult:
    html = context.clipboard.read_html()
    if not html:
        return ActionResult.failure(
            "No HTML Found",
            "The clipboard does not contain HTML content.",
        )

    try:
        markdown = run_with_timeout(
            lambda: html_to_markdown(html),
            context.preferences.action_timeout_seconds(),
        )
    except ActionTimeout:
        return ActionResult.failure(
            "Conversion Timed Out",
            "HTML to Markdown took too long and was cancelled before writing the clipboard.",
        )
    except ConversionError as exc:
        return ActionResult.failure("Conversion Failed", str(exc))

    context.clipboard.write_text(markdown)
    return ActionResult.success(
        "Clipboard Updated",
        "HTML converted to Markdown and copied to the clipboard.",
    )


def clean_markdown_action(context: ActionContext) -> ActionResult:
    text = context.clipboard.read_text()
    if not text:
        return ActionResult.failure(
            "No Text Found",
            "The clipboard does not contain Markdown or plain text.",
        )

    cleaned = clean_markdown(text)
    if not cleaned:
        return ActionResult.failure(
            "Nothing To Copy",
            "Markdown cleanup produced empty text.",
        )

    context.clipboard.write_text(cleaned)
    return ActionResult.success(
        "Clipboard Updated",
        "Markdown cleaned and copied to the clipboard.",
    )


def normalize_whitespace_action(context: ActionContext) -> ActionResult:
    text = context.clipboard.read_text()
    if not text:
        return ActionResult.failure(
            "No Text Found",
            "The clipboard does not contain plain text.",
        )

    cleaned = normalize_whitespace(text)
    if not cleaned:
        return ActionResult.failure(
            "Nothing To Copy",
            "Whitespace cleanup produced empty text.",
        )

    context.clipboard.write_text(cleaned)
    return ActionResult.success(
        "Clipboard Updated",
        "Whitespace normalized and copied to the clipboard.",
    )


def rich_text_to_plain_text_action(context: ActionContext) -> ActionResult:
    extract_rich = getattr(context.clipboard, "read_rich_as_plain_text", None)
    plain = extract_rich() if callable(extract_rich) else None
    if not plain:
        plain = context.clipboard.read_text()
    if not plain:
        return ActionResult.failure(
            "No Text Found",
            "The clipboard does not contain text that can be flattened.",
        )

    context.clipboard.write_text(plain)
    return ActionResult.success(
        "Clipboard Updated",
        "Rich text was flattened to plain text on the clipboard.",
    )


def url_to_markdown_link_action(context: ActionContext) -> ActionResult:
    text = context.clipboard.read_text()
    if not text:
        return ActionResult.failure(
            "No Text Found",
            "The clipboard does not contain a URL.",
        )

    try:
        link = markdown_link_from_text(text, context.clipboard.read_html())
    except ConversionError as exc:
        return ActionResult.failure("No URL Found", str(exc))

    context.clipboard.write_text(link)
    return ActionResult.success(
        "Clipboard Updated",
        "URL converted to a Markdown link.",
    )


def copy_diagnostics_action(context: ActionContext) -> ActionResult:
    diagnostics = "\n".join(
        [
            f"Menubar {__version__}",
            f"Preferences: {context.preferences.path}",
            f"Palette: {context.preferences.image_palette_path()}",
            f"Log: {default_log_path()}",
            f"Clipboard types: {', '.join(context.clipboard.available_types()) or 'unknown'}",
        ]
    )
    context.clipboard.write_text(diagnostics)
    return ActionResult.success(
        "Diagnostics Copied",
        "Diagnostics were copied to the clipboard.",
    )
