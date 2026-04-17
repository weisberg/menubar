# Menubar Product Roadmap

## Vision

Menubar should become a personal macOS menu bar platform for quick utilities, clipboard transforms, and workflow automation. It should stay fast, local, and easy to change, with the current Python/rumps approach as the default path unless a later milestone proves a native rewrite is worth the cost.

The long-term goal is not a large general-purpose productivity suite. It is a small, dependable tool that keeps useful actions one click away and makes it cheap to add the next tiny utility.

## Current State

The project now keeps `menubar.py` as a lightweight `uv` launcher and moves the app implementation into the `menubar_tool` package:

- `menubar.py` remains the executable entrypoint and declares inline `uv` dependencies for `rumps`, `markdownify`, and `pyobjc-framework-Cocoa`.
- The app runs as a macOS menu bar app using `rumps` and AppKit pasteboard APIs.
- Menu items are registered through an internal action registry with stable action ids, categories, input requirements, and execution callbacks.
- Clipboard access, conversion logic, preferences, feedback, logging, runtime timeout handling, and app bootstrapping are split into focused modules.
- The app includes clipboard actions for HTML to Markdown, Markdown cleanup, whitespace normalization, rich text to plain text, URL to Markdown link, and diagnostics copying.
- Sample extension modules provide text transforms, JSON formatting/minifying, UUID/timestamp generation, Base64 helpers, and URL encoding helpers.
- Preferences live at `~/Library/Application Support/Menubar/preferences.json` and can enable, disable, and order actions.
- Logs live at `~/Library/Logs/Menubar/menubar.log`.
- Pure conversion and registry behavior is covered by unit tests.

Known limitations:

- The app is still macOS-only because it depends on AppKit pasteboard APIs.
- Packaging is still script-first; there is no app bundle, signing, notarization, or launch-at-login setup yet.
- Hotkeys, Shortcuts, and Services integration are not implemented yet.
- Preferences are JSON and intentionally simple; there is no graphical preferences window.
- Clipboard conversions are local and deterministic; no action fetches web page titles over the network.

## Product Principles

- Fast: common actions should complete in a moment and keep the menu bar interaction lightweight.
- Local-first: clipboard content and workflow data should stay on the machine by default.
- Low-friction: actions should be available from the menu bar without requiring a full app window.
- Extensible: new utilities should be easy to add without reshaping the app shell.
- Privacy-preserving: avoid network calls unless an action explicitly requires them and makes that clear.
- Minimal UI: prefer concise menu items, notifications, and preferences over large configuration surfaces.
- Personal-first: optimize for useful local workflows before public distribution or contributor process.

## Target Capabilities

Clipboard conversion:

- Convert HTML, rich text, and plain text between useful formats.
- Clean Markdown copied from web pages, docs, and AI tools.
- Normalize whitespace, bullets, quotes, links, and headings.
- Extract page titles, URLs, domains, and Markdown links from clipboard content.
- Provide smart paste helpers for common writing and development workflows.

Workflow automation:

- Run reusable actions from the menu bar.
- Support optional hotkeys for frequently used actions.
- Support launch-at-login.
- Investigate macOS Shortcuts or Services integration for actions that should be available outside the menu bar.
- Allow actions to compose small steps, such as read clipboard, transform text, write clipboard, notify.

Menu bar utilities:

- Keep simple status and utility actions available without opening a main window.
- Support grouped menu sections as the number of actions grows.
- Add lightweight diagnostics, such as app version, config path, and recent error log location.

Preferences:

- Store local preferences in a simple user-editable format.
- Enable or disable actions without changing code.
- Configure action ordering, hotkeys, notification style, and safe defaults.

Extensibility:

- Add an internal action registry so new utilities can be registered declaratively.
- Keep action code testable outside the running menu bar app.
- Allow future action modules to be added without direct edits to the app shell.
- Use the sample extension modules as templates for local workflow-specific actions.

Packaging and distribution:

- Keep script-based execution as the simplest development path.
- Document a packaging path for an app bundle.
- Research signing and notarization only when distribution beyond personal use becomes important.

Reliability and documentation:

- Add regression tests for conversion behavior.
- Improve timeout, error, and clipboard edge-case handling.
- Add concise install, run, troubleshooting, and release documentation.

## Architecture Direction

The current script should evolve into a small platform while staying pragmatic. The intended direction is:

- Keep Python and `rumps` for the initial platform work.
- Separate app bootstrap from action logic.
- Move clipboard access behind a helper so conversion modules can be tested without AppKit.
- Move each transform into a pure or mostly pure conversion function with fixture tests.
- Introduce a small action registry that the menu bar app can render into menu items.
- Add shared notification and alert helpers so user feedback is consistent.
- Add preferences loading before action registration so disabled actions and ordering can be applied at startup.
- Add logging for unexpected failures while keeping normal successful actions quiet.

Planned internal action shape:

- Stable action id: a durable identifier used by preferences, logs, and tests.
- Menu title: the label displayed in the menu bar.
- Category or group: the menu section where the action appears.
- Enabled preference: whether the action is visible or active by default.
- Clipboard input requirements: the data type or content shape the action expects.
- Execution function: the callable that performs the action.
- Result: a structured success or failure value that can drive user notification.

Planned shared services:

- Clipboard read/write helper for plain text, HTML, and rich text access.
- Conversion modules for isolated, testable transforms.
- Notification and alert helper for consistent user feedback.
- Preferences loader/saver for local configuration.
- Logging helper for diagnostics and unexpected failures.

These interfaces are roadmap targets only. They describe how the tool should grow; they are not yet implemented.

## Roadmap

### M0: Baseline Documentation

