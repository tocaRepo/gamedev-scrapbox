from collections import deque
from pathlib import Path
import sys

from PIL import Image


def is_background(pixel, tolerance):
    r, g, b, a = pixel
    return a == 0 or (r >= tolerance and g >= tolerance and b >= tolerance)


def neighbor_indexes(index, width, height):
    x = index % width
    y = index // width

    for neighbor_y in range(max(0, y - 1), min(height, y + 2)):
        row_offset = neighbor_y * width
        for neighbor_x in range(max(0, x - 1), min(width, x + 2)):
            if neighbor_x == x and neighbor_y == y:
                continue
            yield row_offset + neighbor_x


def find_outside_background(img, tolerance):
    width, height = img.size
    pixels = list(img.getdata())
    total_pixels = width * height
    outside_background = bytearray(total_pixels)
    queue = deque()

    def add_if_background(index):
        if outside_background[index] or not is_background(pixels[index], tolerance):
            return
        outside_background[index] = 1
        queue.append(index)

    for x in range(width):
        add_if_background(x)
        add_if_background((height - 1) * width + x)

    for y in range(height):
        add_if_background(y * width)
        add_if_background(y * width + width - 1)

    while queue:
        current = queue.popleft()
        for neighbor in neighbor_indexes(current, width, height):
            add_if_background(neighbor)

    return outside_background


def find_components(object_mask, width, height, min_area):
    total_pixels = width * height

    visited = bytearray(total_pixels)
    components = []

    for start in range(total_pixels):
        if visited[start] or not object_mask[start]:
            continue

        queue = deque([start])
        visited[start] = 1
        area = 0
        min_x = width
        min_y = height
        max_x = -1
        max_y = -1

        while queue:
            current = queue.popleft()
            area += 1
            x = current % width
            y = current // width

            min_x = min(min_x, x)
            min_y = min(min_y, y)
            max_x = max(max_x, x)
            max_y = max(max_y, y)

            for neighbor in neighbor_indexes(current, width, height):
                if visited[neighbor] or not object_mask[neighbor]:
                    continue
                visited[neighbor] = 1
                queue.append(neighbor)

        if area >= min_area:
            components.append(
                {
                    "area": area,
                    "bbox": (min_x, min_y, max_x + 1, max_y + 1),
                }
            )

    return sorted(components, key=lambda component: (component["bbox"][1], component["bbox"][0]))


def make_outside_background_transparent(crop, bbox, outside_background, source_width):
    transparent = Image.new("RGBA", crop.size, (0, 0, 0, 0))
    output_pixels = []
    left, top, right, bottom = bbox
    crop_pixels = list(crop.getdata())

    for y in range(top, bottom):
        row_offset = y * source_width
        crop_row_offset = (y - top) * crop.width
        for x in range(left, right):
            source_index = row_offset + x
            crop_index = crop_row_offset + (x - left)
            pixel = crop_pixels[crop_index]

            if outside_background[source_index]:
                output_pixels.append((0, 0, 0, 0))
                continue

            if pixel[3] == 0:
                output_pixels.append((0, 0, 0, 0))
                continue

            output_pixels.append(pixel)

    transparent.putdata(output_pixels)
    return transparent


def cleanup_crop_edges(img, tolerance):
    width, height = img.size
    pixels = list(img.getdata())
    total_pixels = width * height
    cleanup_mask = bytearray(total_pixels)
    queue = deque()

    def add_if_cleanup_pixel(index):
        if cleanup_mask[index] or not is_background(pixels[index], tolerance):
            return
        cleanup_mask[index] = 1
        queue.append(index)

    for x in range(width):
        add_if_cleanup_pixel(x)
        add_if_cleanup_pixel((height - 1) * width + x)

    for y in range(height):
        add_if_cleanup_pixel(y * width)
        add_if_cleanup_pixel(y * width + width - 1)

    while queue:
        current = queue.popleft()
        for neighbor in neighbor_indexes(current, width, height):
            add_if_cleanup_pixel(neighbor)

    output_pixels = []
    for index, pixel in enumerate(pixels):
        if cleanup_mask[index]:
            output_pixels.append((0, 0, 0, 0))
        else:
            output_pixels.append(pixel)

    cleaned = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cleaned.putdata(output_pixels)
    return cleaned


def trim_transparent_edges(img):
    bbox = img.getbbox()
    if not bbox:
        return img
    return img.crop(bbox)


def with_padding(img, padding):
    if padding == 0:
        return img

    padded = Image.new(
        "RGBA",
        (img.width + padding * 2, img.height + padding * 2),
        (0, 0, 0, 0),
    )
    padded.paste(img, (padding, padding), img)
    return padded


def unique_output_path(folder_path, base_name):
    output_path = folder_path / base_name
    if not output_path.exists():
        return output_path

    stem = output_path.stem
    suffix = output_path.suffix
    counter = 2

    while True:
        candidate = folder_path / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def extract_objects(image_path, tolerance=245, min_area=20, padding=0, cleanup_tolerance=235):
    image_path = Path(image_path)
    output_folder = image_path.parent

    with Image.open(image_path) as img:
        img = img.convert("RGBA")
        width, height = img.size
        outside_background = find_outside_background(img, tolerance)
        object_mask = bytearray(
            0 if outside_background[index] else 1
            for index in range(width * height)
        )
        components = find_components(object_mask, width, height, min_area)

        if not components:
            print("No objects found in the image.")
            return []

        saved_paths = []
        for index, component in enumerate(components, start=1):
            crop = img.crop(component["bbox"])
            crop = make_outside_background_transparent(
                crop,
                component["bbox"],
                outside_background,
                width,
            )
            crop = cleanup_crop_edges(crop, cleanup_tolerance)
            crop = trim_transparent_edges(crop)
            crop = with_padding(crop, padding)

            output_name = f"{image_path.stem}_object_{index:03d}.png"
            output_path = unique_output_path(output_folder, output_name)
            crop.save(output_path)
            saved_paths.append(output_path)
            print(f"Saved: {output_path.name}")

    return saved_paths


def main():
    image_path = r"target\target.png"
    tolerance = 252
    min_area = 20
    padding = 0
    cleanup_tolerance = 70

    image_path = Path(image_path)
    if not image_path.exists():
        print(f"Input file does not exist: {image_path}")
        return 1
    if not image_path.is_file():
        print(f"Input path is not a file: {image_path}")
        return 1
    if image_path.suffix.lower() != ".png":
        print(f"Input file must be a PNG: {image_path}")
        return 1

    try:
        saved_paths = extract_objects(
            image_path,
            tolerance=tolerance,
            min_area=min_area,
            padding=padding,
            cleanup_tolerance=cleanup_tolerance,
        )
    except OSError as exc:
        print(f"Error opening or saving PNG: {exc}")
        return 1

    if not saved_paths:
        return 1

    print(f"Extracted {len(saved_paths)} object(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
