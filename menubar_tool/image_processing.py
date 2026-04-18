from __future__ import annotations

import io
from collections import Counter, deque

from PIL import Image, ImageOps


Color = tuple[int, int, int]


def open_image(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGBA")


def to_png_bytes(image: Image.Image) -> bytes:
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def hex_to_rgb(value: str) -> Color:
    value = value.strip().lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def remove_background(image: Image.Image, mode: str, tolerance: float) -> Image.Image:
    image = image.convert("RGBA")
    target = background_target(image, mode)
    return flood_clear_edges(image, target, tolerance)


def remove_all_matching(image: Image.Image, tolerance: float) -> Image.Image:
    image = image.convert("RGBA")
    target = majority_edge_color(image)
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            if color_matches(pixel[:3], target, tolerance):
                pixels[x, y] = (pixel[0], pixel[1], pixel[2], 0)
    return image


def crop_to_visible(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        return image
    return image.crop(bbox)


def crop_with_padding(image: Image.Image, padding: int | float, is_percent: bool = False) -> Image.Image:
    cropped = crop_to_visible(image)
    width, height = cropped.size
    if is_percent:
        amount = round(max(width, height) * float(padding))
    else:
        amount = int(padding)
    return ImageOps.expand(cropped, border=max(0, amount), fill=(0, 0, 0, 0))


def trim_edges(image: Image.Image, amount: int) -> Image.Image:
    width, height = image.size
    amount = max(0, int(amount))
    if amount == 0 or amount * 2 >= width or amount * 2 >= height:
        return image
    return image.crop((amount, amount, width - amount, height - amount))


def crop_to_square(image: Image.Image) -> Image.Image:
    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    return image.crop((left, top, left + side, top + side))


def make_image_square(image: Image.Image, fill=(0, 0, 0, 0)) -> Image.Image:
    width, height = image.size
    side = max(width, height)
    output = Image.new("RGBA", (side, side), fill)
    output.alpha_composite(image.convert("RGBA"), ((side - width) // 2, (side - height) // 2))
    return output


def add_border(image: Image.Image, amount: int, color=(0, 0, 0, 255)) -> Image.Image:
    return ImageOps.expand(image.convert("RGBA"), border=max(0, int(amount)), fill=color)


def recolor_primary(image: Image.Image, hex_color: str) -> Image.Image:
    image = image.convert("RGBA")
    target = primary_visible_color(image)
    return recolor_matching(image, target, hex_to_rgb(hex_color), tolerance=0.05)


def recolor_all_visible(image: Image.Image, hex_color: str) -> Image.Image:
    image = image.convert("RGBA")
    replacement = hex_to_rgb(hex_color)
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if alpha:
                pixels[x, y] = (*replacement, alpha)
    return image


def invert_black_white(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if not alpha:
                continue
            luminance = round((red + green + blue) / 3)
            inverted = 255 - luminance
            pixels[x, y] = (inverted, inverted, inverted, alpha)
    return image


def use_bg_color_for_black(image: Image.Image, tolerance: float) -> Image.Image:
    image = image.convert("RGBA")
    target = majority_edge_color(image)
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if alpha and color_matches((red, green, blue), (0, 0, 0), tolerance):
                pixels[x, y] = (*target, alpha)
    return image


def post_process(image: Image.Image, auto_crop: bool, always_square: bool) -> Image.Image:
    if auto_crop:
        image = crop_to_visible(image)
    if always_square:
        image = make_image_square(image)
    return image


def background_target(image: Image.Image, mode: str) -> Color:
    if mode == "white":
        return (255, 255, 255)
    if mode == "black":
        return (0, 0, 0)
    if mode == "majority":
        return majority_edge_color(image)
    return corner_color(image)


def corner_color(image: Image.Image) -> Color:
    width, height = image.size
    pixels = image.load()
    corners = [
        pixels[0, 0][:3],
        pixels[width - 1, 0][:3],
        pixels[0, height - 1][:3],
        pixels[width - 1, height - 1][:3],
    ]
    return Counter(corners).most_common(1)[0][0]


def majority_edge_color(image: Image.Image) -> Color:
    width, height = image.size
    pixels = image.load()
    colors = []
    for x in range(width):
        colors.append(pixels[x, 0][:3])
        colors.append(pixels[x, height - 1][:3])
    for y in range(height):
        colors.append(pixels[0, y][:3])
        colors.append(pixels[width - 1, y][:3])
    return Counter(colors).most_common(1)[0][0]


def primary_visible_color(image: Image.Image) -> Color:
    pixels = image.load()
    width, height = image.size
    colors = []
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if alpha:
                colors.append((red, green, blue))
    if not colors:
        return (0, 0, 0)
    return Counter(colors).most_common(1)[0][0]


def flood_clear_edges(image: Image.Image, target: Color, tolerance: float) -> Image.Image:
    pixels = image.load()
    width, height = image.size
    queue = deque()
    seen = set()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in seen:
            continue
        seen.add((x, y))

        red, green, blue, alpha = pixels[x, y]
        if not alpha or not color_matches((red, green, blue), target, tolerance):
            continue

        pixels[x, y] = (red, green, blue, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                queue.append((nx, ny))

    return image


def recolor_matching(
    image: Image.Image,
    target: Color,
    replacement: Color,
    tolerance: float,
) -> Image.Image:
    pixels = image.load()
    width, height = image.size
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            if alpha and color_matches((red, green, blue), target, tolerance):
                pixels[x, y] = (*replacement, alpha)
    return image


def color_matches(color: Color, target: Color, tolerance: float) -> bool:
    threshold = max(0.0, min(1.0, tolerance)) * 255
    return all(abs(color[index] - target[index]) <= threshold for index in range(3))