- [x] Add a README with install, run, and troubleshooting instructions.
- [x] Document the current `HTML -> Markdown` behavior and clipboard requirements.
- [x] Document macOS and `uv` prerequisites.
- [x] Document known limitations and expected failure cases.
- [x] Add a short development note explaining how to run the script locally.

Done when:

- A new user can clone the repo, understand what the tool does, and run the existing menu bar app.
- The current behavior in documentation matches `menubar.py`.
- Known limitations are explicit rather than hidden in the implementation.

### M1: Refactor Into Testable Core

- [x] Split app bootstrap, menu action wiring, clipboard access, and conversion logic into separate modules.
- [x] Keep `menubar.py` as the executable entrypoint.
- [x] Add a pure HTML-to-Markdown conversion function that can be tested without a running menu bar app.
- [x] Add fixture tests for representative HTML input, stripped scripts/styles, empty content, and conversion errors.
- [x] Preserve the existing menu title and user-facing behavior unless intentionally improved in this milestone.

Done when:

- The current feature still works from the menu bar.
- Conversion tests can run without macOS pasteboard access.
- Adding a second conversion action no longer requires duplicating clipboard and alert code.

### M2: Clipboard Conversion Suite

- [x] Add Markdown cleanup for common copied-text artifacts.
- [x] Add rich text to plain text conversion.
- [x] Add URL and title extraction helpers for browser-copied content.
- [x] Add whitespace cleanup for repeated blank lines, trailing spaces, and inconsistent line endings.
- [x] Add Markdown link creation from URL and selected title/text when available.
- [ ] Add smart paste helpers for the most common personal writing workflows.
- [x] Add tests and fixtures for every conversion action.

Done when:

- The menu bar exposes a useful set of clipboard transforms beyond HTML to Markdown.
- Each transform has documented input expectations and predictable failure handling.
- Clipboard output is covered by regression tests for normal and edge-case inputs.

### M3: Workflow Automation

- [ ] Add launch-at-login support or document the chosen macOS-native setup path.
- [ ] Add optional hotkey support for the most-used actions.
- [ ] Define reusable action steps for clipboard read, transform, write, and notify.
- [ ] Investigate macOS Shortcuts integration.
- [ ] Investigate macOS Services integration.
- [ ] Decide which integration path is worth implementing first.
- [ ] Document setup and limitations for any automation integration that ships.

Done when:

- At least one action can be triggered without opening the menu bar.
- Launch-at-login has a working or clearly documented path.
- The app has a clear automation direction for future actions.

### M4: Extensible Platform

- [x] Introduce an internal action registry.
- [x] Register menu actions through action metadata instead of direct app-class methods.
- [x] Group actions by category in the menu.
- [x] Add a clear pattern for creating a new action module.
- [x] Add validation for duplicate action ids and invalid action definitions.
- [x] Document the action shape and the minimum requirements for new actions.
- [x] Add sample extension modules that demonstrate text, JSON, and developer utility actions.

Done when:

- A new action can be added by creating or editing an action module and registering metadata.
- The menu bar app shell does not need custom method wiring for each action.
- Preferences, logs, and tests can refer to actions by stable id.

### M5: Preferences and UX Polish

- [x] Add a local preferences file.
- [x] Allow actions to be enabled or disabled through preferences.
- [x] Allow action ordering or grouping to be configured.
- [x] Replace routine success alerts with less intrusive notifications where practical.
- [x] Improve failure messages so they distinguish missing input, unsupported input, conversion failure, and timeout.
- [x] Add a menu item for opening or revealing the preferences file.
- [x] Add a menu item for reloading preferences without restarting the app if practical.

Done when:

- Personal defaults can be changed without editing source code.
- Successful actions do not unnecessarily interrupt the workflow.
- Failures give enough information to fix the input or report a bug.

### M6: Packaging and Distribution

- [x] Preserve `uv` script execution as the development path.
- [x] Document how to run the app from a checkout.
- [ ] Evaluate packaging options for a macOS app bundle.
- [ ] Pick one packaging path for personal use.
- [ ] Document app icon, bundle name, and versioning decisions.
- [ ] Research signing and notarization requirements.
- [ ] Add a lightweight release checklist.

Done when:

- The app can still be run easily during development.
- There is a documented path to install or launch it like a normal macOS menu bar app.
- Distribution work is staged and does not block personal use.

### M7: Reliability and Observability

- [x] Add structured logging for unexpected failures.
- [x] Add a diagnostics menu item with version, config path, and log path.
- [x] Define timeout policy for slow actions.
- [ ] Handle clipboard edge cases, including missing data, large payloads, unsupported types, and permission issues.
- [x] Pin or document dependency versions.
- [x] Add regression tests for conversion bugs as they are discovered.
- [ ] Add a manual smoke-test checklist for menu bar behavior.

Done when:

- Failures leave enough local evidence to debug later.
- Slow or broken actions do not make the app feel stuck.
- Core conversion behavior is protected by tests.

## Acceptance Criteria

- `PLAN.md` exists and can be read as standalone project guidance.
- The current implementation described here matches `menubar.py`.
- Every roadmap milestone has concrete checklist items and a clear done condition.
- The roadmap keeps personal power-user workflows as the first priority.
- Python and `rumps` remain the default implementation stack.
- Clipboard conversion and workflow automation are both first-class feature areas.
- Platform extensibility is staged after the core is refactored and tested.
- Packaging and public distribution do not block earlier useful improvements.

## Open Questions

- How polished should packaging become before the app is considered good enough for daily personal use?
- Should a native Swift rewrite ever be evaluated, or should the project stay Python-first indefinitely?
- Should extensibility remain an internal action registry, or eventually support external plugins?
- Which automation path is most valuable: hotkeys, Shortcuts, Services, or all three?
- Which clipboard transforms are used often enough to deserve first-class menu items?
