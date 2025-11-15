from PIL import Image
import sys
import os

# Game Boy palette (lightest - darkest)
# You may adjust these to match your art if needed.
GB_RENDER_COLORS = [
    (224, 248, 208),  # Index 0 White
    (136, 192, 112),  # Index 1 Light gray
    (52, 104, 86),    # Index 2 Dark gray
    (8, 24, 32),      # Index 3 Black
]

# Grayscale brightness anchors used for quantization (0-255 scale).
# These are what we compare each input pixel against to decide which GB palette index it maps to.
GB_PALETTE = [255, 192, 96, 0]


def quantize_to_gb_palette(img):
    """Convert image to 4-color grayscale matching Game Boy palette."""
    img = img.convert("L") # grayscale
    pixels = list(img.getdata())
    new_pixels = []

    for p in pixels:
        diffs = [abs(p - pal) for pal in GB_PALETTE]
        new_pixels.append(diffs.index(min(diffs)))

    out = Image.new("P", img.size)
    out.putdata(new_pixels)
    return out


def tile_to_2bpp(tile):
    """Convert an 8x8 tile into Game Boy 2bpp ended bytes."""
    pixels = list(tile.getdata())
    data = bytearray()

    for y in range(8):
        row = pixels[y*8:(y+1)*8]
        lo = 0
        hi = 0

        for color in row:
            lo <<= 1
            hi <<= 1

            lo |= (color & 1)
            hi |= ((color >> 1) & 1)

        data.append(hi)
        data.append(lo)

    return data


def render_preview(img):
    """Render a full Game Boy style preview image using actual DMG palette."""
    w, h = img.size
    preview = Image.new("RGB", (w, h))

    pixels = list(img.getdata())
    rgb_pixels = [GB_RENDER_COLORS[p] for p in pixels]
    preview.putdata(rgb_pixels)
    return preview


def convert_image(path, out_bin_path, out_preview_path):
    img = Image.open(path)

    # Convert to 4-color paletted image (indices 0..3).
    img = quantize_to_gb_palette(img)

    w, h = img.size
    if w % 8 != 0 or h % 8 != 0:
        raise ValueError("Image must be a multiple of 8 pixels in both dimensions.")

    output = bytearray()

    # Loop tiles top to bottom, left to right (row-major tiles).
    for ty in range(h // 8):
        for tx in range(w // 8):
            tile = img.crop((tx*8, ty*8, (tx+1)*8, (ty+1)*8))
            output += tile_to_2bpp(tile)

    # Write the binary tile data to out_bin_path (ROM-ready 2bpp).
    with open(out_bin_path, "wb") as f:
        f.write(output)

    # Create and save visual preview using the DMG colors.
    preview = render_preview(img)
    preview.save(out_preview_path)

    # Print a short summary to the console for user feedback.
    print(f"Converted {path} -> {out_bin_path}")
    print(f"Tiles: {len(output)//16}, bytes: {len(output)}")
    print(f"Preview saved as {out_preview_path}")



if __name__ == "__main__":
    # Require three command-line args: input file, output binary file, preview PNG file.
    if len(sys.argv) < 4:
        print("Usage: python image_to_gb_tiles.py input.png output.bin preview.png")
        sys.exit(1)

    # Call the converter using the three provided CLI arguments.s
    convert_image(sys.argv[1], sys.argv[2], sys.argv[3])


