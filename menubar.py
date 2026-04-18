#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "rumps",
#     "markdownify",
#     "pyobjc-framework-Cocoa",
#     "pillow",
#     "pyyaml",
#     "cairosvg",
# ]
# ///

from menubar_tool.app import main


if __name__ == "__main__":
    main()
