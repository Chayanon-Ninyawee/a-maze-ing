"""Shortest path from entry to exit, using breadth-first search."""

from collections import deque

from mazegen.maze import Maze, Wall

WALL_TO_LETTER: dict[Wall, str] = {
    Wall.NORTH: "N",
    Wall.EAST: "E",
    Wall.SOUTH: "S",
    Wall.WEST: "W",
}


def solve_bfs(maze: Maze) -> str:
    """Find the shortest valid path from entry to exit using BFS.

    Args:
        maze: A carved Maze instance with valid entry and exit cells.

    Returns:
        A string of cardinal directions ('N', 'E', 'S', 'W') describing
        the shortest path from maze.entry to maze.exit.

    Raises:
        ValueError: If no valid path exists between entry and exit.
    """
    start_x, start_y = maze.entry
    queue: deque[tuple[int, int, str]] = deque([(start_x, start_y, "")])
    visited: set[tuple[int, int]] = {maze.entry}

    while queue:
        curr_x, curr_y, path = queue.popleft()
        if (curr_x, curr_y) == maze.exit:
            return path

        for direction in Wall:
            if maze.has_wall(curr_x, curr_y, direction):
                continue

            step_x, step_y = direction.step
            next_x, next_y = curr_x + step_x, curr_y + step_y

            if (
                not maze.in_bounds(next_x, next_y)
                or (next_x, next_y) in visited
            ):
                continue

            visited.add((next_x, next_y))
            next_path = path + WALL_TO_LETTER[direction]
            queue.append((next_x, next_y, next_path))

    raise ValueError("No valid path found between entry and exit")
