from __future__ import annotations

from . import developer_tools, json_tools, text_tools
from ..registry import ActionRegistry


def register_sample_extensions(registry: ActionRegistry) -> None:
    text_tools.register(registry)
    json_tools.register(registry)
    developer_tools.register(registry)
