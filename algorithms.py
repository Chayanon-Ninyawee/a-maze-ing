from abc import ABC, abstractmethod
import random

from maze import ALL_WALLS, Maze, Wall


class MazeAlgorithm(ABC):
    """Abstract base class for maze carving algorithms."""

    @abstractmethod
    def carve(self, maze: Maze, rng: random.Random) -> None:
        """Carve passages into the given maze using the provided RNG.

        Args:
            maze: The Maze instance whose walls will be opened.
            rng: Seeded random.Random instance for reproducible carving.
        """


class DfsAlgorithm(MazeAlgorithm):
    """Carve a perfect maze using iterative Depth-First Search."""

    def carve(self, maze: Maze, rng: random.Random) -> None:
        """Carve passages into the maze using a stack-based DFS.

        Args:
            maze: The Maze instance whose walls will be opened.
            rng: Seeded random.Random instance for reproducible carving.
        """
        visited_cells: set[tuple[int, int]] = maze.get_pattern_cells()
        start_cell = maze.entry
        visited_cells.add(start_cell)
        path_stack: list[tuple[int, int]] = [start_cell]

        while path_stack:
            curr_x, curr_y = path_stack[-1]
            unvisited_neighbors: list[tuple[int, int, Wall]] = []

            for direction in Wall:
                step_x, step_y = direction.step
                next_x, next_y = curr_x + step_x, curr_y + step_y
                next_cell = (next_x, next_y)
                if (
                    maze.in_bounds(next_x, next_y)
                    and next_cell not in visited_cells
                ):
                    unvisited_neighbors.append(
                        (next_x, next_y, direction)
                    )

            if unvisited_neighbors:
                next_x, next_y, direction = rng.choice(unvisited_neighbors)
                maze.open_wall(curr_x, curr_y, direction)
                visited_cells.add((next_x, next_y))
                path_stack.append((next_x, next_y))
            else:
                path_stack.pop()



def debug_print(maze: Maze) -> None:
    """Print a quick ASCII view of the maze for testing."""
    for y in range(maze.height):
        top = ""
        mid = ""
        for x in range(maze.width):
            top += "+---" if maze.has_wall(x, y, Wall.NORTH) else "+   "
            left = "|" if maze.has_wall(x, y, Wall.WEST) else " "
            if (x, y) == maze.entry:
                body = " E "
            elif (x, y) == maze.exit:
                body = " X "
            elif maze.get_cell(x, y) == ALL_WALLS:
                body = "###"
            else:
                body = "   "
            mid += left + body
        print(top + "+")
        print(mid + "|")
    print("+---" * maze.width + "+")


if __name__ == "__main__":
    test_maze = Maze(
        width=15, height=11, entry=(0, 0), exit=(14, 10), seed=42
    )
    rng = random.Random(test_maze.seed)
    DfsAlgorithm().carve(test_maze, rng)
    debug_print(test_maze)
