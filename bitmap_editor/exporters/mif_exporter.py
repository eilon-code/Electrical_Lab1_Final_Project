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
