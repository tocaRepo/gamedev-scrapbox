
from PIL import Image
import os
import glob
import math


def create_tileset(folder_path, tiles_per_row=None, padding=2):
    """
    Creates a tileset from uniformly sized PNGs in a folder, with optional padding between tiles.
    :param folder_path: Folder containing PNGs
    :param tiles_per_row: Number of tiles per row (default is ceil(sqrt(total_tiles)))
    :param padding: Number of pixels between tiles
    """
    png_files = sorted(glob.glob(os.path.join(folder_path, "*.png")))
    if not png_files:
        print("No PNG files found in the specified folder.")
        return

    # Open all images
    images = [Image.open(f).convert("RGBA") for f in png_files]
    tile_width, tile_height = images[0].size  # assume uniform size

    # Determine grid layout
    num_images = len(images)
    if not tiles_per_row:
        tiles_per_row = math.ceil(math.sqrt(num_images))
    num_rows = math.ceil(num_images / tiles_per_row)

    # Calculate final tileset size including padding
    tileset_width = tiles_per_row * tile_width + (tiles_per_row - 1) * padding
    tileset_height = num_rows * tile_height + (num_rows - 1) * padding

    tileset = Image.new("RGBA", (tileset_width, tileset_height), (0, 0, 0, 0))

    for idx, img in enumerate(images):
        row = idx // tiles_per_row
        col = idx % tiles_per_row
        x = col * (tile_width + padding)
        y = row * (tile_height + padding)
        tileset.paste(img, (x, y), img)  # paste exactly with padding

    output_path = os.path.join(folder_path, "tileset.png")
    tileset.save(output_path)
    print(f"Tileset saved as {output_path}")


if __name__ == "__main__":
    ABSOLUTE_PATH = r"target\resized"
    TILES_PER_ROW = None  # Optional, force number of tiles per row
    PADDING = 3  # pixels between tiles

    create_tileset(ABSOLUTE_PATH, TILES_PER_ROW, PADDING)
