from __future__ import annotations

import subprocess
from collections import OrderedDict
from pathlib import Path

import rumps

from .clipboard import Clipboard
from .default_actions import build_registry
from .feedback import Feedback
from .logging_config import configure_logging, default_log_path
from .models import ActionContext, ActionResult, MenuAction
from .preferences import Preferences, PreferencesError, default_preferences_path
from .registry import ActionRegistry


class MenuBarApp(rumps.App):
    def __init__(
        self,
        preferences: Preferences,
        startup_warning: str | None = None,
    ):
        self.preferences = preferences
        self.registry = build_registry(preferences=preferences)
        self.logger = configure_logging()
        self.clipboard = Clipboard.system()
        self.feedback = Feedback(preferences, self.logger)
        self.startup_warning = startup_warning

        super().__init__("📋", quit_button=None)
        self._build_menu()

        if startup_warning:
            self.feedback.deliver(
                ActionResult.failure(
                    "Preferences Warning",
                    startup_warning,
                )
            )

    def _build_menu(self) -> None:
        self._clear_menu()

        grouped = self._group_enabled_actions()
        for category, actions in grouped.items():
            category_item = rumps.MenuItem(category)
            for action in actions:
                category_item.add(self._menu_item_for_action(action))
            self.menu.add(category_item)

        self.menu.add(None)
        self.menu.add(rumps.MenuItem("Open Preferences", callback=self.open_preferences))
        self.menu.add(rumps.MenuItem("Open Log", callback=self.open_log))
        self.menu.add(rumps.MenuItem("Reload All", callback=self.reload_all))
        self.menu.add(None)
        self.menu.add(rumps.MenuItem("Quit", callback=self.quit_app))

    def _clear_menu(self) -> None:
        try:
            self.menu.clear()
        except AttributeError:
            for key in list(self.menu.keys()):
                del self.menu[key]

    def _group_enabled_actions(self) -> OrderedDict[str, list[MenuAction]]:
        grouped: OrderedDict[str, list[MenuAction]] = OrderedDict()
        for action in self.registry.ordered_actions(self.preferences):
            if not self.preferences.is_action_enabled(action.id, action.enabled_by_default):
                continue
            grouped.setdefault(action.category, []).append(action)
        return grouped

    def _make_action_callback(self, action: MenuAction):
        def callback(_sender):
            self.run_action(action)

        return callback

    def _menu_item_for_action(self, action: MenuAction):
        if action.children:
            item = rumps.MenuItem(action.title)
            for child in action.children:
                if child.separator:
                    item.add(None)
                    continue
                if not self.preferences.is_action_enabled(child.id, child.enabled_by_default):
                    continue
                item.add(self._menu_item_for_action(child))
            return item

        if action.separator:
            return None

        item = rumps.MenuItem(action.title, callback=self._make_action_callback(action))
        if action.checked:
            context = ActionContext(
                clipboard=self.clipboard,
                preferences=self.preferences,
                logger=self.logger,
            )
            item.state = 1 if action.checked(context) else 0
        return item

    def run_action(self, action: MenuAction) -> None:
        self.logger.info("running action %s", action.id)
        context = ActionContext(
            clipboard=self.clipboard,
            preferences=self.preferences,
            logger=self.logger,
        )

        try:
            if action.run is None:
                result = ActionResult.failure(
                    "Action Unavailable",
                    f"{action.title} is a submenu and cannot be run directly.",
                )
            else:
                result = action.run(context)
        except Exception:
            self.logger.exception("action failed unexpectedly: %s", action.id)
            result = ActionResult.failure(
                "Action Failed",
                f"{action.title} hit an unexpected error. Check the log for details.",
            )

        self.feedback.deliver(result)
        if result.ok and (
            action.id.startswith("image.option.") or action.id.startswith("image.tolerance.")
        ):
            self._build_menu()

    def open_preferences(self, _sender) -> None:
        self.preferences.ensure_file()
        self._open_path(self.preferences.path)

    def open_log(self, _sender) -> None:
        log_path = default_log_path()
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.touch(exist_ok=True)
        self._open_path(log_path)

    def reload_all(self, _sender) -> None:
        previous_registry = self.registry
        previous_preferences = self.preferences
        try:
            self.preferences = Preferences.load(self.preferences.path)
            self.registry = build_registry(preferences=self.preferences)
            self.feedback = Feedback(self.preferences, self.logger)
            self._build_menu()
        except PreferencesError as exc:
            self.registry = previous_registry
            self.preferences = previous_preferences
            self.logger.exception("could not reload preferences")
            self.feedback.deliver(
                ActionResult.failure(
                    "Reload Failed",
                    str(exc),
                )
            )
            return
        except Exception as exc:
            self.registry = previous_registry
            self.preferences = previous_preferences
            self.logger.exception("could not reload menu")
            self.feedback.deliver(
                ActionResult.failure(
                    "Reload Failed",
                    f"{exc}. The previous menu is still active.",
                )
            )
            return

        self.feedback.deliver(
            ActionResult.success(
                "Reloaded",
                "Preferences, palettes, and local actions were reloaded.",
            )
        )

    def _open_path(self, path: Path) -> None:
        try:
            subprocess.run(["open", str(path)], check=False)
        except OSError:
            self.logger.exception("could not open path: %s", path)
            self.feedback.deliver(
                ActionResult.failure(
                    "Open Failed",
                    f"Could not open {path}.",
                )
            )

    def quit_app(self, _sender) -> None:
        rumps.quit_application()


def load_preferences() -> tuple[Preferences, str | None]:
    path = default_preferences_path()
    try:
        return Preferences.load(path), None
    except PreferencesError as exc:
        preferences = Preferences.defaults(path)
        return preferences, f"{exc} Using in-memory defaults for this session."


def main() -> None:
    configure_logging()
    preferences, startup_warning = load_preferences()
    app = MenuBarApp(preferences, startup_warning=startup_warning)
    app.run()
