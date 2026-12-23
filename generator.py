import random

from algorithms import DfsAlgorithm, MazeAlgorithm
from maze import Maze


class MazeGenerator:
    """Orchestrates maze creation, carving, and optional loop braiding."""

    def __init__(self, algorithm: MazeAlgorithm | None = None) -> None:
        self.algorithm: MazeAlgorithm = algorithm or DfsAlgorithm()

    def generate(self, maze: Maze) -> Maze:
        """Carve the given maze using its seed and perfect setting."""
        maze.reset()
        rng = random.Random(maze.seed)
        self.algorithm.carve(maze, rng)
        if not maze.perfect:
            self._add_loops(maze, rng)
        return maze
