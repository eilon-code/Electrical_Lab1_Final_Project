from dataclasses import dataclass, replace


def color_to_hex(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def hex_to_color(text: str):
    text = text.lstrip("#")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))


@dataclass
class Layer:
    """A reference to a gallery drawing, placed on the composition canvas.

    The pixels live in the gallery (edit the drawing there and every
    composition using it updates). The layer only adds placement + colour.
    """
    asset: str                      # gallery drawing name
    name: str = ""                  # label in the layer list (defaults to asset)
    x: int = 0
    y: int = 0
    color: tuple = (231, 76, 60)
    visible: bool = True
    locked: bool = False

    def __post_init__(self):
        if not self.name:
            self.name = self.asset
        self.color = tuple(self.color)

    def copy(self):
        return replace(self)

    def to_dict(self):
        return {
            "name": self.name, "asset": self.asset, "x": self.x, "y": self.y,
            "color": color_to_hex(self.color),
            "visible": self.visible, "locked": self.locked,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(asset=d["asset"], name=d.get("name", ""), x=int(d.get("x", 0)),
                   y=int(d.get("y", 0)), color=hex_to_color(d.get("color", "#e74c3c")),
                   visible=d.get("visible", True), locked=d.get("locked", False))
