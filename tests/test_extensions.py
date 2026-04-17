import logging
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from menubar_tool.default_actions import default_registry
from menubar_tool.extensions import register_sample_extensions
from menubar_tool.extensions.developer_tools import (
    base64_decode,
    base64_encode,
    copy_iso_timestamp_action,
    copy_uuid_action,
)
from menubar_tool.extensions.json_tools import format_json, minify_json
from menubar_tool.extensions.text_tools import slugify, title_case
from menubar_tool.models import ActionContext
from menubar_tool.preferences import Preferences
from menubar_tool.registry import ActionRegistry


class FakeClipboard:
    def __init__(self, text=None):
        self.text = text
        self.writes = []

    def read_html(self):
        return None

    def read_text(self):
        return self.text

    def write_text(self, text):
        self.writes.append(text)
        self.text = text

    def available_types(self):
        return ["fake"]


@contextmanager
def action_context(clipboard):
    with TemporaryDirectory() as temp_dir:
        yield ActionContext(
            clipboard=clipboard,
            preferences=Preferences.defaults(Path(temp_dir) / "preferences.json"),
            logger=logging.getLogger("test"),
        )


class ExtensionTests(unittest.TestCase):
    def test_sample_extensions_register_actions(self):
        registry = ActionRegistry()

        register_sample_extensions(registry)

        self.assertIn("extension.text.slugify", registry.ids())
        self.assertIn("extension.json.format", registry.ids())
        self.assertIn("extension.developer.copy_uuid", registry.ids())

    def test_default_registry_includes_sample_extensions(self):
        registry = default_registry()

        self.assertIn("extension.developer.base64_encode", registry.ids())
        self.assertIn("extension.json.minify", registry.ids())
        self.assertIn("extension.text.uppercase", registry.ids())

    def test_text_extension_transforms(self):
        self.assertEqual("Hello World", title_case("hello world"))
        self.assertEqual("hello-world-123", slugify(" Hello, World! 123 "))

    def test_json_extension_transforms(self):
        self.assertEqual('{"a":1,"b":[2]}', minify_json('{"a": 1, "b": [2]}'))
        self.assertEqual('{\n  "a": 1\n}', format_json('{"a":1}'))

    def test_developer_extension_transforms(self):
        encoded = base64_encode("hello")

        self.assertEqual("aGVsbG8=", encoded)
        self.assertEqual("hello", base64_decode(encoded))

    def test_uuid_action_writes_uuid(self):
        clipboard = FakeClipboard()
        with action_context(clipboard) as context:
            result = copy_uuid_action(context)

        self.assertTrue(result.ok)
        self.assertRegex(
            clipboard.writes[0],
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
        )

    def test_timestamp_action_writes_utc_iso_timestamp(self):
        clipboard = FakeClipboard()
        with action_context(clipboard) as context:
            result = copy_iso_timestamp_action(context)

        self.assertTrue(result.ok)
        self.assertRegex(
            clipboard.writes[0],
            r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$",
        )

    def test_invalid_json_returns_action_failure(self):
        registry = ActionRegistry()
        register_sample_extensions(registry)
        action = next(action for action in registry.actions() if action.id == "extension.json.format")
        clipboard = FakeClipboard("{nope")

        with action_context(clipboard) as context:
            result = action.run(context)

        self.assertFalse(result.ok)
        self.assertEqual([], clipboard.writes)


if __name__ == "__main__":
    unittest.main()
