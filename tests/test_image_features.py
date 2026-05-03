import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from menubar_tool.default_actions import build_registry
from menubar_tool.image_actions import image_actions
from menubar_tool.image_processing import (
    crop_to_square,
    crop_to_visible,
    crop_with_padding,
    make_image_square,
    remove_background,
)
from menubar_tool.palette import load_palette, parse_palette
from menubar_tool.preferences import Preferences


def child_titles(action_id):
    action = next(action for action in image_actions() if action.id == action_id)
    return [child.title if not child.separator else "separator" for child in action.children]


class ImageFeatureTests(unittest.TestCase):
    def test_remove_background_submenu_matches_screenshot(self):
        self.assertEqual(
            ["Corner Color", "White", "Black", "Majority Color"],
            child_titles("image.remove_background"),
        )

    def test_crop_with_padding_submenu_matches_screenshot(self):
        self.assertEqual(
            [
                "5px",
                "10px",
                "20px",
                "40px",
                "60px",
                "80px",
                "separator",
                "2%",
                "5%",
                "10%",
                "15%",
                "25%",
            ],
            child_titles("image.crop_with_padding"),
        )

    def test_svg_size_submenu_matches_screenshot(self):
        self.assertEqual(
            ["100px", "250px", "512px", "1024px", "1500px"],
            child_titles("image.svg_to_png"),
        )

    def test_tolerance_submenu_matches_screenshot(self):
        self.assertEqual(
            ["2%", "5%", "10%", "15%", "20%"],
            child_titles("image.tolerance"),
        )

    def test_palette_loads_default_yaml_order(self):
        entries = load_palette()
        titles = [entry.title for entry in entries]

        self.assertIn("Bright Red (#F6001E)", titles)
        self.assertIn("100% Black (#000000)", titles)
        self.assertIn("separator", titles)

    def test_registry_uses_palette_path_from_preferences(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            palette_path = root / "colors.yaml"
            palette_path.write_text(
                "\n".join(
                    [
                        "palette:",
                        "  - label: Custom Blue",
                        "    hex: '#123ABC'",
                    ]
                )
            )
            preferences = Preferences.defaults(root / "preferences.json")
            preferences.data["image"]["palette_path"] = str(palette_path)

            registry = build_registry(root=root, preferences=preferences)

        self.assertIn("image.recolor_primary.custom_blue", registry.ids())

    def test_load_palette_logs_when_yaml_is_invalid(self):
        with TemporaryDirectory() as temp_dir:
            palette_path = Path(temp_dir) / "colors.yaml"
            palette_path.write_text("palette:\n  - label: Bad\n    hex: zzz")
            with self.assertLogs("menubar", level="ERROR") as captured:
                entries = load_palette(palette_path)

        self.assertTrue(any("invalid palette" in line for line in captured.output))
        self.assertTrue(any(entry.label == "Bright Red" for entry in entries if not entry.separator))

    def test_load_palette_falls_back_when_file_is_not_utf8(self):
        with TemporaryDirectory() as temp_dir:
            palette_path = Path(temp_dir) / "colors.yaml"
            palette_path.write_bytes(b"\xff\xfe\x00\x01not utf-8")
            with self.assertLogs("menubar", level="ERROR") as captured:
                entries = load_palette(palette_path)

        self.assertTrue(any("could not read palette" in line for line in captured.output))
        self.assertTrue(any(entry.label == "Bright Red" for entry in entries if not entry.separator))

    def test_parse_palette_accepts_separators_without_fake_color(self):
        entries = parse_palette(
            [
                {"label": "One", "hex": "#111111"},
                {"separator": True},
                {"label": "Two", "hex": "222222"},
            ]
        )

        self.assertEqual("One (#111111)", entries[0].title)
        self.assertTrue(entries[1].separator)
        self.assertEqual("Two (#222222)", entries[2].title)

    def test_toggle_and_tolerance_actions_request_menu_rebuild(self):
        actions = list(image_actions())
        toggle = next(a for a in actions if a.id == "image.option.auto_crop")
        tolerance_parent = next(a for a in actions if a.id == "image.tolerance")

        self.assertTrue(toggle.rebuild_menu_after)
        self.assertTrue(all(child.rebuild_menu_after for child in tolerance_parent.children))

    def test_remove_background_clears_corner_color(self):
        image = Image.new("RGBA", (3, 3), (255, 255, 255, 255))
        image.putpixel((1, 1), (255, 0, 0, 255))

        output = remove_background(image, "corner", 0.02)

        self.assertEqual(0, output.getpixel((0, 0))[3])
        self.assertEqual(255, output.getpixel((1, 1))[3])

    def test_crop_to_visible_uses_alpha_bounds(self):
        image = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
        image.putpixel((2, 3), (255, 0, 0, 255))

        self.assertEqual((1, 1), crop_to_visible(image).size)

    def test_square_and_padding_helpers(self):
        image = Image.new("RGBA", (4, 2), (255, 0, 0, 255))

        self.assertEqual((2, 2), crop_to_square(image).size)
        self.assertEqual((4, 4), make_image_square(image).size)
        self.assertEqual((6, 4), crop_with_padding(image, 1).size)


if __name__ == "__main__":
    unittest.main()
