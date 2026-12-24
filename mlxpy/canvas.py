"""An RGBA pixel buffer you can draw on without any graphics library."""


class Canvas:
    """An image held in memory as RGBA bytes, row by row.

    Colours are ints in 0xRRGGBBAA form, e.g. 0xFF0000FF is opaque red.
    """

    def __init__(self, width: int, height: int,
                 background: int = 0x000000FF) -> None:
        """Create a canvas filled with the background colour."""
        self.width = width
        self.height = height
        self.pixels = bytearray(background.to_bytes(4, "big")
                                * (width * height))

    def fill(self, color: int) -> None:
        """Fill the whole canvas with one colour."""
        size = self.width * self.height
        self.pixels[:] = color.to_bytes(4, "big") * size

    def rect(self, x: int, y: int, width: int, height: int,
             color: int) -> None:
        """Fill a rectangle. Anything outside the canvas is clipped.

        Args:
            x: Left edge in pixels.
            y: Top edge in pixels.
            width: Width in pixels.
            height: Height in pixels.
            color: Colour as 0xRRGGBBAA.
        """
        left, right = max(x, 0), min(x + width, self.width)
        top, bottom = max(y, 0), min(y + height, self.height)
        if left >= right or top >= bottom:
            return
        line = color.to_bytes(4, "big") * (right - left)
        for row in range(top, bottom):
            start = (row * self.width + left) * 4
            self.pixels[start:start + len(line)] = line

    def pixel(self, x: int, y: int, color: int) -> None:
        """Set a single pixel. Coordinates outside the canvas are ignored."""
        if 0 <= x < self.width and 0 <= y < self.height:
            start = (y * self.width + x) * 4
            self.pixels[start:start + 4] = color.to_bytes(4, "big")
