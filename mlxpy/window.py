"""MLX42 window wrapper: images, text, keyboard, mouse and main loop."""

import ctypes
import signal
import sys
from types import FrameType, TracebackType
from typing import Any, Callable

from mlxpy.binding import (CursorFunc, KeyFunc, MlxError, MlxKeyData,
                           MouseFunc, ScrollFunc, VoidFunc,
                           default_library_path, load_library)


class MlxWindow:
    """A window opened with MLX42.

    Use it as a context manager so the window is always freed, even if
    an exception is raised:

        with MlxWindow(800, 600, "Title") as window:
            ...
            window.run()
    """

    def __init__(self, width: int, height: int, title: str,
                 library_path: str | None = None) -> None:
        """Load MLX42 and open the window.

        Args:
            width: Window width in pixels.
            height: Window height in pixels.
            title: Title bar text.
            library_path: Path to libmlx42. If None, uses
                default_library_path().

        Raises:
            MlxError: If the library can't be loaded or the window can't
                be created.
        """
        self._lib = load_library(library_path or default_library_path())
        self._mlx: int | None = self._lib.mlx_init(
            width, height, title.encode(), False)
        if not self._mlx:
            raise MlxError(f"can't open the window: {self._last_error()}")
        self.width = width
        self.height = height
        self._callbacks: list[Any] = []
        self._frame_callbacks: list[Callable[[], None]] = []
        self._interrupted = False

    def __enter__(self) -> "MlxWindow":
        """Return the window for the with block."""
        return self

    def __exit__(self, exc_type: type[BaseException] | None,
                 exc: BaseException | None,
                 traceback: TracebackType | None) -> None:
        """Free the window when the with block exits, even on an exception."""
        self.terminate()

    def _last_error(self) -> str:
        """Return MLX42's message for the last error."""
        message: bytes = self._lib.mlx_strerror(self._lib.mlx_get_errno())
        return message.decode()

    def new_image(self, width: int, height: int, x: int, y: int) -> Any:
        """Create an image and display it at (x, y).

        Returns:
            The image, for set_pixels() or delete_image().

        Raises:
            MlxError: If MLX42 fails.
        """
        image = self._lib.mlx_new_image(self._mlx, width, height)
        if not image:
            raise MlxError(f"can't create an image: {self._last_error()}")
        if self._lib.mlx_image_to_window(self._mlx, image, x, y) < 0:
            self._lib.mlx_delete_image(self._mlx, image)
            raise MlxError(f"can't show an image: {self._last_error()}")
        return image

    def put_string(self, text: str, x: int, y: int,
                   color: int = 0xFFFFFFFF) -> Any:
        """Draw text at (x, y) and return its image, or None on failure.

        The font is 10x20 pixels per character. Since the text is an
        image, you can recolour it with set_text_color(), or delete it
        with delete_image() and draw it again to change the text.

        Args:
            text: Text to draw, up to 512 characters.
            x: Left edge in pixels.
            y: Top edge in pixels.
            color: Colour as 0xRRGGBBAA. Defaults to white.
        """
        image = self._lib.mlx_put_string(self._mlx, text.encode(), x, y)
        if not image:
            return None
        if color != 0xFFFFFFFF:
            self.set_text_color(image, color)
        return image

    def set_text_color(self, image: Any, color: int) -> None:
        """Recolour a text image created by put_string().

        Every non-transparent pixel (the letters) gets the new colour and
        the transparent background stays transparent. Use a colour with
        non-zero alpha, otherwise the letters can't be found next time.

        Args:
            image: An image returned by put_string().
            color: Colour as 0xRRGGBBAA.
        """
        pixels = self.get_pixels(image)
        rgba = color.to_bytes(4, "big")
        for start in range(0, len(pixels), 4):
            if pixels[start + 3]:
                pixels[start:start + 4] = rgba
        self.set_pixels(image, pixels)

    def delete_image(self, image: Any) -> None:
        """Delete an image created by this window."""
        self._lib.mlx_delete_image(self._mlx, image)

    def set_title(self, title: str) -> None:
        """Change the title bar text."""
        self._lib.mlx_set_window_title(self._mlx, title.encode())

    @staticmethod
    def get_pixels(image: Any) -> bytearray:
        """Return a copy of an image's RGBA bytes."""
        size = image.contents.width * image.contents.height * 4
        return bytearray(ctypes.string_at(image.contents.pixels, size))

    @staticmethod
    def set_pixels(image: Any, pixels: bytearray) -> None:
        """Copy RGBA bytes (e.g. Canvas.pixels) into an image.

        Raises:
            MlxError: If the buffer size doesn't match the image.
        """
        size = image.contents.width * image.contents.height * 4
        if len(pixels) != size:
            raise MlxError("pixel buffer and image sizes differ")
        source = (ctypes.c_char * size).from_buffer(pixels)
        ctypes.memmove(image.contents.pixels, source, size)

    def on_key(self, callback: Callable[[int, int], None]) -> None:
        """Call callback(key, action) on every key press, repeat or release.

        Key codes are in mlxpy.keys. If the callback raises, the error is
        printed and the window keeps running.
        """
        def hook(data: MlxKeyData, param: int | None) -> None:
            """Unpack the C key event and pass key and action on."""
            self._safe_call(callback, data.key, data.action)
        function = KeyFunc(hook)
        self._callbacks.append(function)
        self._lib.mlx_key_hook(self._mlx, function, None)

    def on_click(self, callback: Callable[[int, int, int, int, int],
                                          None]) -> None:
        """Call callback(button, action, mods, x, y) on every mouse click.

        button is mouse.LEFT, RIGHT or MIDDLE, action is keys.PRESS or
        keys.RELEASE, and mods is a bitmask of keys.SHIFT, CONTROL, etc.
        (x, y) is the cursor position in window pixels.
        """
        def hook(button: int, action: int, mods: int,
                 param: int | None) -> None:
            """Pass the click on, adding the current cursor position."""
            x, y = self.mouse_pos()
            self._safe_call(callback, button, action, mods, x, y)
        self._register(MouseFunc(hook), self._lib.mlx_mouse_hook)

    def on_mouse_move(self, callback: Callable[[int, int], None]) -> None:
        """Call callback(x, y) whenever the cursor moves in the window."""
        def hook(x: float, y: float, param: int | None) -> None:
            """Pass the cursor position on, rounded to int pixels."""
            self._safe_call(callback, int(x), int(y))
        self._register(CursorFunc(hook), self._lib.mlx_cursor_hook)

    def on_scroll(self, callback: Callable[[float, float], None]) -> None:
        """Call callback(dx, dy) on mouse wheel or touchpad scroll.

        dy is positive when scrolling up, negative when scrolling down.
        """
        def hook(dx: float, dy: float, param: int | None) -> None:
            """Pass the scroll deltas on."""
            self._safe_call(callback, dx, dy)
        self._register(ScrollFunc(hook), self._lib.mlx_scroll_hook)

    def _register(self, function: Any, install: Any) -> None:
        """Register a C callback with MLX42 and keep a reference to it.

        Without the reference, Python could garbage-collect the callback
        while C still calls it.
        """
        self._callbacks.append(function)
        install(self._mlx, function, None)

    def mouse_pos(self) -> tuple[int, int]:
        """Return the cursor position (x, y) in window pixels."""
        x = ctypes.c_int32()
        y = ctypes.c_int32()
        self._lib.mlx_get_mouse_pos(self._mlx, ctypes.byref(x),
                                    ctypes.byref(y))
        return (x.value, y.value)

    def is_mouse_down(self, button: int) -> bool:
        """Return True while a mouse button (mouse.LEFT, ...) is held."""
        return bool(self._lib.mlx_is_mouse_down(self._mlx, button))

    def is_key_down(self, key: int) -> bool:
        """Return True while a key (e.g. keys.UP) is held down."""
        return bool(self._lib.mlx_is_key_down(self._mlx, key))

    def set_cursor_mode(self, mode: int) -> None:
        """Show, hide or lock the cursor (mouse.CURSOR_NORMAL, ...)."""
        self._lib.mlx_set_cursor_mode(self._mlx, mode)

    def on_frame(self, callback: Callable[[], None]) -> None:
        """Call callback() once per frame while run() is running."""
        self._frame_callbacks.append(callback)

    def _on_frame(self, param: int | None) -> None:
        """Run the frame callbacks, and close the window after Ctrl-C."""
        if self._interrupted:
            self.close()
            return
        for callback in self._frame_callbacks:
            self._safe_call(callback)

    @staticmethod
    def _safe_call(callback: Callable[..., None],
                   *args: object) -> None:
        """Call a callback and print any exception it raises.

        Exceptions can't propagate back through C, so they stop here.
        """
        try:
            callback(*args)
        except Exception as error:
            print(f"Error: {error}", file=sys.stderr)

    def _on_interrupt(self, signum: int, frame: FrameType | None) -> None:
        """SIGINT handler: flag Ctrl-C so the next frame closes the window."""
        self._interrupted = True

    def run(self) -> None:
        """Show the window until it's closed.

        It closes through its close button, Ctrl-C, or close() (for
        example from a key callback).

        Raises:
            MlxError: If the frame hook can't be installed.
        """
        function = VoidFunc(self._on_frame)
        self._callbacks.append(function)
        if not self._lib.mlx_loop_hook(self._mlx, function, None):
            raise MlxError(f"can't add a loop hook: {self._last_error()}")
        previous = signal.signal(signal.SIGINT, self._on_interrupt)
        try:
            self._lib.mlx_loop(self._mlx)
        finally:
            signal.signal(signal.SIGINT, previous)

    def close(self) -> None:
        """Ask the window to close. run() returns on the next frame."""
        if self._mlx:
            self._lib.mlx_close_window(self._mlx)

    def terminate(self) -> None:
        """Destroy the window and free everything MLX42 allocated."""
        if self._mlx:
            self._lib.mlx_terminate(self._mlx)
            self._mlx = None
