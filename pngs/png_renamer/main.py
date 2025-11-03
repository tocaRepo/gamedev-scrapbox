
# png_renamer.py
import os
import glob
import shutil


def rename_png_folder(folder_path, prefix):
    """
    Renames all PNG images in the specified folder sequentially with the given prefix.
    Creates a 'renamed' subfolder inside the folder and saves the renamed images there.

    :param folder_path: Absolute path to folder containing PNG images
    :param prefix: Word to prefix the renamed files, e.g., "character"
    """
    renamed_folder = os.path.join(folder_path, "renamed")
    os.makedirs(renamed_folder, exist_ok=True)

    # Get PNG files sorted by name
    png_files = sorted(glob.glob(os.path.join(folder_path, "*.png")))
    if not png_files:
        print("No PNG files found in the specified folder.")
        return

    for index, file_path in enumerate(png_files, start=1):
        base_name = f"{prefix}_{index}.png"
        save_path = os.path.join(renamed_folder, base_name)
        shutil.copy(file_path, save_path)
        print(f"Renamed {os.path.basename(file_path)} → {base_name}")


if __name__ == "__main__":
    # Specify the absolute path to the folder and prefix here
    ABSOLUTE_PATH = "C:\ABSOLUTE_PATH"
    PREFIX = "character_walk"
    rename_png_folder(ABSOLUTE_PATH, PREFIX)
