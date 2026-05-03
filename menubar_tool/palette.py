from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


_LOGGER = logging.getLogger("menubar")


DEFAULT_PALETTE = [
    {"label": "Bright Red", "hex": "#F6001E"},
    {"label": "Red", "hex": "#C20029"},
    {"label": "Legacy Red", "hex": "#96151D"},
    {"label": "Dark Red", "hex": "#660026"},
    {"separator": True},
    {"label": "Turquoise", "hex": "#00DDA3"},
    {"label": "Dark Turquoise", "hex": "#007873"},
    {"label": "Pale Turquoise", "hex": "#DEF5F0"},
    {"separator": True},
    {"label": "Bright Yellow", "hex": "#FFAD00"},
    {"label": "Dark Yellow", "hex": "#BF8200"},
    {"separator": True},
    {"label": "Cobalt", "hex": "#0032A0"},
    {"label": "Azure", "hex": "#007DDE"},
    {"label": "Rust", "hex": "#D22730"},
    {"separator": True},
    {"label": "18% Black", "hex": "#D1D1D1"},
    {"label": "42% Black", "hex": "#979797"},
    {"label": "58% Black", "hex": "#6C6C6C"},
    {"label": "100% Black", "hex": "#000000"},
]


@dataclass(frozen=True)
class PaletteEntry:
    label: str | None = None
    hex: str | None = None
    separator: bool = False

    @property
    def title(self) -> str:
        if self.separator:
            return "separator"
        return f"{self.label} ({self.hex})"


def default_palette_path() -> Path:
    return Path.cwd() / "config" / "colors.yaml"


def load_palette(path: Path | None = None) -> list[PaletteEntry]:
    palette_path = path or default_palette_path()
    if not palette_path.exists():
        return parse_palette(DEFAULT_PALETTE)

    try:
        raw = yaml.safe_load(palette_path.read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        _LOGGER.exception("could not read palette at %s; using default palette", palette_path)
        return parse_palette(DEFAULT_PALETTE)

    entries = raw.get("palette", raw) if isinstance(raw, dict) else raw
    try:
        return parse_palette(entries)
    except ValueError:
        _LOGGER.exception("invalid palette at %s; using default palette", palette_path)
        return parse_palette(DEFAULT_PALETTE)


def parse_palette(entries: Any) -> list[PaletteEntry]:
    if not isinstance(entries, list):
        raise ValueError("Palette must be a list.")

    parsed: list[PaletteEntry] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Palette entries must be objects.")
        if entry.get("separator"):
            parsed.append(PaletteEntry(separator=True))
            continue

        label = entry.get("label")
        value = entry.get("hex")
        if not isinstance(label, str) or not isinstance(value, str):
            raise ValueError("Palette color entries need label and hex fields.")
        parsed.append(PaletteEntry(label=label, hex=normalize_hex(value)))

    return parsed


def normalize_hex(value: str) -> str:
    value = value.strip()
    if not value.startswith("#"):
        value = f"#{value}"
    if len(value) != 7:
        raise ValueError(f"Invalid color value: {value}")
    int(value[1:], 16)
    return value.upper()
