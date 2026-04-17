from __future__ import annotations

import base64
import binascii
from datetime import datetime, timezone
from urllib.parse import quote, unquote
from uuid import uuid4

from ..models import ActionContext, ActionResult, MenuAction
from ..registry import ActionRegistry
from ._helpers import text_transform_action


CATEGORY = "Extensions - Developer"


def register(registry: ActionRegistry) -> None:
    for action in (
        MenuAction(
            id="extension.developer.copy_uuid",
            title="Copy UUID",
            category=CATEGORY,
            requires=(),
            run=copy_uuid_action,
        ),
        MenuAction(
            id="extension.developer.copy_iso_timestamp",
            title="Copy ISO Timestamp",
            category=CATEGORY,
            requires=(),
            run=copy_iso_timestamp_action,
        ),
        text_transform_action(
            action_id="extension.developer.base64_encode",
            title="Base64 Encode Text",
            category=CATEGORY,
            transform=base64_encode,
            success_message="Text encoded as Base64.",
        ),
        text_transform_action(
            action_id="extension.developer.base64_decode",
            title="Base64 Decode Text",
            category=CATEGORY,
            transform=base64_decode,
            success_message="Base64 decoded to text.",
        ),
        text_transform_action(
            action_id="extension.developer.url_encode",
            title="URL Encode Text",
            category=CATEGORY,
            transform=lambda text: quote(text, safe=""),
            success_message="Text URL encoded.",
        ),
        text_transform_action(
            action_id="extension.developer.url_decode",
            title="URL Decode Text",
            category=CATEGORY,
            transform=unquote,
            success_message="Text URL decoded.",
        ),
    ):
        registry.register(action)


def copy_uuid_action(context: ActionContext) -> ActionResult:
    context.clipboard.write_text(str(uuid4()))
    return ActionResult.success("UUID Copied", "A new UUID was copied to the clipboard.")


def copy_iso_timestamp_action(context: ActionContext) -> ActionResult:
    timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    context.clipboard.write_text(timestamp)
    return ActionResult.success(
        "Timestamp Copied",
        "The current UTC timestamp was copied to the clipboard.",
    )


def base64_encode(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def base64_decode(text: str) -> str:
    try:
        return base64.b64decode(text.strip(), validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as exc:
        raise ValueError("Clipboard text is not valid UTF-8 Base64.") from exc
