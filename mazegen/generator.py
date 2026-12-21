"""Maze generator: one class that builds the maze and finds its solution.

Each cell is stored as an int whose bits say which walls are closed, the
same encoding as the output file: bit 0 North, 1 East, 2 South, 3 West.
"""

import random

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
ALL_WALLS = NORTH | EAST | SOUTH | WEST

# The "42" drawn with closed cells: 3x5 digits with one column between them
PATTERN_42 = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
]
PATTERN_WIDTH = len(PATTERN_42[0])
PATTERN_HEIGHT = len(PATTERN_42)


class MazeGenerator:
    """Generate a maze and its shortest solution.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        perfect: True for exactly one path between any two cells.
        seed: Seed of the last generation, to reproduce it.
        grid: grid[y][x] holds the closed walls of the cell (x, y).
        pattern: Cells of the "42" pattern, always fully closed. Empty if
            the maze is too small for it.
        path: Shortest path from entry to exit, as letters N, E, S, W.
    """

    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit: tuple[int, int], perfect: bool = True,
                 seed: int | None = None) -> None:
        """Check the parameters and prepare an empty maze.

        Args:
            width: Number of columns, at least 1.
            height: Number of rows, at least 1.
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y), different from entry.
            perfect: True for a perfect maze.
            seed: Seed for the random generator. None picks one at random.

        Raises:
            ValueError: If a parameter makes the maze impossible.
        """
        if width < 1 or height < 1:
            raise ValueError("width and height must be at least 1")
        for name, cell in (("entry", entry), ("exit", exit)):
            if not (0 <= cell[0] < width and 0 <= cell[1] < height):
                raise ValueError(f"{name} ({cell[0]},{cell[1]}) is "
                                 "outside the maze")
        if entry == exit:
            raise ValueError("entry and exit must be different")
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed if seed is not None else random.randrange(2 ** 32)
        self.pattern = self._place_pattern()
        for name, cell in (("entry", entry), ("exit", exit)):
            if cell in self.pattern:
                raise ValueError(f"{name} ({cell[0]},{cell[1]}) is inside "
                                 "the '42' pattern")
        self.grid: list[list[int]] = [
            [ALL_WALLS] * width for _ in range(height)
        ]
        self.path = ""

    def _place_pattern(self) -> set[tuple[int, int]]:
        """Return the cells of the "42" pattern, centred in the maze.

        The pattern needs a free cell all around it, so that the corridors
        can go around. If the maze is too small, return an empty set.
        """
        if (self.width < PATTERN_WIDTH + 2
                or self.height < PATTERN_HEIGHT + 2):
            return set()
        left = (self.width - PATTERN_WIDTH) // 2
        top = (self.height - PATTERN_HEIGHT) // 2
        cells: set[tuple[int, int]] = set()
        for y, row in enumerate(PATTERN_42):
            for x, char in enumerate(row):
                if char == "#":
                    cells.add((left + x, top + y))
        return cells

    def generate(self, seed: int | None = None) -> list[list[int]]:
        """Build a new maze in self.grid and return it.

        Args:
            seed: Seed for this generation. None keeps self.seed.

        Returns:
            The grid of walls, grid[y][x].
        """
        if seed is not None:
            self.seed = seed
        rng = random.Random(self.seed)
        self.grid = [[ALL_WALLS] * self.width for _ in range(self.height)]
        self.path = ""
        # TODO: carve the maze with rng. Keep the pattern cells closed, the
        # outer border closed, and each shared wall the same on both sides.
        # PERFECT=True: one path only. PERFECT=False: a Pac-Man board.
        del rng
        return self.grid

    def solve(self) -> str:
        """Find the shortest path from entry to exit.

        Returns:
            The path as letters N, E, S, W, also stored in self.path.
            Empty if there is no path.
        """
        # TODO: breadth-first search from self.entry to self.exit
        self.path = ""
        return self.path
