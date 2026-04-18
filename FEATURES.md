# Menubar Features

This file defines the feature set for the Menubar tool. The screenshot reference is the strict guideline for the image workflow: a compact macOS menu bar utility with direct one-click actions, nested submenus for parameter choices, checkmarked toggles, and simple settings entries.

## Menu Design Rules

- Keep the menu compact and action-first.
- Prefer immediate actions over dialogs.
- Use submenus only when an action needs a small set of choices.
- Use checkmarks for persistent toggles.
- Separate action groups with menu separators.
- Preserve predictable menu ordering so muscle memory works.
- Preserve the screenshot submenu labels and preset order exactly unless implementation constraints force a documented change.
- Actions should operate on the current clipboard image, selected file, or active image input, depending on the integration available.
- Each action should report success or failure with a concise notification or alert.

## Image Tools Menu

The image menu should follow this order.

### Background and Cropping

- `Remove Background >`
  - Removes the detected background from the current image.
  - Submenu choices:
    - `Corner Color`
    - `White`
    - `Black`
    - `Majority Color`
  - `Corner Color` removes pixels matching the detected corner/background color.
  - `White` removes near-white pixels using the current `Tolerance`.
  - `Black` removes near-black pixels using the current `Tolerance`.
  - `Majority Color` removes the most common edge/background color using the current `Tolerance`.
  - Output should preserve transparency when possible.
- `Crop to Visible`
  - Crops transparent or background-colored edges down to the visible content.
  - Honors the current `Tolerance` setting.
- `Crop with Padding >`
  - Crops to visible content, then adds a chosen amount of padding.
  - Submenu choices:
    - `5px`
    - `10px`
    - `20px`
    - `40px`
    - `60px`
    - `80px`
    - separator
    - `2%`
    - `5%`
    - `10%`
    - `15%`
    - `25%`
  - Pixel values add fixed padding around the cropped visible bounds.
  - Percent values add padding relative to the cropped visible bounds.
- `Trim Edges >`
  - Removes a chosen amount from the image edges.
  - Submenu choices should include edge amount presets and directional variants if needed.

### Shape and Canvas

- `Crop to Square`
  - Crops the image to a centered square using the shortest side.
  - Does not add padding or extend the canvas.
- `Make Image Square`
  - Extends the canvas to a square without cropping visible content.
  - Uses transparency or the selected background color for new canvas space.
- `Add Black Border >`
  - Adds a black border around the image.
  - Submenu choices should include border thickness presets.

### Export and Recolor

- `SVG to PNG >`
  - Converts SVG input to PNG output.
  - Submenu choices:
    - `100px`
    - `250px`
    - `512px`
    - `1024px`
    - `1500px`
  - The chosen value is the maximum output dimension unless the SVG has an explicit square export requirement.
- `Recolor Primary to... >`
  - Replaces the primary detected visible color with a chosen color.
  - Best for icons, logos, and simple graphics.
  - Uses the shared recolor palette loaded from YAML.
- `Recolor All Visible to... >`
  - Recolors all non-background visible pixels to a chosen color.
  - Best for converting a silhouette or monochrome asset.
  - Uses the shared recolor palette loaded from YAML.

Shared recolor palette:

The colors below are the starter/default palette captured from the screenshots. They must not be hardcoded in action code. Recolor and transformation colors should be loaded from a user-editable YAML file so the palette can change without code edits.

- `Bright Red (#F6001E)`
- `Red (#C20029)`
- `Legacy Red (#96151D)`
- `Dark Red (#660026)`
- separator
- `Turquoise (#00DDA3)`
- `Dark Turquoise (#007873)`
- `Pale Turquoise (#DEF5F0)`
- separator
- `Bright Yellow (#FFAD00)`
- `Dark Yellow (#BF8200)`
- separator
- `Cobalt (#0032A0)`
- `Azure (#007DDE)`
- `Rust (#D22730)`
- separator
- `18% Black (#D1D1D1)`
- `42% Black (#979797)`
- `58% Black (#6C6C6C)`
- `100% Black (#000000)`

YAML palette requirements:

- The YAML file should preserve display order, labels, hex values, and separator positions.
- Both `Recolor Primary to... >` and `Recolor All Visible to... >` should read from the same palette source.
- Missing or invalid YAML should fall back to the starter palette and report a clear configuration warning.
- Palette entries should support at minimum `label` and `hex` fields.
- Separator entries should be representable without fake color values.
- The selected palette file path should be documented in preferences or diagnostics.

### Pixel Cleanup

- `Remove All (not just corners)`
  - Removes all pixels matching the target background color across the entire image, not only connected edge or corner regions.
  - Honors `Tolerance`.
  - Should be visually dangerous enough to keep below a separator, as in the reference menu.
- `Invert B/W`
  - Inverts black and white artwork.
  - Intended for monochrome assets rather than full-color photos.
- `Use BG Color for Black`
  - Replaces black pixels with the current background color.
  - Useful after background removal or for preparing transparent assets.

### Persistent Toggles

