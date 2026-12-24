"""MazeGenerator: carves a maze and braids it for Pac-Man boards."""

import random

from mazegen.algorithms import DfsAlgorithm, MazeAlgorithm
from mazegen.maze import Maze, Wall


class MazeGenerator:
    """Orchestrate maze creation, carving, and optional loop braiding."""

    def __init__(self, algorithm: MazeAlgorithm | None = None) -> None:
        """Initialize the generator with a carving algorithm.

        Args:
            algorithm: MazeAlgorithm strategy to use. Defaults to
                DfsAlgorithm if None.
        """
        self.algorithm: MazeAlgorithm = algorithm or DfsAlgorithm()

    def generate(self, maze: Maze) -> Maze:
        """Reset and carve the given maze using its seed and perfect setting.

        Args:
            maze: The Maze instance to reset and carve in place.

        Returns:
            The carved Maze instance.
        """
        maze.reset()
        pattern_cells = maze.get_pattern_cells()
        if not pattern_cells:
            print("Error: maze is too small to fit the '42' pattern.")

        rng = random.Random(maze.seed)
        self.algorithm.carve(maze, rng)
        if not maze.perfect:
            self._add_loops(maze, rng, pattern_cells)
        return maze

    def _add_loops(
        self,
        maze: Maze,
        rng: random.Random,
        pattern_cells: set[tuple[int, int]],
    ) -> None:
        """Open extra walls on dead ends to create loops without 3x3 rooms.

        Attempts to eliminate every dead end so the non-perfect maze forms a
        playable Pac-Man-style board, while protecting outer borders, '42'
        pattern cells, and the no-3x3-open-area rule.

        Args:
            maze: The carved Maze instance to braid.
            rng: Seeded random generator for reproducible wall selection.
            pattern_cells: Set of (x, y) coordinates belonging to the '42'
                pattern that must remain closed.
        """
        dead_ends = self._find_dead_ends(maze, pattern_cells)
        rng.shuffle(dead_ends)

        for x, y in dead_ends:
            if not self._is_dead_end(maze, x, y):
                continue

            candidates = self._get_loop_candidates(maze, x, y, pattern_cells)
            rng.shuffle(candidates)

            for direction in candidates:
                maze.open_wall(x, y, direction)
                if self._has_open_3x3_around(maze, x, y):
                    maze.close_wall(x, y, direction)
                else:
                    break

    @staticmethod
    def _is_dead_end(maze: Maze, x: int, y: int) -> bool:
        """Return True if cell (x, y) has exactly 3 closed walls."""
        closed_walls = 0
        for wall in Wall:
            if maze.has_wall(x, y, wall):
                closed_walls += 1
        return closed_walls == 3

    def _find_dead_ends(
        self,
        maze: Maze,
        pattern_cells: set[tuple[int, int]],
    ) -> list[tuple[int, int]]:
        """Return all non-pattern cells that have exactly 3 closed walls."""
        dead_ends: list[tuple[int, int]] = []
        for y in range(maze.height):
            for x in range(maze.width):
                if (x, y) in pattern_cells:
                    continue
                if self._is_dead_end(maze, x, y):
                    dead_ends.append((x, y))
        return dead_ends

    @staticmethod
    def _get_loop_candidates(
        maze: Maze,
        x: int,
        y: int,
        pattern_cells: set[tuple[int, int]],
    ) -> list[Wall]:
        """Return closed walls around (x, y) that lead to valid neighbors."""
        candidates: list[Wall] = []
        for direction in Wall:
            if not maze.has_wall(x, y, direction):
                continue
            step_x, step_y = direction.step
            next_x, next_y = x + step_x, y + step_y
            if not maze.in_bounds(next_x, next_y):
                continue
            if (next_x, next_y) in pattern_cells:
                continue
            candidates.append(direction)
        return candidates

    def _has_open_3x3_around(self, maze: Maze, x: int, y: int) -> bool:
        """Check whether any 3x3 block containing (x, y) has no inner walls."""
        min_x = max(0, x - 2)
        max_x = min(maze.width - 3, x)
        min_y = max(0, y - 2)
        max_y = min(maze.height - 3, y)

        for start_y in range(min_y, max_y + 1):
            for start_x in range(min_x, max_x + 1):
                if self._is_open_3x3(maze, start_x, start_y):
                    return True
        return False

    @staticmethod
    def _is_open_3x3(maze: Maze, start_x: int, start_y: int) -> bool:
        """Return True if the 3x3 block at (start_x, start_y) is fully open."""
        for dy in range(3):
            for dx in range(3):
                cx = start_x + dx
                cy = start_y + dy
                if dx < 2 and maze.has_wall(cx, cy, Wall.EAST):
                    return False
                if dy < 2 and maze.has_wall(cx, cy, Wall.SOUTH):
                    return False
        return True
