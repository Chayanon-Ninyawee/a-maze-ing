"""Carving algorithms that turn a closed grid into a perfect maze."""

from abc import ABC, abstractmethod
import random

from mazegen.maze import Maze, Wall


class MazeAlgorithm(ABC):
    """Abstract base class for maze carving strategies."""

    @abstractmethod
    def carve(self, maze: Maze, rng: random.Random) -> None:
        """Carve a perfect maze into the given Maze instance.

        Args:
            maze: The reset Maze instance to carve in place.
            rng: Seeded random generator for reproducible carving.
        """


class DfsAlgorithm(MazeAlgorithm):
    """Carve a perfect maze using Iterative Depth-First Search (DFS)."""

    def carve(self, maze: Maze, rng: random.Random) -> None:
        """Carve long, winding corridors using a stack-based backtracker.

        Args:
            maze: The reset Maze instance to carve in place.
            rng: Seeded random generator for reproducible carving.
        """
        visited_cells: set[tuple[int, int]] = maze.get_pattern_cells()
        visited_cells.add(maze.entry)
        path_stack: list[tuple[int, int]] = [maze.entry]

        while path_stack:
            curr_x, curr_y = path_stack[-1]
            unvisited_neighbors: list[tuple[int, int, Wall]] = []

            for direction in Wall:
                step_x, step_y = direction.step
                next_x, next_y = curr_x + step_x, curr_y + step_y
                if (
                    maze.in_bounds(next_x, next_y)
                    and (next_x, next_y) not in visited_cells
                ):
                    unvisited_neighbors.append((next_x, next_y, direction))

            if unvisited_neighbors:
                next_x, next_y, direction = rng.choice(unvisited_neighbors)
                maze.open_wall(curr_x, curr_y, direction)
                visited_cells.add((next_x, next_y))
                path_stack.append((next_x, next_y))
            else:
                path_stack.pop()


class AldousBroderAlgorithm(MazeAlgorithm):
    """Carve an unbiased perfect maze using the Aldous-Broder algorithm."""

    def carve(self, maze: Maze, rng: random.Random) -> None:
        """Carve a uniform spanning tree via a random walk.

        Note:
            Produces unbiased mazes, though it is slower on very large
            grids compared to DFS.

        Args:
            maze: The reset Maze instance to carve in place.
            rng: Seeded random generator for reproducible carving.
        """
        pattern_cells: set[tuple[int, int]] = maze.get_pattern_cells()
        visited_cells: set[tuple[int, int]] = set(pattern_cells)
        visited_cells.add(maze.entry)
        total_cells = maze.width * maze.height
        curr_x, curr_y = maze.entry

        while len(visited_cells) < total_cells:
            neighbors: list[tuple[int, int, Wall]] = []
            for direction in Wall:
                step_x, step_y = direction.step
                next_x, next_y = curr_x + step_x, curr_y + step_y
                if (
                    maze.in_bounds(next_x, next_y)
                    and (next_x, next_y) not in pattern_cells
                ):
                    neighbors.append((next_x, next_y, direction))

            next_x, next_y, direction = rng.choice(neighbors)
            if (next_x, next_y) not in visited_cells:
                maze.open_wall(curr_x, curr_y, direction)
                visited_cells.add((next_x, next_y))
            curr_x, curr_y = next_x, next_y
