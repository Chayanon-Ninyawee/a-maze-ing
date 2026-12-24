"""Key and action codes passed to key hooks (same values as GLFW).

Letters and digits use their ASCII code, so ord("A") is the A key.
"""

SPACE = 32
ESCAPE = 256
ENTER = 257
TAB = 258
BACKSPACE = 259
RIGHT = 262
LEFT = 263
DOWN = 264
UP = 265


def letter(char: str) -> int:
    """Return the key code for a letter or digit, e.g. letter("r")."""
    return ord(char.upper())


RELEASE = 0
PRESS = 1
REPEAT = 2

# Modifier bits given to mouse hooks: test them with "&", e.g. mods & SHIFT
SHIFT = 0x0001
CONTROL = 0x0002
ALT = 0x0004
SUPER = 0x0008
CAPS_LOCK = 0x0010
NUM_LOCK = 0x0020