- `Auto-Crop`
  - Checkmarked toggle.
  - When enabled, image-producing actions automatically crop to visible content after processing.
  - Default should be enabled, matching the checked state in the screenshot.
- `Always Square`
  - Checkmarked toggle.
  - When enabled, image-producing actions end with square canvas output.
  - Default should be disabled unless the user turns it on.

### Settings

- `Tolerance >`
  - Controls how aggressively background or target-color matching is applied.
  - Submenu choices:
    - `2%`
    - `5%`
    - `10%`
    - `15%`
    - `20%`
  - `5%` should be the default selected tolerance, matching the checked state in the screenshot.
  - The selected tolerance should persist across launches.

## Clipboard and Text Tools

These features already fit the broader Menubar platform and should remain available alongside the image tools.

- `HTML -> Markdown`
  - Converts copied rich HTML into Markdown.
- `Clean Markdown`
  - Removes common copied Markdown artifacts and normalizes spacing.
- `Normalize Whitespace`
  - Trims trailing line whitespace, normalizes line endings, and collapses excessive blank lines.
- `Rich Text -> Plain Text`
  - Rewrites clipboard text as plain text.
- `URL -> Markdown Link`
  - Converts a copied URL into Markdown link syntax.

## Sample Extension Tools

The tool should keep sample extensions as living examples of how to add local menu actions.

### Text Extensions

- `Uppercase Text`
- `Lowercase Text`
- `Title Case Text`
- `Slugify Text`

### JSON Extensions

- `Format JSON`
- `Minify JSON`

### Developer Extensions

- `Copy UUID`
- `Copy ISO Timestamp`
- `Base64 Encode Text`
- `Base64 Decode Text`
- `URL Encode Text`
- `URL Decode Text`

## Platform Features

- Action registry
  - Every menu action has a stable id, menu title, category, input requirements, and callback.
- Dynamic action discovery
  - The app must discover local Python action functions from the Menubar directory at startup.
  - Discoverable functions should use a decorator-based API, such as `@menubar_action(...)`, so adding a new function can add a menu item without editing the app shell.
  - Decorators should define the action id, menu title, category, input requirements, default enabled state, and any submenu metadata.
  - Discovery should ignore private modules, cache folders, test files, and invalid actions with a clear log warning rather than crashing the menu bar app.
- Dynamic reload
  - The app must support reloading all runtime options without restarting the process.
  - Reload should refresh preferences, YAML color palettes, discovered decorated actions, menu ordering, enabled/disabled state, toggles, tolerance, and submenu values.
  - Reload may happen automatically when watched files change, through an explicit menu item, or both.
  - The menu must include a manual reload option even if automatic reload is implemented.
  - Reload failures should keep the previous working menu active and report a clear warning.
- Preferences
  - Actions can be enabled, disabled, ordered, and configured through local preferences.
- Notifications and alerts
  - Successful actions should prefer lightweight notifications.
  - Failures should explain what input was missing or what operation failed.
- Diagnostics
  - A diagnostics action should copy app version, preferences path, log path, and clipboard types.
- Logging
  - Unexpected failures should be written to a local rotating log.
- Reload preferences
  - Preferences, palettes, and decorated local actions should be reloadable without restarting the app.

## Image Feature Acceptance Criteria

- The image menu order matches the screenshot-derived order in this file.
- Items with `>` are implemented as submenus, not separate top-level menu groups.
- `Remove Background >` contains `Corner Color`, `White`, `Black`, and `Majority Color` in that order.
- `Crop with Padding >` contains `5px`, `10px`, `20px`, `40px`, `60px`, `80px`, separator, `2%`, `5%`, `10%`, `15%`, and `25%`.
- `SVG to PNG >` contains `100px`, `250px`, `512px`, `1024px`, and `1500px`.
- Both recolor submenus use the shared palette loaded from YAML, with the screenshot palette as the default fallback.
- The YAML palette preserves color labels, hex values, display order, and separators.
- `Auto-Crop` appears as a checkmarked persistent toggle and defaults on.
- `Always Square` appears as a checkmarked persistent toggle and defaults off.
- `Tolerance >` appears at the bottom after a separator, contains `2%`, `5%`, `10%`, `15%`, and `20%`, and defaults to checked `5%`.
- Background removal, crop, trim, square, border, SVG export, recolor, and cleanup actions can run without opening a full app window.
- Actions operate locally and do not upload image content.
- Each image action has tests for the pure image-processing behavior where practical.
- Any destructive-looking action, especially `Remove All (not just corners)`, has clear failure handling and predictable tolerance behavior.

## Dynamic Extension Acceptance Criteria

- Adding a new decorated Python function in the Menubar directory can create a new menu action without editing central registry code.
- The decorator API supports at minimum action id, title, category, input requirements, and default enabled state.
- Reload finds newly added decorated functions and removes actions whose functions were deleted or disabled.
- Reload refreshes the YAML recolor palette and all preference-controlled menu state.
- A manual reload menu option is always available.
- Automatic reload is allowed, but it does not replace the manual menu option.
- Invalid extension files or duplicate action ids do not crash the app; they are skipped with diagnostics.
- If reload fails, the last valid menu remains usable.
