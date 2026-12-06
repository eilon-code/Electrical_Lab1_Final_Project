from pathlib import Path
from generators.color_mapper import array_to_rgb444


def export_mif(project, variant, path, background=(0, 0, 0)):
    """Intel/Quartus MIF with RGB444 words (composite of visible layers)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    words = array_to_rgb444(project.composite(variant, background)).flatten()
    with path.open("w", encoding="ascii", newline="\n") as f:
        f.write(f"WIDTH=12;\nDEPTH={len(words)};\n\n")
        f.write("ADDRESS_RADIX=UNS;\nDATA_RADIX=HEX;\n\nCONTENT BEGIN\n")
        for address, value in enumerate(words):
            f.write(f"    {address} : {int(value):03X};\n")
        f.write("END;\n")
    return path


# ---------------------------------------------------------------------------
# Mask ROM: 1-bit words, one or several drawings back to back.
# ---------------------------------------------------------------------------
def mif_layout(items, pad_pow2=True):
    """Where everything goes. items: [(name, Bitmap)].

    Returns (bases, total, depth, addr_bits, hex_digits); bases[i] is the first
    address of drawing i. Pixel (x, y) of drawing i lives at bases[i] + y*W + x.
    """
    bases, total = [], 0
    for _, bm in items:
        bases.append(total)
        total += bm.width * bm.height
    if total == 0:
        raise ValueError("Nothing to export")
    depth = 1 << (total - 1).bit_length() if pad_pow2 else total
    addr_bits = max(1, (depth - 1).bit_length())
    return bases, total, depth, addr_bits, (addr_bits + 3) // 4


def export_mask_mif(items, path, pad_pow2=True):
    """One boolean ROM (WIDTH=1, HEX addresses, BIN data) holding every drawing in order.

    Every drawing is preceded by '--' comment lines: a title (name, size, base
    address) and the picture itself, one row per line. Then one 'ADDR : bit;'
    line per pixel, row by row, left to right. With pad_pow2 the unused tail
    up to the next power of two is written as one range line, so DEPTH matches
    a ROM of 2**address_bits words.
    """
    bases, total, depth, _bits, digits = mif_layout(items, pad_pow2)
    lines = ["WIDTH=1;", f"DEPTH={depth};", "",
             "ADDRESS_RADIX=HEX;", "DATA_RADIX=BIN;", "", "CONTENT BEGIN"]
    for (name, bm), base in zip(items, bases):
        shown = name.encode("ascii", "replace").decode()
        lines.append(f"-- {shown}  ({bm.width}x{bm.height})  base 0x{base:0{digits}X}")
        lines.extend("--" + row for row in bm.to_rows())
        for y in range(bm.height):
            for x in range(bm.width):
                lines.append(f"{base + y * bm.width + x:0{digits}X} : {int(bm.pixels[y, x])};")
    if depth > total:
        lines.append(f"[{total:0{digits}X}..{depth - 1:0{digits}X}] : 0;")
    lines.append("END;")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    return path
