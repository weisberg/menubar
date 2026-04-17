#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "rumps",
#     "markdownify",
#     "pyobjc-framework-Cocoa",
# ]
# ///

import re
import threading

import rumps
from AppKit import NSPasteboard, NSPasteboardTypeHTML, NSPasteboardTypeString
from markdownify import markdownify


def clean_html(html):
    """Strip <style> and <script> blocks before converting."""
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    return html


class MenuBarApp(rumps.App):
    def __init__(self):
        super().__init__("📋", quit_button="Quit")

    @rumps.clicked("HTML → Markdown")
    def html_to_markdown(self, _):
        pb = NSPasteboard.generalPasteboard()
        html = pb.stringForType_(NSPasteboardTypeHTML)

        if not html:
            rumps.alert(
                title="No HTML Found",
                message="The clipboard does not contain HTML content.",
            )
            return

        html = clean_html(html)

        result = [None]

        def convert():
            try:
                md = markdownify(html, heading_style="ATX", strip=["img"])
                result[0] = md.strip() if md else ""
            except Exception:
                result[0] = ""

        t = threading.Thread(target=convert)
        t.start()
        t.join(timeout=10)

        if t.is_alive() or not result[0]:
            rumps.alert(
                title="Conversion Failed",
                message="Could not convert the HTML content to Markdown.",
            )
            return

        pb.clearContents()
        pb.setString_forType_(result[0], NSPasteboardTypeString)
        rumps.alert(
            title="Clipboard Updated",
            message="HTML converted to Markdown and copied to clipboard.",
        )


if __name__ == "__main__":
    MenuBarApp().run()
