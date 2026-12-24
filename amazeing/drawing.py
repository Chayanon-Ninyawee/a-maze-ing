"""Draw a maze on a Canvas: walls, the "42" pattern, entry, exit and path."""

from amazeing.maze_state import MazeState
from mazegen import Wall
from mlxpy import Canvas

BACKGROUND = 0x1E1E1EFF
ENTRY_COLOR = 0x43A047FF
EXIT_COLOR = 0xE53935FF
PATH_COLOR = 0xFFEB3BFF
MOVES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def wall_thickness(cell: int) -> int:
    """Return how many pixels thick the walls are for this cell size."""
    return max(1, cell // 8)


def maze_size(maze: MazeState, cell: int) -> tuple[int, int]:
    """Return the (width, height) in pixels of the drawn maze."""
    thickness = wall_thickness(cell)
    return (maze.width * cell + thickness, maze.height * cell + thickness)


def path_cells(maze: MazeState) -> list[tuple[int, int]]:
    """Follow maze.path from the entry and return every cell it visits."""
    x, y = maze.entry
    cells = [(x, y)]
    for letter in maze.path:
        dx, dy = MOVES[letter]
        x, y = x + dx, y + dy
        cells.append((x, y))
    return cells


def draw_maze(maze: MazeState, cell: int, wall_color: int,
              pattern_color: int, show_path: bool) -> Canvas:
    """Draw the maze and return it as a Canvas.

    Args:
        maze: The maze to draw.
        cell: Size of one cell in pixels.
        wall_color: Wall colour as 0xRRGGBBAA.
        pattern_color: Colour of the "42" cells.
        show_path: Whether to draw the shortest path on top.

    Returns:
        A Canvas of size maze_size(maze, cell).
    """
    width, height = maze_size(maze, cell)
    canvas = Canvas(width, height, BACKGROUND)
    t = wall_thickness(cell)
    for x, y in maze.pattern:
        canvas.rect(x * cell, y * cell, cell + t, cell + t, pattern_color)
    for (x, y), color in ((maze.entry, ENTRY_COLOR),
                          (maze.exit, EXIT_COLOR)):
        canvas.rect(x * cell + t, y * cell + t, cell - t, cell - t, color)
    if show_path:
        draw_path(canvas, maze, cell)
    for y, row in enumerate(maze.grid):
        for x, walls in enumerate(row):
            left, top = x * cell, y * cell
            if walls & Wall.NORTH:
                canvas.rect(left, top, cell + t, t, wall_color)
            if walls & Wall.SOUTH:
                canvas.rect(left, top + cell, cell + t, t, wall_color)
            if walls & Wall.WEST:
                canvas.rect(left, top, t, cell + t, wall_color)
            if walls & Wall.EAST:
                canvas.rect(left + cell, top, t, cell + t, wall_color)
    return canvas


def draw_path(canvas: Canvas, maze: MazeState, cell: int) -> None:
    """Draw the path as a line through the centre of each cell."""
    size = max(1, cell // 4)
    offset = (cell + wall_thickness(cell) - size) // 2
    cells = path_cells(maze)
    for (x1, y1), (x2, y2) in zip(cells, cells[1:]):
        left = min(x1, x2) * cell + offset
        top = min(y1, y2) * cell + offset
        canvas.rect(left, top, abs(x2 - x1) * cell + size,
                    abs(y2 - y1) * cell + size, PATH_COLOR)
