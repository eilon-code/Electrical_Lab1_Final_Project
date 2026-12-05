PENCIL = "Pencil"
ERASER = "Eraser"
FILL = "Fill"
LINE = "Line"
RECT = "Rectangle"
RECT_FILLED = "Filled rect"

TOOLS = (PENCIL, ERASER, FILL, LINE, RECT, RECT_FILLED)


def line_points(x0, y0, x1, y1):
    """Bresenham line, inclusive of both end points."""
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def rect_points(x0, y0, x1, y1, filled):
    xa, xb = sorted((x0, x1))
    ya, yb = sorted((y0, y1))
    pts = []
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if filled or x in (xa, xb) or y in (ya, yb):
                pts.append((x, y))
    return pts


def flood_fill(pixels, x, y, value):
    """4-connected fill on a 2-D array, in place. Returns True if changed."""
    h, w = pixels.shape
    if not (0 <= x < w and 0 <= y < h):
        return False
    target = pixels[y, x]
    if target == value:
        return False
    stack = [(x, y)]
    while stack:
        cx, cy = stack.pop()
        if 0 <= cx < w and 0 <= cy < h and pixels[cy, cx] == target:
            pixels[cy, cx] = value
            stack.extend(((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)))
    return True
