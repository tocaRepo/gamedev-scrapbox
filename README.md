

# Gamedev-Scrapbox

Welcome to Gamedev-Scrapbox, your messy, gritty little toolbox for **PNGs**. If you have a folder full of images that need trimming, renaming, or resizing, this is your playground. Think of it like a garage full of tools, but instead of wrenches and hammers, you get scripts that slice pixels, rename your art, and shrink things down.

---

## 🛠️ Folder Structure

> ```
> pngs/
> │
> ├─ png_trimmer/       # Trim transparent edges from PNGs
> ├─ png_renamer/       # Rename PNGs sequentially
> └─ png_resizer/       # Resize PNGs to a target height while keeping proportions
> ```


---

## 📜 Scripts Overview

### 1. PNG Trimmer

* **Purpose:** Cuts away all the transparent edges around your PNGs, pixel-perfect.
* **Usage:**
    1.  Set `ABSOLUTE_PATH` in `png_trimmer.py` to the folder containing your PNGs.
    2.  Run `python png_trimmer.py`.
    3.  Look inside the `trimmed` folder for your perfectly trimmed images.

### 2. PNG Renamer

* **Purpose:** Renames all PNGs sequentially with a prefix like `character_1.png`, `character_2.png`, etc.
* **Usage:**
    1.  Set `ABSOLUTE_PATH` and `PREFIX` in `png_renamer.py`.
    2.  Run `python png_renamer.py`.
    3.  The renamed images will appear in a `renamed` folder.

### 3. PNG Resizer

* **Purpose:** Resizes all PNGs to a specific height while keeping their width proportional.
* **Usage:**
    1.  Set `ABSOLUTE_PATH` and `TARGET_HEIGHT` in `png_resizer.py`.
    2.  Run `python png_resizer.py`.
    3.  Check the `resized` folder for your new images.

---

## ⚙️ Requirements

All scripts use Python 3. Only the resizer and trimmer need **Pillow**, renamer uses standard library only.

Install dependencies for trimmer/resizer.


Notes
Original images are never overwritten — everything gets a cozy new home in trimmed, renamed, or resized.

Works only with PNGs

This toolbox is rough, dont look too closely.

License (?)
Feel free to use, modify, or use it in your own messy projects. Just don’t blame me if your folder or file system ends up looking like a scrapbox.