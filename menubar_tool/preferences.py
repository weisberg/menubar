from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_PREFERENCES: dict[str, Any] = {
    "action_timeout_seconds": 10,
    "success_feedback": "notification",
    "failure_feedback": "alert",
    "action_order": [],
    "actions": {},
}


class PreferencesError(RuntimeError):
    pass


@dataclass
class Preferences:
    path: Path
    data: dict[str, Any]

    @classmethod
    def load(cls, path: Path | None = None) -> "Preferences":
        preferences_path = path or default_preferences_path()
        if not preferences_path.exists():
            preferences = cls.defaults(preferences_path)
            preferences.ensure_file()
            return preferences

        try:
            loaded = json.loads(preferences_path.read_text())
        except json.JSONDecodeError as exc:
            raise PreferencesError(f"Invalid preferences JSON at {preferences_path}: {exc}") from exc
        except OSError as exc:
            raise PreferencesError(f"Could not read preferences at {preferences_path}: {exc}") from exc

        if not isinstance(loaded, dict):
            raise PreferencesError(f"Preferences at {preferences_path} must be a JSON object.")

        return cls(preferences_path, _merge_defaults(loaded))

    @classmethod
    def defaults(cls, path: Path | None = None) -> "Preferences":
        return cls(path or default_preferences_path(), deepcopy(DEFAULT_PREFERENCES))

    def ensure_file(self) -> None:
        if self.path.exists():
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True) + "\n")

    def is_action_enabled(self, action_id: str, default: bool = True) -> bool:
        action_preferences = self._action_preferences(action_id)
        enabled = action_preferences.get("enabled", default)
        return bool(enabled)

    def action_order(self) -> list[str]:
        order = self.data.get("action_order", [])
        if not isinstance(order, list):
            return []
        return [item for item in order if isinstance(item, str)]

    def action_timeout_seconds(self) -> float:
        value = self.data.get("action_timeout_seconds", DEFAULT_PREFERENCES["action_timeout_seconds"])
        try:
            timeout = float(value)
        except (TypeError, ValueError):
            return float(DEFAULT_PREFERENCES["action_timeout_seconds"])
        return max(1.0, timeout)

    def success_feedback(self) -> str:
        return self._feedback_mode("success_feedback", "notification")

    def failure_feedback(self) -> str:
        return self._feedback_mode("failure_feedback", "alert")

    def _feedback_mode(self, key: str, default: str) -> str:
        value = self.data.get(key, default)
        if value in {"notification", "alert", "silent"}:
            return value
        return default

    def _action_preferences(self, action_id: str) -> dict[str, Any]:
        actions = self.data.get("actions", {})
        if not isinstance(actions, dict):
            return {}
        action_preferences = actions.get(action_id, {})
        if not isinstance(action_preferences, dict):
            return {}
        return action_preferences


def default_preferences_path() -> Path:
    return Path.home() / "Library" / "Application Support" / "Menubar" / "preferences.json"


def _merge_defaults(loaded: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(DEFAULT_PREFERENCES)
    for key, value in loaded.items():
        if key == "actions" and isinstance(value, dict):
            merged["actions"] = value
        else:
            merged[key] = value
    return merged
