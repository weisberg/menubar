from __future__ import annotations

import hashlib
import importlib.util
import inspect
import logging
import sys
from pathlib import Path

from .decorators import action_from_decorated_function
from .models import MenuAction


SKIPPED_DIRS = {
    ".git",
    ".pytest_cache",
    "__pycache__",
    ".venv",
    "tests",
    "menubar_tool",
}
SKIPPED_FILES = {"menubar.py"}
LOCAL_MODULE_PREFIX = "menubar_local_"


def discover_decorated_actions(root: Path, logger: logging.Logger) -> list[MenuAction]:
    _purge_stale_local_modules()
    actions: list[MenuAction] = []
    for path in candidate_action_files(root):
        try:
            module = load_module_from_path(path)
        except Exception:
            logger.exception("could not load local action module: %s", path)
            continue

        for _name, value in inspect.getmembers(module, inspect.isfunction):
            if not hasattr(value, "__menubar_action__"):
                continue
            try:
                actions.append(action_from_decorated_function(value))
            except Exception:
                logger.exception("could not register decorated action from %s", path)
    return actions


def candidate_action_files(root: Path) -> list[Path]:
    files: list[Path] = []
    actions_dir = root / "actions"
    if actions_dir.exists():
        files.extend(_python_files(actions_dir))

    for name in ("menubar_actions.py", "local_actions.py"):
        path = root / name
        if path.exists():
            files.append(path)

    return sorted(set(files))


def load_module_from_path(path: Path):
    module_name = _module_name_for_path(path)
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not import {path}.")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _module_name_for_path(path: Path) -> str:
    digest = hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:16]
    return f"{LOCAL_MODULE_PREFIX}{digest}"


def _purge_stale_local_modules() -> None:
    for name in [name for name in sys.modules if name.startswith(LOCAL_MODULE_PREFIX)]:
        del sys.modules[name]


def _python_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*.py"):
        parts = set(path.relative_to(root).parts)
        if parts & SKIPPED_DIRS:
            continue
        if path.name.startswith("_") or path.name in SKIPPED_FILES:
            continue
        files.append(path)
    return files
