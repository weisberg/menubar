import logging
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from menubar_tool.discovery import (
    LOCAL_MODULE_PREFIX,
    _module_name_for_path,
    discover_decorated_actions,
)
from menubar_tool.models import ActionContext
from menubar_tool.preferences import Preferences


class FakeClipboard:
    def __init__(self, text):
        self.text = text
        self.writes = []

    def read_html(self):
        return None

    def read_text(self):
        return self.text

    def read_image_bytes(self):
        return None

    def write_png(self, _png_bytes):
        raise AssertionError("image writes are not expected")

    def write_text(self, text):
        self.writes.append(text)
        self.text = text

    def available_types(self):
        return ["fake"]


class DiscoveryTests(unittest.TestCase):
    def test_discovers_decorated_action_from_actions_directory(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            actions_dir = root / "actions"
            actions_dir.mkdir()
            (actions_dir / "my_actions.py").write_text(
                "\n".join(
                    [
                        "from menubar_tool.decorators import menubar_action",
                        "",
                        "@menubar_action(id='local.test.reverse', title='Reverse Text')",
                        "def reverse_text(text):",
                        "    return text[::-1]",
                    ]
                )
            )

            actions = discover_decorated_actions(root, logging.getLogger("test"))

        self.assertEqual(["local.test.reverse"], [action.id for action in actions])

    def test_discovered_text_action_writes_clipboard_text(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            actions_dir = root / "actions"
            actions_dir.mkdir()
            (actions_dir / "my_actions.py").write_text(
                "\n".join(
                    [
                        "from menubar_tool.decorators import menubar_action",
                        "",
                        "@menubar_action(id='local.test.wrap', title='Wrap Text')",
                        "def wrap_text(text):",
                        "    return f'<{text}>'",
                    ]
                )
            )
            action = discover_decorated_actions(root, logging.getLogger("test"))[0]
            clipboard = FakeClipboard("hello")
            context = ActionContext(
                clipboard=clipboard,
                preferences=Preferences.defaults(root / "preferences.json"),
                logger=logging.getLogger("test"),
            )

            result = action.run(context)

        self.assertTrue(result.ok)
        self.assertEqual("<hello>", clipboard.writes[0])


    def test_module_name_is_deterministic_per_path(self):
        path = Path("/tmp/menubar_actions/example.py")
        self.assertEqual(_module_name_for_path(path), _module_name_for_path(path))

    def test_discovery_purges_stale_local_modules(self):
        sys.modules[f"{LOCAL_MODULE_PREFIX}stale"] = object()  # type: ignore[assignment]
        with TemporaryDirectory() as temp_dir:
            discover_decorated_actions(Path(temp_dir), logging.getLogger("test"))

        self.assertNotIn(f"{LOCAL_MODULE_PREFIX}stale", sys.modules)


if __name__ == "__main__":
    unittest.main()
