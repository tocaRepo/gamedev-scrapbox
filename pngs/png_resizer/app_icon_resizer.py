from PIL import Image
import os
import glob


def resize_png_folder(folder_path, target_height, output_folder):
    """
    Resizes all PNG images in the specified folder to the target height (keeping aspect ratio)
    and saves them in a single 'resized' folder under the name icon_TARGETSIZE.png.

    :param folder_path: Path to folder containing PNG files
    :param target_height: Desired height in pixels
    :param output_folder: Path to the output folder "resized"
    """

    os.makedirs(output_folder, exist_ok=True)

    png_files = glob.glob(os.path.join(folder_path, "*.png"))
    if not png_files:
        print("No PNG files found in folder:", folder_path)
        return

    # Use the first PNG file as the source image
    file_path = png_files[0]

    try:
        img = Image.open(file_path)

        if img.mode != "RGBA":
            img = img.convert("RGBA")

        width, height = img.size
        new_width = int((target_height / height) * width)

        resized_img = img.resize((new_width, target_height), Image.ANTIALIAS)

        save_path = os.path.join(output_folder, f"icon_{target_height}.png")
        resized_img.save(save_path)

        print(f"Saved icon_{target_height}.png ({new_width}x{target_height})")

    except Exception as e:
        print("Error:", e)


def main():
    INPUT_FOLDER = r"target"
    OUTPUT_FOLDER = os.path.join(INPUT_FOLDER, "resized")

    TARGET_SIZES = [
        36, 48, 57, 72, 76, 96, 114, 120, 144, 152, 167, 180, 192
    ]

    for size in TARGET_SIZES:
        resize_png_folder(INPUT_FOLDER, size, OUTPUT_FOLDER)


def resize_app_icons(folder_path):
    """GUI-friendly wrapper: generates all standard app icon sizes from the first PNG in folder_path."""
    output_folder = os.path.join(folder_path, "resized")
    sizes = [36, 48, 57, 72, 76, 96, 114, 120, 144, 152, 167, 180, 192]
    for size in sizes:
        resize_png_folder(folder_path, size, output_folder)

if __name__ == "__main__":
    main()
