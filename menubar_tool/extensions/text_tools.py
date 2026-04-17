from __future__ import annotations

import re

from ..registry import ActionRegistry
from ._helpers import text_transform_action


CATEGORY = "Extensions - Text"


def register(registry: ActionRegistry) -> None:
    for action in (
        text_transform_action(
            action_id="extension.text.uppercase",
            title="Uppercase Text",
            category=CATEGORY,
            transform=str.upper,
            success_message="Text converted to uppercase.",
        ),
        text_transform_action(
            action_id="extension.text.lowercase",
            title="Lowercase Text",
            category=CATEGORY,
            transform=str.lower,
            success_message="Text converted to lowercase.",
        ),
        text_transform_action(
            action_id="extension.text.title_case",
            title="Title Case Text",
            category=CATEGORY,
            transform=title_case,
            success_message="Text converted to title case.",
        ),
        text_transform_action(
            action_id="extension.text.slugify",
            title="Slugify Text",
            category=CATEGORY,
            transform=slugify,
            success_message="Text converted to a URL-friendly slug.",
        ),
    ):
        registry.register(action)


def title_case(text: str) -> str:
    return " ".join(word.capitalize() for word in text.split(" "))


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    text = re.sub(r"-{2,}", "-", text)
    if not text:
        raise ValueError("Clipboard text does not contain slug-friendly characters.")
    return text
