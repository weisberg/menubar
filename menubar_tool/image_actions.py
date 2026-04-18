from __future__ import annotations

from pathlib import Path

import cairosvg

from .image_processing import (
    add_border,
    crop_to_square,
    crop_to_visible,
    crop_with_padding,
    invert_black_white,
    make_image_square,
    open_image,
    post_process,
    recolor_all_visible,
    recolor_primary,
    remove_all_matching,
    remove_background,
    to_png_bytes,
    trim_edges,
    use_bg_color_for_black,
)
from .models import ActionContext, ActionResult, MenuAction
from .palette import PaletteEntry, load_palette
from .registry import ActionRegistry


CATEGORY = "Image Tools"


def register_image_actions(registry: ActionRegistry, palette_path: Path | None = None) -> None:
    for action in image_actions(palette_path):
        registry.register(action)


def image_actions(palette_path: Path | None = None) -> tuple[MenuAction, ...]:
    return (
        submenu(
            "image.remove_background",
            "Remove Background",
            (
                image_action(
                    "image.remove_background.corner_color",
                    "Corner Color",
                    lambda image, context: remove_background(
                        image, "corner", context.preferences.image_tolerance()
                    ),
                ),
                image_action(
                    "image.remove_background.white",
                    "White",
                    lambda image, context: remove_background(
                        image, "white", context.preferences.image_tolerance()
                    ),
                ),
                image_action(
                    "image.remove_background.black",
                    "Black",
                    lambda image, context: remove_background(
                        image, "black", context.preferences.image_tolerance()
                    ),
                ),
                image_action(
                    "image.remove_background.majority_color",
                    "Majority Color",
                    lambda image, context: remove_background(
                        image, "majority", context.preferences.image_tolerance()
                    ),
                ),
            ),
        ),
        image_action(
            "image.crop_to_visible",
            "Crop to Visible",
            lambda image, _context: crop_to_visible(image),
            apply_post_processing=False,
        ),
        submenu(
            "image.crop_with_padding",
            "Crop with Padding",
            (
                *tuple(
                    image_action(
                        f"image.crop_with_padding.{label.lower().replace('%', 'pct')}",
                        label,
                        lambda image, _context, value=value, is_percent=is_percent: crop_with_padding(
                            image,
                            value,
                            is_percent=is_percent,
                        ),
                        apply_post_processing=False,
                    )
                    for label, value, is_percent in (
                        ("5px", 5, False),
                        ("10px", 10, False),
                        ("20px", 20, False),
                        ("40px", 40, False),
                        ("60px", 60, False),
                        ("80px", 80, False),
                    )
                ),
                separator("image.crop_with_padding.separator.percent"),
                *tuple(
                    image_action(
                        f"image.crop_with_padding.{label.lower().replace('%', 'pct')}",
                        label,
                        lambda image, _context, value=value, is_percent=True: crop_with_padding(
                            image,
                            value,
                            is_percent=is_percent,
                        ),
                        apply_post_processing=False,
                    )
                    for label, value in (
                        ("2%", 0.02),
                        ("5%", 0.05),
                        ("10%", 0.10),
                        ("15%", 0.15),
                        ("25%", 0.25),
                    )
                ),
            ),
        ),
        submenu(
            "image.trim_edges",
            "Trim Edges",
            tuple(
                image_action(
                    f"image.trim_edges.{amount}px",
                    f"{amount}px",
                    lambda image, _context, amount=amount: trim_edges(image, amount),
                    apply_post_processing=False,
                )
                for amount in (1, 2, 5, 10, 20)
            ),
        ),
        image_action(
            "image.crop_to_square",
            "Crop to Square",
            lambda image, _context: crop_to_square(image),
            apply_post_processing=False,
        ),
        image_action(
            "image.make_square",
            "Make Image Square",
            lambda image, _context: make_image_square(image),
            apply_post_processing=False,
        ),
        submenu(
            "image.add_black_border",
            "Add Black Border",
            tuple(
                image_action(
                    f"image.add_black_border.{amount}px",
                    f"{amount}px",
                    lambda image, _context, amount=amount: add_border(image, amount),
                    apply_post_processing=False,
                )
                for amount in (1, 2, 5, 10, 20)
            ),
        ),
        submenu(
            "image.svg_to_png",
            "SVG to PNG",
            tuple(svg_to_png_action(size) for size in (100, 250, 512, 1024, 1500)),
        ),
        recolor_submenu(
            "image.recolor_primary",
            "Recolor Primary to...",
            recolor_primary,
            palette_path,
        ),
        recolor_submenu(
            "image.recolor_all_visible",
            "Recolor All Visible to...",
            recolor_all_visible,
            palette_path,
        ),
        separator("image.separator.cleanup"),
        image_action(
            "image.remove_all_matching",
            "Remove All (not just corners)",
            lambda image, context: remove_all_matching(image, context.preferences.image_tolerance()),
        ),
        image_action(
            "image.invert_bw",
            "Invert B/W",
            lambda image, _context: invert_black_white(image),
        ),
        image_action(
            "image.use_bg_color_for_black",
            "Use BG Color for Black",
            lambda image, context: use_bg_color_for_black(
                image,
                context.preferences.image_tolerance(),
            ),
        ),
        toggle_action(
            "image.option.auto_crop",
            "Auto-Crop",
            getter=lambda context: context.preferences.image_auto_crop(),
            setter=lambda context, enabled: context.preferences.set_image_auto_crop(enabled),
        ),
        toggle_action(
            "image.option.always_square",
            "Always Square",
            getter=lambda context: context.preferences.image_always_square(),
            setter=lambda context, enabled: context.preferences.set_image_always_square(enabled),
        ),
        separator("image.separator.tolerance"),
        submenu(
            "image.tolerance",
            "Tolerance",
            tuple(tolerance_action(value) for value in (0.02, 0.05, 0.10, 0.15, 0.20)),
        ),
    )


