from __future__ import annotations

import html
import re
from urllib.parse import urlparse

from markdownify import markdownify


class ConversionError(ValueError):
    """Raised when clipboard content cannot be converted into useful output."""


_SCRIPT_OR_STYLE_RE = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1>",
    flags=re.IGNORECASE | re.DOTALL,
)
_TAG_RE = re.compile(r"<[^>]+>")
_TITLE_RE = re.compile(r"<title\b[^>]*>(.*?)</title>", flags=re.IGNORECASE | re.DOTALL)
_HEADING_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", flags=re.IGNORECASE | re.DOTALL)
_URL_RE = re.compile(r"https?://[^\s<>\]\)\"']+")


def strip_html_noise(source: str) -> str:
    return _SCRIPT_OR_STYLE_RE.sub("", source or "")


def html_to_markdown(source: str) -> str:
    if not source or not source.strip():
        raise ConversionError("No HTML content found.")

    cleaned = strip_html_noise(source)
    markdown = markdownify(cleaned, heading_style="ATX", strip=["img"])
    markdown = clean_markdown(markdown)

    if not markdown:
        raise ConversionError("HTML did not produce Markdown text.")

    return markdown


def clean_markdown(source: str) -> str:
    text = normalize_whitespace(source)
    text = text.replace("\u200b", "")
    text = re.sub(r"^[ \t]*[•‣◦]\s+", "- ", text, flags=re.MULTILINE)
    text = re.sub(r"\n[ \t]*[-*][ \t]{2,}", "\n- ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_whitespace(source: str) -> str:
    if source is None:
        raise ConversionError("No text content found.")

    text = str(source).replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def markdown_link_from_text(source: str, html_source: str | None = None) -> str:
    text = normalize_whitespace(source)
    urls = extract_urls(text)

    if not urls:
        raise ConversionError("No URL found in clipboard text.")

    url = urls[0]
    label = _label_from_context(text, url, html_source) or friendly_url_label(url)
    return f"[{escape_markdown_label(label)}]({url})"


def extract_urls(source: str) -> list[str]:
    urls: list[str] = []
    for match in _URL_RE.finditer(source or ""):
        url = match.group(0).rstrip(".,;:!?")
        if url not in urls:
            urls.append(url)
    return urls


def extract_title_from_html(source: str | None) -> str | None:
    if not source:
        return None

    cleaned = strip_html_noise(source)
    for pattern in (_TITLE_RE, _HEADING_RE):
        match = pattern.search(cleaned)
        if match:
            title = _plain_text_from_html(match.group(1))
            if title:
                return title
    return None


def friendly_url_label(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.removeprefix("www.")
    path = parsed.path.strip("/")

    if not host:
        return url
    if path:
        return f"{host}/{path}"
    return host


def escape_markdown_label(label: str) -> str:
    return label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def _label_from_context(text: str, url: str, html_source: str | None) -> str | None:
    html_title = extract_title_from_html(html_source)
    if html_title:
        return html_title

    without_url = text.replace(url, "").strip()
    without_url = without_url.strip("-:| \n\t")
    if without_url and "\n" not in without_url:
        return without_url

    lines = [line.strip() for line in text.splitlines() if line.strip() and line.strip() != url]
    if len(lines) == 1:
        return lines[0]

    return None


def _plain_text_from_html(source: str) -> str:
    text = _TAG_RE.sub("", source)
    text = html.unescape(text)
    text = normalize_whitespace(text)
    return text
