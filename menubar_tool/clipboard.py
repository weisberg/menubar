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

    def read_rich_as_plain_text(self) -> str | None:
        from AppKit import (
            NSAttributedString,
            NSDocumentTypeDocumentAttribute,
            NSHTMLTextDocumentType,
            NSPasteboardTypeHTML,
            NSPasteboardTypeRTF,
            NSRTFTextDocumentType,
        )

        for pasteboard_type, document_type in (
            (NSPasteboardTypeRTF, NSRTFTextDocumentType),
            (NSPasteboardTypeHTML, NSHTMLTextDocumentType),
        ):
            data = self._pasteboard.dataForType_(pasteboard_type)
            if data is None:
                continue
            attributed, _attrs, error = (
                NSAttributedString.alloc().initWithData_options_documentAttributes_error_(
                    data,
                    {NSDocumentTypeDocumentAttribute: document_type},
                    None,
                    None,
                )
            )
            if attributed is None:
                continue
            value = attributed.string()
            if value is None:
                continue
            return str(value)
        return None

    def write_text(self, text: str) -> None:
        from AppKit import NSPasteboardTypeString

        self._pasteboard.clearContents()
        self._pasteboard.setString_forType_(text, NSPasteboardTypeString)

    def read_image_bytes(self) -> tuple[bytes, str] | None:
        image_types = [
            "public.png",
            "public.tiff",
            "public.jpeg",
            "public.jpg",
        ]
        for image_type in image_types:
            data = self._pasteboard.dataForType_(image_type)
            if data is not None:
                return bytes(data), image_type
        return None

    def write_png(self, png_bytes: bytes) -> None:
        from Foundation import NSData

        data = NSData.dataWithBytes_length_(png_bytes, len(png_bytes))
        self._pasteboard.clearContents()
        self._pasteboard.setData_forType_(data, "public.png")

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
