from collections import deque
from pathlib import Path

from PIL import Image


OUTPUT_FOLDER_NAME = "white_background_removal"


def is_white_background_pixel(pixel, threshold):
    r, g, b, a = pixel
    return a == 0 or (r >= threshold and g >= threshold and b >= threshold)


def neighbor_indexes(index, width, height):
    x = index % width
    y = index // width

    for neighbor_y in range(max(0, y - 1), min(height, y + 2)):
        row_offset = neighbor_y * width
        for neighbor_x in range(max(0, x - 1), min(width, x + 2)):
            if neighbor_x == x and neighbor_y == y:
                continue
            yield row_offset + neighbor_x


def find_edge_connected_background(img, threshold):
    width, height = img.size
    pixels = list(img.getdata())
    total_pixels = width * height
    background_mask = bytearray(total_pixels)
    queue = deque()

    def add_if_background(index):
        if background_mask[index] or not is_white_background_pixel(
            pixels[index],
            threshold,
        ):
            return
        background_mask[index] = 1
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

    return background_mask


def make_mask_transparent(img, background_mask):
    pixels = list(img.getdata())
    output_pixels = []

    for index, pixel in enumerate(pixels):
        if background_mask[index]:
            output_pixels.append((0, 0, 0, 0))
        else:
            output_pixels.append(pixel)

    output = Image.new("RGBA", img.size, (0, 0, 0, 0))
    output.putdata(output_pixels)
    return output


def remove_white_background(img, white_threshold=245, edge_smoothing_threshold=235):
    img = img.convert("RGBA")

    background_mask = find_edge_connected_background(img, white_threshold)
    output = make_mask_transparent(img, background_mask)

    if edge_smoothing_threshold is not None:
        smoothing_mask = find_edge_connected_background(
            output,
            edge_smoothing_threshold,
        )
        output = make_mask_transparent(output, smoothing_mask)

    return output


def remove_white_background_folder(
    folder_path,
    white_threshold=245,
    edge_smoothing_threshold=235,
):
    """
    Removes edge-connected white backgrounds from PNG images in a folder.
    Saves processed PNG copies into a 'white_background_removal' subfolder.

    :param folder_path: Absolute path to folder containing PNG images
    :param white_threshold: RGB value from 0-255 used for the first background pass
    :param edge_smoothing_threshold: RGB value from 0-255 used for connected edge cleanup
    """
    folder_path = Path(folder_path)

    if not folder_path.exists():
        print(f"Input folder does not exist: {folder_path}")
        return []
    if not folder_path.is_dir():
        print(f"Input path is not a folder: {folder_path}")
        return []

    output_folder = folder_path / OUTPUT_FOLDER_NAME
    output_folder.mkdir(exist_ok=True)

    png_files = sorted(folder_path.glob("*.png"))
    if not png_files:
        print("No PNG files found in the specified folder.")
        return []

    saved_paths = []
    for file_path in png_files:
        try:
            with Image.open(file_path) as img:
                output = remove_white_background(
                    img,
                    white_threshold=white_threshold,
                    edge_smoothing_threshold=edge_smoothing_threshold,
                )

            save_path = output_folder / file_path.name
            output.save(save_path)
            saved_paths.append(save_path)
            print(f"Removed white background: {file_path.name}")
        except Exception as exc:
            print(f"Error processing {file_path}: {exc}")

    return saved_paths


if __name__ == "__main__":
    # Specify the absolute path of the folder containing PNGs here.
    ABSOLUTE_PATH = r"target"
    WHITE_THRESHOLD = 245
    EDGE_SMOOTHING_THRESHOLD = 145
    remove_white_background_folder(
        ABSOLUTE_PATH,
        white_threshold=WHITE_THRESHOLD,
        edge_smoothing_threshold=EDGE_SMOOTHING_THRESHOLD,
    )
