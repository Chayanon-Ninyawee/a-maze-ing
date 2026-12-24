"""Load MLX42 with ctypes and declare the C functions mlxpy uses.

Each declaration mirrors a prototype in MLX42/include/MLX42/MLX42.h.
ctypes can't check them, so a wrong signature crashes the program
instead of raising an error. Keep them in sync with the header.
"""

import ctypes
import os
import platform

LIBRARY_ENV = "MLX42_LIB"


class MlxError(Exception):
    """Raised when MLX42 can't be loaded or one of its calls fails."""


class MlxKeyData(ctypes.Structure):
    """Mirror of mlx_key_data_t, the struct MLX42 passes to key hooks."""

    _fields_ = [
        ("key", ctypes.c_int32),
        ("action", ctypes.c_int32),
        ("os_key", ctypes.c_int32),
        ("modifier", ctypes.c_int32),
    ]


class MlxImage(ctypes.Structure):
    """Mirror of mlx_image_t: an image and its RGBA pixel buffer."""

    _fields_ = [
        ("width", ctypes.c_uint32),
        ("height", ctypes.c_uint32),
        ("pixels", ctypes.POINTER(ctypes.c_uint8)),
        ("instances", ctypes.c_void_p),
        ("count", ctypes.c_size_t),
        ("enabled", ctypes.c_bool),
        ("context", ctypes.c_void_p),
    ]


KeyFunc = ctypes.CFUNCTYPE(None, MlxKeyData, ctypes.c_void_p)
VoidFunc = ctypes.CFUNCTYPE(None, ctypes.c_void_p)
# void (*)(mouse_key_t button, action_t action, modifier_key_t mods, void*)
MouseFunc = ctypes.CFUNCTYPE(None, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                             ctypes.c_void_p)
# void (*)(double xpos, double ypos, void*)
CursorFunc = ctypes.CFUNCTYPE(None, ctypes.c_double, ctypes.c_double,
                              ctypes.c_void_p)
# void (*)(double xdelta, double ydelta, void*)
ScrollFunc = ctypes.CFUNCTYPE(None, ctypes.c_double, ctypes.c_double,
                              ctypes.c_void_p)
ImagePointer = ctypes.POINTER(MlxImage)


def default_library_path() -> str:
    """Return the path where libmlx42 is expected.

    MLX42_LIB in the environment takes priority. Otherwise it's
    MLX42/build/ next to this package, where the Makefile builds it.
    """
    from_env = os.environ.get(LIBRARY_ENV)
    if from_env:
        return from_env
    extension = "dylib" if platform.system() == "Darwin" else "so"
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "MLX42", "build", f"libmlx42.{extension}")


def load_library(path: str) -> ctypes.CDLL:
    """Load MLX42 and set the argument and return types of its functions.

    Args:
        path: Path to libmlx42.so (libmlx42.dylib on macOS).

    Raises:
        MlxError: If the library can't be loaded.
    """
    try:
        lib = ctypes.CDLL(path)
    except OSError as error:
        raise MlxError(f"can't load MLX42 ({error}). Build it as a shared "
                       f"library, or set {LIBRARY_ENV} to its path")
    lib.mlx_init.argtypes = [ctypes.c_int32, ctypes.c_int32,
                             ctypes.c_char_p, ctypes.c_bool]
    lib.mlx_init.restype = ctypes.c_void_p
    lib.mlx_strerror.argtypes = [ctypes.c_int]
    lib.mlx_strerror.restype = ctypes.c_char_p
    lib.mlx_get_errno.argtypes = []
    lib.mlx_get_errno.restype = ctypes.c_int
    lib.mlx_new_image.argtypes = [ctypes.c_void_p, ctypes.c_uint32,
                                  ctypes.c_uint32]
    lib.mlx_new_image.restype = ImagePointer
    lib.mlx_image_to_window.argtypes = [ctypes.c_void_p, ImagePointer,
                                        ctypes.c_int32, ctypes.c_int32]
    lib.mlx_image_to_window.restype = ctypes.c_int32
    lib.mlx_put_string.argtypes = [ctypes.c_void_p, ctypes.c_char_p,
                                   ctypes.c_int32, ctypes.c_int32]
    lib.mlx_put_string.restype = ImagePointer
    lib.mlx_delete_image.argtypes = [ctypes.c_void_p, ImagePointer]
    lib.mlx_delete_image.restype = None
    lib.mlx_set_window_title.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.mlx_set_window_title.restype = None
    lib.mlx_key_hook.argtypes = [ctypes.c_void_p, KeyFunc, ctypes.c_void_p]
    lib.mlx_key_hook.restype = None
    lib.mlx_loop_hook.argtypes = [ctypes.c_void_p, VoidFunc,
                                  ctypes.c_void_p]
    lib.mlx_loop_hook.restype = ctypes.c_bool
    lib.mlx_mouse_hook.argtypes = [ctypes.c_void_p, MouseFunc,
                                   ctypes.c_void_p]
    lib.mlx_mouse_hook.restype = None
    lib.mlx_cursor_hook.argtypes = [ctypes.c_void_p, CursorFunc,
                                    ctypes.c_void_p]
    lib.mlx_cursor_hook.restype = None
    lib.mlx_scroll_hook.argtypes = [ctypes.c_void_p, ScrollFunc,
                                    ctypes.c_void_p]
    lib.mlx_scroll_hook.restype = None
    lib.mlx_get_mouse_pos.argtypes = [ctypes.c_void_p,
                                      ctypes.POINTER(ctypes.c_int32),
                                      ctypes.POINTER(ctypes.c_int32)]
    lib.mlx_get_mouse_pos.restype = None
    lib.mlx_is_mouse_down.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.mlx_is_mouse_down.restype = ctypes.c_bool
    lib.mlx_is_key_down.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.mlx_is_key_down.restype = ctypes.c_bool
    lib.mlx_set_cursor_mode.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.mlx_set_cursor_mode.restype = None
    for name in ("mlx_loop", "mlx_close_window", "mlx_terminate"):
        getattr(lib, name).argtypes = [ctypes.c_void_p]
        getattr(lib, name).restype = None
    return lib
