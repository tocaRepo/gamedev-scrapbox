
from PIL import Image
import os
import glob


def trim_png_folder(folder_path):
    """
    Trims all transparent edges from PNG images in the specified folder.
    Creates a 'trimmed' subfolder inside the given folder and saves trimmed images there.

    :param folder_path: Absolute path to folder containing only PNG images
    """
    trimmed_folder = os.path.join(folder_path, "trimmed")
    os.makedirs(trimmed_folder, exist_ok=True)

    png_files = glob.glob(os.path.join(folder_path, "*.png"))
    if not png_files:
        print("No PNG files found in the specified folder.")
        return

    for file_path in png_files:
        try:
            img = Image.open(file_path)
            # Ensure image has alpha channel
            if img.mode != "RGBA":
                img = img.convert("RGBA")

            # Get bounding box of non-transparent pixels
            bbox = img.getbbox()
            if bbox:
                cropped = img.crop(bbox)
                base_name = os.path.basename(file_path)
                save_path = os.path.join(trimmed_folder, base_name)
                cropped.save(save_path)
                print(f"Trimmed and saved: {base_name}")
            else:
                print(f"Image {file_path} is fully transparent, skipping.")
        except Exception as e:
            print(f"Error processing {file_path}: {e}")


if __name__ == "__main__":
    # Specify the absolute path of the folder containing PNGs here
    ABSOLUTE_PATH = "C:\ABSOLUTE_PATH"
    trim_png_folder(ABSOLUTE_PATH)
