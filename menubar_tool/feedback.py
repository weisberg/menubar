from __future__ import annotations

import logging

import rumps

from .models import ActionResult
from .preferences import Preferences


class Feedback:
    def __init__(self, preferences: Preferences, logger: logging.Logger):
        self.preferences = preferences
        self.logger = logger

    def deliver(self, result: ActionResult) -> None:
        if result.ok:
            self.logger.info("%s: %s", result.title, result.message)
            mode = self.preferences.success_feedback()
        else:
            self.logger.warning("%s: %s", result.title, result.message)
            mode = self.preferences.failure_feedback()

        if mode == "silent":
            return

        if mode == "notification":
            try:
                rumps.notification(result.title, "", result.message)
                return
            except Exception:
                self.logger.exception("could not show notification")

        rumps.alert(title=result.title, message=result.message)
