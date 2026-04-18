# Menubar

Personal macOS menu bar utilities for clipboard conversion and small workflow actions.

## Run

This project is still intentionally lightweight. Run it directly with `uv`:

```sh
uv run --script menubar.py
```

The app appears in the macOS menu bar as a clipboard icon. It stores preferences in:

```text
~/Library/Application Support/Menubar/preferences.json
```

Logs are written to:

```text
~/Library/Logs/Menubar/menubar.log
```

The default recolor palette is loaded from:

```text
config/colors.yaml
```

## Current Actions

Image actions:

- Remove Background: Corner Color, White, Black, Majority Color
- Crop to Visible
- Crop with Padding: 5px, 10px, 20px, 40px, 60px, 80px, 2%, 5%, 10%, 15%, 25%
- Trim Edges
- Crop to Square
- Make Image Square
- Add Black Border
- SVG to PNG: 100px, 250px, 512px, 1024px, 1500px
- Recolor Primary to YAML palette color
- Recolor All Visible to YAML palette color
- Remove All (not just corners)
- Invert B/W
- Use BG Color for Black
- Auto-Crop toggle
- Always Square toggle
- Tolerance: 2%, 5%, 10%, 15%, 20%

Core actions:

- HTML to Markdown
- Clean Markdown
- Normalize Whitespace
- Rich Text to Plain Text
- URL to Markdown Link
- Copy Diagnostics

Sample extension actions:

- Uppercase Text
- Lowercase Text
- Title Case Text
- Slugify Text
- Format JSON
- Minify JSON
- Copy UUID
- Copy ISO Timestamp
- Base64 Encode Text
- Base64 Decode Text
- URL Encode Text
- URL Decode Text

### HTML to Markdown

Copy rich content from a browser or another app, then choose `Clipboard > HTML -> Markdown`. The action reads HTML from the macOS pasteboard, removes `style` and `script` blocks, converts the remaining content to Markdown, and writes plain text Markdown back to the clipboard.

### Text Cleanup

`Clean Markdown` normalizes common copied Markdown artifacts, including extra blank lines and Unicode bullets. `Normalize Whitespace` trims trailing line whitespace, collapses repeated blank lines, and normalizes line endings.

### Links

`URL -> Markdown Link` turns a copied URL into a Markdown link. If the clipboard also contains HTML with a title, that title is used as the link label.

## Sample Extensions

Sample extensions live in `menubar_tool/extensions/` and are loaded by `default_registry()`.

Each extension module exposes a `register(registry)` function and adds one or more `MenuAction` objects. The examples show three useful patterns:

- `text_tools.py`: simple text-to-text clipboard transforms.
- `json_tools.py`: validation-backed transforms that return helpful failures.
- `developer_tools.py`: generated clipboard values and common encoding utilities.

Use these files as templates for new local actions. Add a module, expose `register(registry)`, and call it from `register_sample_extensions()` or another registry-loading function.

## Dynamic Local Actions

Drop local action modules into `actions/`, then choose `Reload All` from the menu. Functions decorated with `@menubar_action(...)` become menu items without editing the central registry.

```python
from menubar_tool.decorators import menubar_action


@menubar_action(id="local.example.wrap", title="Wrap Text", category="Local")
def wrap_text(text: str) -> str:
    return f"<{text}>"
```

Decorated text actions can return a string, which is written back to the clipboard, or an `ActionResult` for custom success/failure behavior. Reload also refreshes preferences and the YAML recolor palette.

## Preferences

Preferences are JSON. Missing values fall back to safe defaults.

```json
{
  "action_timeout_seconds": 10,
  "success_feedback": "notification",
  "failure_feedback": "alert",
  "action_order": [],
  "image": {
    "auto_crop": true,
    "always_square": false,
    "tolerance": 0.05,
    "palette_path": "config/colors.yaml"
  },
  "actions": {
    "clipboard.html_to_markdown": {
      "enabled": true
    }
  }
}
```

Set an action's `enabled` value to `false` to hide it from the menu. Use `action_order` to pin preferred actions first by id.

Common sample extension ids:

```text
extension.text.uppercase
extension.text.lowercase
extension.text.title_case
extension.text.slugify
extension.json.format
extension.json.minify
extension.developer.copy_uuid
extension.developer.copy_iso_timestamp
extension.developer.base64_encode
extension.developer.base64_decode
extension.developer.url_encode
extension.developer.url_decode
```

## Troubleshooting

- If the app does not appear, confirm you are on macOS and started it with `uv run --script menubar.py`.
- If `HTML -> Markdown` reports that no HTML was found, the source app likely copied plain text only. Try copying from a browser or use one of the text actions instead.
- If preferences stop loading, open `~/Library/Application Support/Menubar/preferences.json` and validate that it is a JSON object.
- If an action fails unexpectedly, choose `Tools > Copy Diagnostics` or open the log from the menu.

## Test

The test suite covers the pure conversion and registry layers. It does not require the macOS menu bar app to be running.

```sh
uv run --with markdownify --with pillow --with pyyaml --with cairosvg python -m unittest discover -s tests
```
