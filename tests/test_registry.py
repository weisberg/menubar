import logging
import unittest

from menubar_tool.default_actions import default_registry
from menubar_tool.models import ActionResult, MenuAction
from menubar_tool.preferences import Preferences
from menubar_tool.registry import ActionRegistry, RegistryError


def noop_action(_context):
    return ActionResult.success("OK", "Done")


class RegistryTests(unittest.TestCase):
    def test_default_registry_has_stable_action_ids(self):
        registry = default_registry()

        self.assertIn("clipboard.html_to_markdown", registry.ids())
        self.assertIn("tools.copy_diagnostics", registry.ids())
        self.assertEqual(len(registry.ids()), len(set(registry.ids())))

    def test_default_order_keeps_registration_order(self):
        registry = default_registry()
        preferences = Preferences.defaults()

        ordered = registry.ordered_actions(preferences)

        self.assertEqual("clipboard.html_to_markdown", ordered[0].id)

    def test_duplicate_action_ids_are_rejected(self):
        registry = ActionRegistry()
        action = MenuAction(
            id="test.action",
            title="Test",
            category="Tests",
            requires=(),
            run=noop_action,
        )

        registry.register(action)

        with self.assertRaises(RegistryError):
            registry.register(action)

    def test_preferences_can_pin_action_order(self):
        registry = ActionRegistry()
        registry.register(
            MenuAction(
                id="test.second",
                title="Second",
                category="Tests",
                requires=(),
                run=noop_action,
            )
        )
        registry.register(
            MenuAction(
                id="test.first",
                title="First",
                category="Tests",
                requires=(),
                run=noop_action,
            )
        )
        preferences = Preferences.defaults()
        preferences.data["action_order"] = ["test.first"]

        ordered = registry.ordered_actions(preferences)

        self.assertEqual("test.first", ordered[0].id)

    def test_preferences_can_disable_action(self):
        preferences = Preferences.defaults()
        preferences.data["actions"] = {"test.hidden": {"enabled": False}}

        self.assertFalse(preferences.is_action_enabled("test.hidden", True))


if __name__ == "__main__":
    logging.basicConfig(level=logging.CRITICAL)
    unittest.main()