def image_action(
    action_id: str,
    title: str,
    transform,
    *,
    apply_post_processing: bool = True,
) -> MenuAction:
    def run(context: ActionContext) -> ActionResult:
        image_data = context.clipboard.read_image_bytes()
        if image_data is None:
            return ActionResult.failure(
                "No Image Found",
                f"{title} needs an image on the clipboard.",
            )

        try:
            image = open_image(image_data[0])
            image = transform(image, context)
            if apply_post_processing:
                image = post_process(
                    image,
                    context.preferences.image_auto_crop(),
                    context.preferences.image_always_square(),
                )
            context.clipboard.write_png(to_png_bytes(image))
        except Exception as exc:
            context.logger.exception("image action failed: %s", action_id)
            return ActionResult.failure("Image Action Failed", str(exc))

        return ActionResult.success("Clipboard Updated", f"{title} wrote a PNG to the clipboard.")

    return MenuAction(
        id=action_id,
        title=title,
        category=CATEGORY,
        requires=("image",),
        run=run,
    )


def svg_to_png_action(size: int) -> MenuAction:
    def run(context: ActionContext) -> ActionResult:
        svg = context.clipboard.read_text()
        if not svg or "<svg" not in svg.lower():
            return ActionResult.failure(
                "No SVG Found",
                f"SVG to PNG {size}px needs SVG text on the clipboard.",
            )

        try:
            png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=size)
            image = open_image(png)
            image = post_process(
                image,
                context.preferences.image_auto_crop(),
                context.preferences.image_always_square(),
            )
            context.clipboard.write_png(to_png_bytes(image))
        except Exception as exc:
            context.logger.exception("svg conversion failed")
            return ActionResult.failure("SVG Conversion Failed", str(exc))

        return ActionResult.success(
            "Clipboard Updated",
            f"SVG converted to a {size}px PNG.",
        )

    return MenuAction(
        id=f"image.svg_to_png.{size}px",
        title=f"{size}px",
        category=CATEGORY,
        requires=("text",),
        run=run,
    )


def recolor_submenu(
    action_id: str,
    title: str,
    transform,
    palette_path: Path | None,
) -> MenuAction:
    children = []
    for index, entry in enumerate(load_palette(palette_path)):
        if entry.separator:
            children.append(separator(f"{action_id}.separator.{index}"))
            continue
        children.append(recolor_action(action_id, entry, transform))
    return submenu(action_id, title, tuple(children))


def recolor_action(action_id: str, entry: PaletteEntry, transform) -> MenuAction:
    assert entry.label is not None
    assert entry.hex is not None
    slug = entry.label.lower().replace("%", "pct").replace(" ", "_")
    return image_action(
        f"{action_id}.{slug}",
        entry.title,
        lambda image, _context, hex_value=entry.hex: transform(image, hex_value),
    )


def toggle_action(action_id: str, title: str, getter, setter) -> MenuAction:
    def run(context: ActionContext) -> ActionResult:
        next_value = not getter(context)
        setter(context, next_value)
        return ActionResult.success(
            "Option Updated",
            f"{title} is now {'on' if next_value else 'off'}.",
        )

    return MenuAction(
        id=action_id,
        title=title,
        category=CATEGORY,
        requires=(),
        run=run,
        checked=getter,
        rebuild_menu_after=True,
    )


def tolerance_action(value: float) -> MenuAction:
    label = f"{round(value * 100):g}%"

    def run(context: ActionContext) -> ActionResult:
        context.preferences.set_image_tolerance(value)
        return ActionResult.success(
            "Tolerance Updated",
            f"Image tolerance is now {label}.",
        )

    return MenuAction(
        id=f"image.tolerance.{label.lower().replace('%', 'pct')}",
        title=label,
        category=CATEGORY,
        requires=(),
        run=run,
        checked=lambda context, value=value: abs(context.preferences.image_tolerance() - value) < 0.0001,
        rebuild_menu_after=True,
    )


def submenu(action_id: str, title: str, children: tuple[MenuAction, ...]) -> MenuAction:
    return MenuAction(
        id=action_id,
        title=title,
        category=CATEGORY,
        requires=(),
        children=children,
    )


def separator(action_id: str) -> MenuAction:
    return MenuAction(
        id=action_id,
        title="",
        category=CATEGORY,
        requires=(),
        separator=True,
    )
