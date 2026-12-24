"""The Maze grid, its Wall bits and the "42" pattern."""

from enum import IntFlag
import random

PATTERN_42: list[str] = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
]


class Wall(IntFlag):
    """Cardinal wall bitmasks for each maze cell.

    Each direction occupies a distinct bit so walls can be combined and
    tested with bitwise operators:
        - NORTH (1 / 0b0001): Top wall
        - EAST  (2 / 0b0010): Right wall
        - SOUTH (4 / 0b0100): Bottom wall
        - WEST  (8 / 0b1000): Left wall
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def step(self) -> tuple[int, int]:
        """Return the (step_x, step_y) offset to move one cell this way.

        Add (step_x, step_y) to a cell's (x, y) coordinates to reach the
        neighboring cell in this direction (y increases downward).

        Returns:
            A (step_x, step_y) tuple representing one step:
                - NORTH: (0, -1)
                - EAST:  (1, 0)
                - SOUTH: (0, 1)
                - WEST:  (-1, 0)

        Raises:
            ValueError: If called on a combined or empty Wall flag.

        Example:
            >>> step_x, step_y = Wall.EAST.step
            >>> (2 + step_x, 3 + step_y)
            (3, 3)
        """
        if self == Wall.NORTH:
            return (0, -1)
        if self == Wall.EAST:
            return (1, 0)
        if self == Wall.SOUTH:
            return (0, 1)
        if self == Wall.WEST:
            return (-1, 0)
        raise ValueError(f"Expected a single Wall direction, got {self}")

    @property
    def opposite(self) -> "Wall":
        """Return the facing wall on the neighboring cell.

        Use this when opening or closing a shared wall so both cells stay
        consistent with each other.

        Returns:
            The opposite single Wall direction:
                - NORTH -> SOUTH
                - EAST  -> WEST
                - SOUTH -> NORTH
                - WEST  -> EAST

        Raises:
            ValueError: If called on a combined or empty Wall flag.

        Example:
            >>> Wall.EAST.opposite
            <Wall.WEST: 8>
        """
        if self == Wall.NORTH:
            return Wall.SOUTH
        if self == Wall.EAST:
            return Wall.WEST
        if self == Wall.SOUTH:
            return Wall.NORTH
        if self == Wall.WEST:
            return Wall.EAST
        raise ValueError(f"Expected a single Wall direction, got {self}")


ALL_WALLS = Wall.NORTH | Wall.EAST | Wall.SOUTH | Wall.WEST


class Maze:
    """Represent a 2D maze grid with validated configuration and walls.

    Each cell in the internal grid stores a 4-bit integer bitmask where a
    set bit (1) indicates a closed wall and a cleared bit (0) indicates an
    open passage.
    """

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None,
    ) -> None:
        """Initialize the maze with dimensions, endpoints, mode, and seed.

        All cells start fully closed (ALL_WALLS).

        Args:
            width: Number of columns in the maze.
            height: Number of rows in the maze.
            entry: Starting cell coordinates as (x, y).
            exit: Goal cell coordinates as (x, y); must differ from entry.
            perfect: If True, generate a perfect maze (single path, no loops).
                Defaults to False.
            seed: Optional integer seed for reproducible generation. If None,
                a random 32-bit integer seed is generated automatically.

        Raises:
            TypeError: If any argument has an invalid type.
            ValueError: If dimensions are less than 1, the grid has fewer
                than 2 cells, endpoints are out of bounds, or exit equals
                entry.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self._grid: list[list[int]] = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]

    @property
    def width(self) -> int:
        """int: Number of columns in the maze."""
        return self._width

    @width.setter
    def width(self, width: int) -> None:
        """Set the width, rejecting non-ints, values < 1 or a 1-cell grid."""
        if isinstance(width, bool) or not isinstance(width, int):
            raise TypeError("width must be an int")
        if width < 1:
            raise ValueError("width must be at least 1")
        if hasattr(self, "_height") and width * self._height < 2:
            raise ValueError("Maze must have at least 2 cells")
        self._width: int = width

    @property
    def height(self) -> int:
        """int: Number of rows in the maze."""
        return self._height

    @height.setter
    def height(self, height: int) -> None:
        """Set the height, rejecting non-ints, values < 1 or a 1-cell grid."""
        if isinstance(height, bool) or not isinstance(height, int):
            raise TypeError("height must be an int")
        if height < 1:
            raise ValueError("height must be at least 1")
        if hasattr(self, "_width") and self._width * height < 2:
            raise ValueError("Maze must have at least 2 cells")
        self._height: int = height

    @property
    def entry(self) -> tuple[int, int]:
        """tuple[int, int]: Entry cell coordinates as (x, y)."""
        return self._entry

    @entry.setter
    def entry(self, entry: tuple[int, int]) -> None:
        """Set the entry, which must be an (x, y) int tuple in bounds."""
        if not isinstance(entry, tuple) or len(entry) != 2:
            raise TypeError("entry must be a tuple of (x, y)")
        x, y = entry
        if (
            isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, int)
            or not isinstance(y, int)
        ):
            raise TypeError("entry coordinates must be ints")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("entry must be inside maze bounds")
        self._entry: tuple[int, int] = entry

    @property
    def exit(self) -> tuple[int, int]:
        """tuple[int, int]: Exit cell coordinates as (x, y)."""
        return self._exit

    @exit.setter
    def exit(self, exit: tuple[int, int]) -> None:
        """Set the exit: an (x, y) int tuple in bounds, not the entry."""
        if not isinstance(exit, tuple) or len(exit) != 2:
            raise TypeError("exit must be a tuple of (x, y)")
        x, y = exit
        if (
            isinstance(x, bool)
            or isinstance(y, bool)
            or not isinstance(x, int)
            or not isinstance(y, int)
        ):
            raise TypeError("exit coordinates must be ints")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError("exit must be inside maze bounds")
        if exit == self.entry:
            raise ValueError("exit must be different from entry")
        self._exit: tuple[int, int] = exit

    @property
    def perfect(self) -> bool:
        """bool: True if the maze uses perfect mode (no loops)."""
        return self._perfect

    @perfect.setter
    def perfect(self, perfect: bool) -> None:
        """Set perfect mode, which must be a bool."""
        if not isinstance(perfect, bool):
            raise TypeError("perfect must be a bool")
        self._perfect: bool = perfect

    @property
    def seed(self) -> int:
        """int: Integer seed used for reproducible maze generation."""
        return self._seed

    @seed.setter
    def seed(self, seed: int | None) -> None:
        """Set the seed, or pick a random 32-bit one if it's None."""
        if seed is None:
            seed = random.randint(0, 2**32 - 1)
        elif isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed must be an int or None")
        self._seed: int = seed

    @property
    def grid(self) -> list[list[int]]:
        """list[list[int]]: Read-only 2D grid of wall bitmasks (grid[y][x])."""
        return self._grid

    def in_bounds(self, x: int, y: int) -> bool:
        """Check whether a coordinate pair lies inside the maze grid.

        Args:
            x: Column index to test.
            y: Row index to test.

        Returns:
            True if 0 <= x < width and 0 <= y < height, False otherwise.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def get_cell(self, x: int, y: int) -> int:
        """Return the 4-bit wall bitmask for the cell at (x, y).

        Args:
            x: Column index of the cell (0 to width - 1).
            y: Row index of the cell (0 to height - 1).

        Returns:
            Integer bitmask (0 to 15) representing the cell's closed walls.

        Raises:
            ValueError: If (x, y) is outside the maze bounds.
        """
        if not self.in_bounds(x, y):
            raise ValueError(f"Coordinates ({x}, {y}) are out of bounds")
        return self._grid[y][x]

    def has_wall(self, x: int, y: int, wall: Wall) -> bool:
        """Check whether a specific wall of a cell is closed.

        Args:
            x: Column index of the cell (0 to width - 1).
            y: Row index of the cell (0 to height - 1).
            wall: Direction to check (e.g., Wall.NORTH).

        Returns:
            True if the wall is closed (blocked), False if it is open.

        Raises:
            ValueError: If (x, y) is outside the maze bounds.
        """
        return bool(self.get_cell(x, y) & wall)

    def open_wall(self, x: int, y: int, wall: Wall) -> None:
        """Open the shared wall between cell (x, y) and its neighbor.

        Clears the given wall bit on (x, y) and the opposite wall bit on
        the adjacent cell so both cells remain consistent.

        Args:
            x: Column index of the cell (0 to width - 1).
            y: Row index of the cell (0 to height - 1).
            wall: Single direction to open (e.g., Wall.EAST).

        Raises:
            ValueError: If (x, y) is out of bounds, if wall is not a single
                direction, or if opening it would breach the outer border.

        Example:
            >>> maze.open_wall(0, 0, Wall.EAST)
            >>> maze.has_wall(0, 0, Wall.EAST)
            False
            >>> maze.has_wall(1, 0, Wall.WEST)
            False
        """
        if not self.in_bounds(x, y):
            raise ValueError(f"Coordinates ({x}, {y}) are out of bounds")
        step_x, step_y = wall.step
        next_x, next_y = x + step_x, y + step_y
        if not self.in_bounds(next_x, next_y):
            raise ValueError("Cannot open an outer border wall")
        self._grid[y][x] &= ~wall
        self._grid[next_y][next_x] &= ~wall.opposite

    def close_wall(self, x: int, y: int, wall: Wall) -> None:
        """Close the shared wall between cell (x, y) and its neighbor.

        Sets the given wall bit on (x, y) and the opposite wall bit on
        the adjacent cell so both cells remain consistent.

        Args:
            x: Column index of the cell (0 to width - 1).
            y: Row index of the cell (0 to height - 1).
            wall: Single direction to close (e.g., Wall.EAST).

        Raises:
            ValueError: If (x, y) is out of bounds, if wall is not a single
                direction, or if closing it would modify the outer border.
        """
        if not self.in_bounds(x, y):
            raise ValueError(f"Coordinates ({x}, {y}) are out of bounds")
        step_x, step_y = wall.step
        next_x, next_y = x + step_x, y + step_y
        if not self.in_bounds(next_x, next_y):
            raise ValueError("Cannot modify an outer border wall")
        self._grid[y][x] |= wall
        self._grid[next_y][next_x] |= wall.opposite

    def get_pattern_cells(self) -> set[tuple[int, int]]:
        """Return centered (x, y) coordinates for the '42' closed-cell pattern.

        Requires at least a 9x7 maze so a 1-cell corridor border remains
        around the 7x5 pattern.

        Returns:
            A set of (x, y) coordinates to keep fully closed, or an empty
            set if the maze is too small to fit the pattern.

        Raises:
            ValueError: If entry or exit overlaps a '42' pattern cell.
        """
        pattern_h = len(PATTERN_42)
        pattern_w = len(PATTERN_42[0])
        if self.width < pattern_w + 2 or self.height < pattern_h + 2:
            return set()

        start_x = (self.width - pattern_w) // 2
        start_y = (self.height - pattern_h) // 2

        cells: set[tuple[int, int]] = set()
        for row_idx, row in enumerate(PATTERN_42):
            for col_idx, char in enumerate(row):
                if char == "#":
                    cells.add((start_x + col_idx, start_y + row_idx))

        if self.entry in cells or self.exit in cells:
            raise ValueError("entry and exit cannot overlap the '42' pattern")
        return cells

    def reset(self) -> None:
        """Reset all cells in the grid to fully closed (ALL_WALLS)."""
        self._grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
