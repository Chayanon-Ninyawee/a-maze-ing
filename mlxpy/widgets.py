"""Basic UI widgets on top of MlxWindow: text labels and buttons."""

from typing import Any, Callable

from mlxpy.canvas import Canvas
from mlxpy.window import MlxWindow

CHAR_WIDTH = 10
CHAR_HEIGHT = 20


class Label:
    """A line of text whose content and colour can change.

    MLX42 renders text as an image, so changing the text deletes the old
    image and draws a new one. Setting the same text again is a no-op,
    so calling set_text() every frame is cheap.
    """

    def __init__(self, window: MlxWindow, x: int, y: int, text: str = "",
                 color: int = 0xFFFFFFFF) -> None:
        """Create the label and draw its initial text.

        Args:
            window: The window to draw in.
            x: Left edge in window pixels.
            y: Top edge in window pixels.
            text: Initial text, can be empty.
            color: Text colour as 0xRRGGBBAA.
        """
        self.window = window
        self.x = x
        self.y = y
        self.color = color
        self.text = ""
        self._image: Any = None
        self.set_text(text)

    def set_text(self, text: str) -> None:
        """Change the text, only redrawing if it actually changed."""
        if text == self.text:
            return
        self.delete()
        self.text = text
        if text:
            self._image = self.window.put_string(text, self.x, self.y,
                                                 self.color)

    def set_color(self, color: int) -> None:
        """Change the text colour."""
        self.color = color
        if self._image is not None:
            self.window.set_text_color(self._image, color)

    def delete(self) -> None:
        """Remove the text from the window."""
        if self._image is not None:
            self.window.delete_image(self._image)
            self._image = None
        self.text = ""


class Button:
    """A clickable rectangle with a centred label.

    The rectangle is drawn on a Canvas (usually the background) and the
    label is MLX42 text on top of it. All coordinates are window pixels.
    """

    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 on_press: Callable[[], None]) -> None:
        """Set up the button. Call show() to draw its label.

        Args:
            x: Left edge in window pixels.
            y: Top edge in window pixels.
            width: Width in pixels.
            height: Height in pixels.
            text: Label text.
            on_press: Callback run when the button is clicked.
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.on_press = on_press
        self.label: Label | None = None

    def contains(self, x: int, y: int) -> bool:
        """Return True if the point (x, y) is on the button."""
        return (self.x <= x < self.x + self.width
                and self.y <= y < self.y + self.height)

    def show(self, window: MlxWindow, color: int = 0xFFFFFFFF) -> None:
        """Draw the label centred on the button."""
        text_x = self.x + (self.width - len(self.text) * CHAR_WIDTH) // 2
        text_y = self.y + (self.height - CHAR_HEIGHT) // 2
        self.label = Label(window, text_x, text_y, self.text, color)

    def draw(self, canvas: Canvas, fill: int, border: int,
             thickness: int = 1) -> None:
        """Draw the button's rectangle and border on a canvas."""
        canvas.rect(self.x, self.y, self.width, self.height, border)
        canvas.rect(self.x + thickness, self.y + thickness,
                    self.width - 2 * thickness, self.height - 2 * thickness,
                    fill)
