"""Draw a maze on a Canvas: walls, the "42" pattern, entry, exit and path."""

from amazeing.maze_state import MazeState, WallChange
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


def wall_rect(x: int, y: int, wall: Wall, cell: int,
              corners: bool = True) -> tuple[int, int, int, int]:
    """Return the (left, top, width, height) of one wall of a cell.

    With corners=False the two end pixels are left out. They're shared
    with the walls around them, so erasing them would cut those walls.
    """
    t = wall_thickness(cell)
    left, top = x * cell, y * cell
    if wall == Wall.NORTH:
        rect = (left, top, cell + t, t)
    elif wall == Wall.SOUTH:
        rect = (left, top + cell, cell + t, t)
    elif wall == Wall.WEST:
        rect = (left, top, t, cell + t)
    else:
        rect = (left + cell, top, t, cell + t)
    if corners:
        return rect
    rx, ry, rw, rh = rect
    if rw > rh:
        return (rx + t, ry, rw - 2 * t, rh)
    return (rx, ry + t, rw, rh - 2 * t)


def draw_wall_change(canvas: Canvas, change: WallChange, cell: int,
                     wall_color: int) -> None:
    """Paint one opened or closed wall onto an already drawn maze."""
    x, y, wall, opened = change
    if opened:
        canvas.rect(*wall_rect(x, y, wall, cell, corners=False), BACKGROUND)
    else:
        canvas.rect(*wall_rect(x, y, wall, cell), wall_color)


def draw_maze(maze: MazeState, cell: int, wall_color: int,
              pattern_color: int, show_path: bool,
              grid: list[list[int]] | None = None) -> Canvas:
    """Draw the maze and return it as a Canvas.

    Args:
        maze: The maze to draw.
        cell: Size of one cell in pixels.
        wall_color: Wall colour as 0xRRGGBBAA.
        pattern_color: Colour of the "42" cells.
        show_path: Whether to draw the shortest path on top.
        grid: Walls to draw instead of maze.grid, e.g. a fully closed
            grid to start an animation from.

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
    for y, row in enumerate(maze.grid if grid is None else grid):
        for x, walls in enumerate(row):
            for wall in Wall:
                if walls & wall:
                    canvas.rect(*wall_rect(x, y, wall, cell), wall_color)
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
