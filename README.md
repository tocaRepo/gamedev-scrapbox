# GameDev Scrapbox

A collection of small Python tools for batch-processing PNG images and tilemaps during game development. Includes a tkinter GUI launcher (`gui.py`) that wraps all tools with a dark-themed UI and parameter forms.

## Setup

```bash
pip install Pillow
```

Python 3 is required. Pillow is the only external dependency.

## Usage

**GUI mode** (recommended):

```bash
python gui.py
```

**CLI mode** (each tool can be imported and called directly):

```python
from pngs.png_trimmer.main import trim_png_folder
trim_png_folder("path/to/images")
```

All tools are non-destructive: originals are never modified. Output goes into dedicated subfolders.

## Tools

### PNG Renamer
Renames all PNGs in a folder sequentially (`prefix_1.png`, `prefix_2.png`, ...). Files are sorted alphabetically before numbering.

**Params:** folder path, file prefix

### PNG Resizer
Resizes all PNGs to a target height while preserving aspect ratio.

**Params:** folder path, target height (px)

### Perfect PNG Resizer
Resizes all PNGs to an exact width and height (ignores aspect ratio). Useful for forcing uniform sprite dimensions.

**Params:** folder path, target width (px), target height (px)

### PNG Trimmer
Crops fully transparent edges from all PNGs using alpha bounding box detection.

**Params:** folder path

### White Background Removal
Removes white/near-white backgrounds using a two-pass flood-fill algorithm: first pass at high threshold removes edge-connected white pixels, second pass at lower threshold smooths anti-aliased edges. Interior white regions are preserved.

**Params:** folder path, white threshold (0-255), edge smoothing threshold (0-255)

### PNG Extraction
Extracts individual objects from a single PNG (e.g. a spritesheet with white background). Uses BFS flood-fill from edges to detect background, connected-component analysis to find objects, and per-object edge cleanup. Output files are sorted top-to-bottom, left-to-right.

**Params:** image file, background tolerance (0-255), minimum object area (px), padding (px), edge cleanup tolerance (0-255)

### App Icon Resizer
Generates 13 standard mobile icon sizes (36-192px) from the first PNG in a folder. Covers both iOS and Android conventions.

**Params:** folder path

### PNG Tileset Creator
Combines uniformly-sized PNG tiles into a single tileset spritesheet. Tiles are arranged in a grid with configurable padding.

**Params:** folder path, tiles per row (auto if not specified), padding between tiles (px)

## Project Structure

```
pngs/
  png_renamer/           # Sequential batch renaming
  png_resizer/           # Aspect-ratio resize + app icon generation
  png_trimmer/           # Transparent edge cropping
  png_extraction/        # Object extraction from single images
  perfect_png_resizer/   # Exact width+height resize
  white_background_removal/  # Flood-fill background removal

tilemaps/
  png_tileset_creator/   # Tile folder → tileset spritesheet

gui.py                   # Tkinter GUI launcher
tools_config.json        # Tool definitions (name, params, file paths)
```

## Notes

- All tools write output to subfolders, never to the source directory.
- The GUI reads tool definitions from `tools_config.json` and loads scripts dynamically at runtime.
- Tools can be used standalone without the GUI by importing their functions directly.

## Disclaimer

This software is provided as-is. Use it at your own risk. The author is not responsible for any damage, data loss, or other issues that may result from using these tools. Always back up your files before running batch operations.
