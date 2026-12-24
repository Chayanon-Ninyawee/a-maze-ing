"""Parse the config file and validate every setting."""

from dataclasses import dataclass

MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE",
                  "PERFECT")
OPTIONAL_KEYS = ("SEED", "ALGORITHM")
ALGORITHMS = ("dfs", "aldous-broder")
MAX_SIZE = 500


class ConfigError(Exception):
    """Raised when the config file can't be read or contains an error."""


@dataclass(frozen=True)
class Config:
    """Validated settings from the config file.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        output_file: Path the maze is written to.
        perfect: True for a perfect maze (exactly one path between any
            two cells), False to allow loops.
        seed: Random seed, so the same config gives the same maze. None
            means a new random seed on each run.
        algorithm: Name of the carving algorithm, one of ALGORITHMS.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "dfs"


def load_config(file_name: str) -> Config:
    """Read a config file and return the validated settings.

    Args:
        file_name: Path of the config file.

    Returns:
        A Config with every value checked.

    Raises:
        ConfigError: If the file can't be read or has an invalid line or
            value. The message explains what's wrong.
    """
    try:
        with open(file_name, encoding="utf-8") as file:
            text = file.read()
    except OSError as error:
        raise ConfigError(f"can't read '{file_name}': {error.strerror}")
    except UnicodeDecodeError:
        raise ConfigError(f"'{file_name}' is not a text file")
    return parse_config(text)


def read_pairs(text: str) -> dict[str, tuple[int, str]]:
    """Collect the KEY=VALUE pairs from the file's text.

    Empty lines and lines starting with # are skipped, and whitespace
    around keys and values is stripped.

    Args:
        text: Content of the config file.

    Returns:
        A dict mapping each key to (line number, value). The line number
        is kept so later errors can point at the right line.

    Raises:
        ConfigError: On a line without '=', or an unknown, duplicated,
            empty or missing key.
    """
    pairs: dict[str, tuple[int, str]] = {}
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if line == "" or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(f"line {number}: expected KEY=VALUE, "
                              f"got '{line}'")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key not in MANDATORY_KEYS and key not in OPTIONAL_KEYS:
            raise ConfigError(f"line {number}: unknown key '{key}'")
        if key in pairs:
            raise ConfigError(f"line {number}: '{key}' is already set "
                              f"on line {pairs[key][0]}")
        if value == "":
            raise ConfigError(f"line {number}: '{key}' has no value")
        pairs[key] = (number, value)
    missing = [key for key in MANDATORY_KEYS if key not in pairs]
    if missing:
        raise ConfigError(f"missing key(s): {', '.join(missing)}")
    return pairs


def to_int(pairs: dict[str, tuple[int, str]], key: str) -> int:
    """Parse the value of a key as an int.

    Raises:
        ConfigError: If the value isn't a valid int.
    """
    number, value = pairs[key]
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"line {number}: {key} must be an integer, "
                          f"got '{value}'")


def to_cell(pairs: dict[str, tuple[int, str]], key: str, width: int,
            height: int) -> tuple[int, int]:
    """Parse the value of a key as an 'x,y' cell inside the maze.

    Raises:
        ConfigError: If the value isn't 'x,y' or the cell is outside the
            maze.
    """
    number, value = pairs[key]
    parts = value.split(",")
    try:
        if len(parts) != 2:
            raise ValueError
        x, y = int(parts[0]), int(parts[1])
    except ValueError:
        raise ConfigError(f"line {number}: {key} must be 'x,y', "
                          f"got '{value}'")
    if not (0 <= x < width and 0 <= y < height):
        raise ConfigError(f"line {number}: {key} ({x},{y}) is outside "
                          f"the {width}x{height} maze")
    return (x, y)


def parse_config(text: str) -> Config:
    """Parse the text of a config file and validate it.

    Args:
        text: Content of the config file.

    Returns:
        A Config with every value checked.

    Raises:
        ConfigError: If a line or a value is invalid.
    """
    pairs = read_pairs(text)
    width = to_int(pairs, "WIDTH")
    height = to_int(pairs, "HEIGHT")
    for key, size in (("WIDTH", width), ("HEIGHT", height)):
        if not 1 <= size <= MAX_SIZE:
            raise ConfigError(f"line {pairs[key][0]}: {key} must be "
                              f"between 1 and {MAX_SIZE}, got {size}")
    entry = to_cell(pairs, "ENTRY", width, height)
    exit = to_cell(pairs, "EXIT", width, height)
    if entry == exit:
        raise ConfigError("ENTRY and EXIT must be different cells")
    number, perfect_text = pairs["PERFECT"]
    if perfect_text.lower() not in ("true", "false"):
        raise ConfigError(f"line {number}: PERFECT must be True or False, "
                          f"got '{perfect_text}'")
    seed = to_int(pairs, "SEED") if "SEED" in pairs else None
    algorithm = "dfs"
    if "ALGORITHM" in pairs:
        number, algorithm_text = pairs["ALGORITHM"]
        algorithm = algorithm_text.lower()
        if algorithm not in ALGORITHMS:
            raise ConfigError(f"line {number}: ALGORITHM must be one of "
                              f"{', '.join(ALGORITHMS)}, "
                              f"got '{algorithm_text}'")
    return Config(width, height, entry, exit, pairs["OUTPUT_FILE"][1],
                  perfect_text.lower() == "true", seed, algorithm)
