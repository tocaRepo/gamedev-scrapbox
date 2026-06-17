from PIL import Image
import os
import glob


def resize_png_folder(folder_path, target_width, target_height):
    """
    Resizes all PNG images in the specified folder to the target width and height.
    Saves resized images into a 'resized' subfolder inside the folder.

    :param folder_path: Absolute path to folder containing PNG images
    :param target_width: Desired width in pixels
    :param target_height: Desired height in pixels
    """
    resized_folder = os.path.join(folder_path, "resized")
    os.makedirs(resized_folder, exist_ok=True)

    png_files = glob.glob(os.path.join(folder_path, "*.png"))
    if not png_files:
        print("No PNG files found in the specified folder.")
        return

    for file_path in png_files:
        try:
            img = Image.open(file_path)
            # Ensure RGBA to preserve transparency
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            resized_img = img.resize(
                (target_width, target_height), Image.ANTIALIAS)

            base_name = os.path.basename(file_path)
            save_path = os.path.join(resized_folder, base_name)
            resized_img.save(save_path)
            print(f"Resized {base_name} -> {target_width}x{target_height}")
        except Exception as e:
            print(f"Error processing {file_path}: {e}")


if __name__ == "__main__":
    # Absolute path to the folder containing PNGs
    ABSOLUTE_PATH = r"target"
    # Set your desired width and height here.
    TARGET_WIDTH = 72
    TARGET_HEIGHT = 94
    resize_png_folder(ABSOLUTE_PATH, TARGET_WIDTH, TARGET_HEIGHT)
