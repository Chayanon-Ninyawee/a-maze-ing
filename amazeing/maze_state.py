"""Glue between mazegen and the rest of the program."""

from mazegen import Maze, MazeGenerator, solve_bfs


class MazeState:
    """A maze together with its generator, solved path and "42" cells.

    The renderer and the output writer only talk to this class, so they
    don't need to know how mazegen splits things up.

    Attributes:
        maze: The mazegen Maze (size, entry, exit, seed and walls).
        generator: The MazeGenerator used to carve it.
        path: The shortest path as N/E/S/W letters, "" until solved.
        pattern: Cells of the "42" pattern, empty if the maze is too
            small for it.
        algorithm: Name of the carving algorithm, shown in the panel.
    """

    def __init__(self, maze: Maze, generator: MazeGenerator,
                 algorithm: str = "") -> None:
        """Wrap a maze and the generator that will carve it.

        Args:
            maze: The maze to wrap.
            generator: The generator that carves it.
            algorithm: Name of the generator's algorithm, for display.

        Raises:
            ValueError: If the entry or exit is inside the "42" pattern.
        """
        self.maze = maze
        self.generator = generator
        self.path = ""
        self.pattern = maze.get_pattern_cells()
        self.algorithm = algorithm

    @property
    def width(self) -> int:
        """int: Maze width in cells."""
        return self.maze.width

    @property
    def height(self) -> int:
        """int: Maze height in cells."""
        return self.maze.height

    @property
    def entry(self) -> tuple[int, int]:
        """tuple[int, int]: Entry cell as (x, y)."""
        return self.maze.entry

    @property
    def exit(self) -> tuple[int, int]:
        """tuple[int, int]: Exit cell as (x, y)."""
        return self.maze.exit

    @property
    def perfect(self) -> bool:
        """bool: True for a perfect maze."""
        return self.maze.perfect

    @property
    def seed(self) -> int:
        """int: Seed of the current maze."""
        return self.maze.seed

    @property
    def grid(self) -> list[list[int]]:
        """list[list[int]]: Wall bits of each cell, indexed grid[y][x]."""
        return self.maze.grid

    def generate(self, seed: int | None = None) -> None:
        """Carve a new maze and clear the old path.

        Args:
            seed: Seed for the new maze. If None, the current seed is reused.
        """
        if seed is not None:
            self.maze.seed = seed
        self.generator.generate(self.maze)
        self.path = ""

    def solve(self) -> str:
        """Solve the maze, store the shortest path and return it."""
        self.path = solve_bfs(self.maze)
        return self.path
