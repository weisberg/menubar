from __future__ import annotations


class Clipboard:
    def __init__(self, pasteboard):
        self._pasteboard = pasteboard

    @classmethod
    def system(cls) -> "Clipboard":
        try:
            from AppKit import NSPasteboard
        except ImportError as exc:
            raise RuntimeError("Menubar requires pyobjc-framework-Cocoa on macOS.") from exc

        return cls(NSPasteboard.generalPasteboard())

    def read_html(self) -> str | None:
        from AppKit import NSPasteboardTypeHTML

        return self._read_string(NSPasteboardTypeHTML)

    def read_text(self) -> str | None:
        from AppKit import NSPasteboardTypeString

        return self._read_string(NSPasteboardTypeString)

    def write_text(self, text: str) -> None:
        from AppKit import NSPasteboardTypeString

        self._pasteboard.clearContents()
        self._pasteboard.setString_forType_(text, NSPasteboardTypeString)

    def available_types(self) -> list[str]:
        try:
            return [str(item) for item in self._pasteboard.types()]
        except Exception:
            return []

    def _read_string(self, pasteboard_type) -> str | None:
        value = self._pasteboard.stringForType_(pasteboard_type)
        if value is None:
            return None
        return str(value)
