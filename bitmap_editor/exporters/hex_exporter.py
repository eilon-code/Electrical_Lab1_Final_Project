from pathlib import Path
from generators.color_mapper import array_to_rgb444


def export_hex(project, variant, path, background=(0, 0, 0)):
    """One 12-bit RGB444 word (3 hex digits) per pixel, row-major, composite of visible layers."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    words = array_to_rgb444(project.composite(variant, background))
    with path.open("w", encoding="ascii", newline="\n") as f:
        for value in words.flatten():
            f.write(f"{int(value):03X}\n")
    return path
