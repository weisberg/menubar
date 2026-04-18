import logging
import unittest
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from menubar_tool.default_actions import (
    clean_markdown_action,
    html_to_markdown_action,
    rich_text_to_plain_text_action,
    url_to_markdown_link_action,
)
from menubar_tool.models import ActionContext
from menubar_tool.preferences import Preferences


class FakeClipboard:
    def __init__(self, text=None, html=None):
        self.text = text
        self.html = html
        self.writes = []

    def read_html(self):
        return self.html

    def read_text(self):
        return self.text

    def write_text(self, text):
        self.writes.append(text)
        self.text = text

    def read_rich_as_plain_text(self):
        return getattr(self, "rich_plain", None)

    def available_types(self):
        return ["fake"]


class ActionTests(unittest.TestCase):
    @contextmanager
    def context(self, clipboard):
        with TemporaryDirectory() as temp_dir:
            preferences = Preferences.defaults(Path(temp_dir) / "preferences.json")
            yield ActionContext(
                clipboard=clipboard,
                preferences=preferences,
                logger=logging.getLogger("test"),
            )

    def test_html_action_writes_markdown(self):
        clipboard = FakeClipboard(html="<h1>Hello</h1><script>bad()</script><p>World</p>")
        with self.context(clipboard) as context:
            result = html_to_markdown_action(context)

        self.assertTrue(result.ok)
        self.assertIn("# Hello", clipboard.writes[0])
        self.assertIn("World", clipboard.writes[0])
        self.assertNotIn("bad()", clipboard.writes[0])

    def test_html_action_fails_without_html(self):
        clipboard = FakeClipboard(text="plain")
        with self.context(clipboard) as context:
            result = html_to_markdown_action(context)

        self.assertFalse(result.ok)
        self.assertEqual([], clipboard.writes)

    def test_clean_markdown_action_writes_text(self):
        clipboard = FakeClipboard(text="• first  \n\n\n• second")
        with self.context(clipboard) as context:
            result = clean_markdown_action(context)

        self.assertTrue(result.ok)
        self.assertEqual("- first\n\n- second", clipboard.writes[0])

    def test_rich_text_action_prefers_extracted_plain_text(self):
        clipboard = FakeClipboard(text="ignored plain")
        clipboard.rich_plain = "from rtf"
        with self.context(clipboard) as context:
            result = rich_text_to_plain_text_action(context)

        self.assertTrue(result.ok)
        self.assertEqual(["from rtf"], clipboard.writes)

    def test_rich_text_action_falls_back_to_plain_text(self):
        clipboard = FakeClipboard(text="just plain")
        with self.context(clipboard) as context:
            result = rich_text_to_plain_text_action(context)

        self.assertTrue(result.ok)
        self.assertEqual(["just plain"], clipboard.writes)

    def test_rich_text_action_fails_when_clipboard_empty(self):
        clipboard = FakeClipboard()
        with self.context(clipboard) as context:
            result = rich_text_to_plain_text_action(context)

        self.assertFalse(result.ok)
        self.assertEqual([], clipboard.writes)

    def test_url_to_markdown_link_action_uses_html_title(self):
        clipboard = FakeClipboard(
            text="https://example.com/post",
            html="<html><head><title>Example Post</title></head></html>",
        )
        with self.context(clipboard) as context:
            result = url_to_markdown_link_action(context)

        self.assertTrue(result.ok)
        self.assertEqual("[Example Post](https://example.com/post)", clipboard.writes[0])


if __name__ == "__main__":
    unittest.main()
