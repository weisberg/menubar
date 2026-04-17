from __future__ import annotations

import json

from ..registry import ActionRegistry
from ._helpers import text_transform_action


CATEGORY = "Extensions - JSON"


def register(registry: ActionRegistry) -> None:
    for action in (
        text_transform_action(
            action_id="extension.json.format",
            title="Format JSON",
            category=CATEGORY,
            transform=format_json,
            success_message="JSON formatted with two-space indentation.",
            empty_message="The clipboard does not contain JSON text.",
        ),
        text_transform_action(
            action_id="extension.json.minify",
            title="Minify JSON",
            category=CATEGORY,
            transform=minify_json,
            success_message="JSON minified.",
            empty_message="The clipboard does not contain JSON text.",
        ),
    ):
        registry.register(action)


def format_json(text: str) -> str:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Clipboard text is not valid JSON: {exc.msg}.") from exc

    return json.dumps(parsed, indent=2, ensure_ascii=False)


def minify_json(text: str) -> str:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Clipboard text is not valid JSON: {exc.msg}.") from exc

    return json.dumps(parsed, separators=(",", ":"), ensure_ascii=False)
