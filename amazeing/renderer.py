"""Display the maze in an MLX42 window, with a button panel on the right.

Every action has both a key and a button: R / "New maze", P / "Hide path",
C / "Wall colour", F / "42 colour", A / "Replay" and ESC / "Quit". Each new
maze is animated wall by wall. The panel also shows the seed, the path
length and info about the cell under the mouse.
"""

import math
from typing import Any, Callable

from amazeing.drawing import (BACKGROUND, draw_maze, draw_wall_change,
                              maze_size)
from amazeing.maze_state import MazeState
from mazegen import Wall
from mlxpy import Button, Canvas, Label, MlxWindow, keys, mouse

WALL_COLORS = [0xFFFFFFFF, 0x4FC3F7FF, 0xFF8A65FF, 0xAED581FF, 0xBA68C8FF]
PATTERN_COLORS = [0x5C6BC0FF, 0xFFD54FFF, 0xEF5350FF, 0x26A69AFF]
PANEL_COLOR = 0x2A2A2AFF
BUTTON_COLOR = 0x3A3A3AFF
BUTTON_HOVER_COLOR = 0x555555FF
BUTTON_BORDER_COLOR = 0x6A6A6AFF
TEXT_COLOR = 0xFFFFFFFF
DIM_TEXT_COLOR = 0x9E9E9EFF

MAX_MAZE_WIDTH = 1100
MAX_MAZE_HEIGHT = 860
MAX_CELL = 40
MARGIN = 20
SMALL_MARGIN = 4
MAX_WINDOW_HEIGHT = 1000
PANEL_WIDTH = 260
PADDING = 14
BUTTON_HEIGHT = 36
BUTTON_GAP = 10
LINE_HEIGHT = 24
PANEL_MIN_HEIGHT = 560
ANIMATION_FRAMES = 120  # about 2 seconds at 60 fps
WALL_LETTERS = (("N", Wall.NORTH), ("E", Wall.EAST),
                ("S", Wall.SOUTH), ("W", Wall.WEST))
HELP = ("R: new maze   P: path   C: wall colour   F: 42 colour   "
        "A: replay   ESC: quit")


class MazeRenderer:
    """Window that shows a maze and handles keys, clicks and hover."""

    def __init__(self, maze: MazeState,
                 regenerate: Callable[[], None]) -> None:
        """Set up the renderer. The window only opens in run().

        Args:
            maze: The maze to show. It's read again after every change,
                so a regenerated maze shows up straight away.
            regenerate: Callback that rebuilds the maze in place.
        """
        self.maze = maze
        self.regenerate = regenerate
        self.cell = max(2, min(MAX_CELL, MAX_MAZE_WIDTH // maze.width,
                               MAX_MAZE_HEIGHT // maze.height))
        # Very tall mazes (up to 2 * 500 + 1 px) only fit on a 1080p screen
        # with thinner margins around them.
        tall = maze_size(maze, self.cell)[1] + 2 * MARGIN > MAX_WINDOW_HEIGHT
        self.margin = SMALL_MARGIN if tall else MARGIN
        self.show_path = True
        self.wall_index = 0
        self.pattern_index = 0
        self.panel_x = 0
        self.window_size = (0, 0)
        self._window: MlxWindow | None = None
        self._background: Any = None
        self._maze_image: Any = None
        self._buttons: list[Button] = []
        self._path_button: Button | None = None
        self._hovered: Button | None = None
        self._labels: dict[str, Label] = {}
        self._cell_under_cursor: tuple[int, int] | None = None
        self._animation: Canvas | None = None
        self._animation_step = 0
        self._steps_per_frame = 1

    def run(self) -> None:
        """Open the window and block until it's closed.

        Raises:
            MlxError: If MLX42 can't be loaded or fails.
        """
        maze_width, maze_height = maze_size(self.maze, self.cell)
        margin = self.margin
        self.panel_x = 2 * margin + maze_width
        self.window_size = (self.panel_x + PANEL_WIDTH + margin,
                            max(maze_height, PANEL_MIN_HEIGHT) + 2 * margin)
        with MlxWindow(*self.window_size, "A-Maze-ing") as window:
            self._window = window
            self._background = window.new_image(*self.window_size, 0, 0)
            self._maze_image = window.new_image(maze_width, maze_height,
                                                margin, margin)
            self._build_panel(window)
            self.draw_background()
            self.start_animation()
            self.update_info()
            window.on_frame(self._on_frame)
            window.on_key(self._on_key)
            window.on_click(self._on_click)
            window.on_mouse_move(self._on_mouse_move)
            print(HELP)
            window.run()
        self._window = None

    # Layout ---------------------------------------------------------------

    def _build_panel(self, window: MlxWindow) -> None:
        """Create the panel's title, buttons and info labels."""
        left = self.panel_x + PADDING
        width = PANEL_WIDTH - 2 * PADDING
        y = self.margin + PADDING
        self._labels["title"] = Label(window, left, y, "A-Maze-ing")
        y += LINE_HEIGHT + PADDING
        actions = [
            ("New maze      R", self.new_maze),
            ("Hide path     P", self.toggle_path),
            ("Wall colour   C", self.next_wall_color),
            ("42 colour     F", self.next_pattern_color),
            ("Replay        A", self.start_animation),
            ("Quit        ESC", self.quit),
        ]
        for text, action in actions:
            button = Button(left, y, width, BUTTON_HEIGHT, text, action)
            button.show(window, TEXT_COLOR)
            self._buttons.append(button)
            y += BUTTON_HEIGHT + BUTTON_GAP
        self._path_button = self._buttons[1]
        y += PADDING
        self._labels["info"] = Label(window, left, y, "Maze", DIM_TEXT_COLOR)
        for name in ("seed", "size", "algorithm", "path", "gap", "cell",
                     "walls"):
            y += LINE_HEIGHT
            self._labels[name] = Label(window, left, y)

    # Drawing --------------------------------------------------------------

    def draw_background(self) -> None:
        """Draw the background, the panel and the buttons (with hover)."""
        if self._window is None:
            return
        width, height = self.window_size
        canvas = Canvas(width, height, BACKGROUND)
        canvas.rect(self.panel_x, self.margin, PANEL_WIDTH,
                    height - 2 * self.margin,
                    PANEL_COLOR)
        for button in self._buttons:
            fill = (BUTTON_HOVER_COLOR if button is self._hovered
                    else BUTTON_COLOR)
            button.draw(canvas, fill, BUTTON_BORDER_COLOR)
        self._window.set_pixels(self._background, canvas.pixels)

    def draw(self) -> None:
        """Redraw the maze with the current colours and path setting.

        If an animation is running, it's skipped to the end.
        """
        if self._window is None:
            return
        self._animation = None
        canvas = draw_maze(self.maze, self.cell,
                           WALL_COLORS[self.wall_index],
                           PATTERN_COLORS[self.pattern_index],
                           self.show_path)
        self._window.set_pixels(self._maze_image, canvas.pixels)

    def start_animation(self) -> None:
        """Replay the generation of the current maze, wall by wall.

        It starts from a fully closed grid and applies the logged wall
        changes over about ANIMATION_FRAMES frames, whatever the size.
        """
        history = self.maze.history
        if self._window is None or not history:
            self.draw()
            return
        closed = [[0xF] * self.maze.width for _ in range(self.maze.height)]
        self._animation = draw_maze(self.maze, self.cell,
                                    WALL_COLORS[self.wall_index],
                                    PATTERN_COLORS[self.pattern_index],
                                    False, closed)
        self._animation_step = 0
        self._steps_per_frame = math.ceil(len(history) / ANIMATION_FRAMES)
        self._window.set_pixels(self._maze_image, self._animation.pixels)

    def _on_frame(self) -> None:
        """Apply the next wall changes of the animation, if one is running."""
        if self._window is None or self._animation is None:
            return
        history = self.maze.history
        end = min(self._animation_step + self._steps_per_frame, len(history))
        for change in history[self._animation_step:end]:
            draw_wall_change(self._animation, change, self.cell,
                             WALL_COLORS[self.wall_index])
        self._animation_step = end
        if end < len(history):
            self._window.set_pixels(self._maze_image, self._animation.pixels)
        else:
            self.draw()

    def update_info(self) -> None:
        """Update the seed, size and path length shown in the panel."""
        if not self._labels:
            return
        maze = self.maze
        kind = "perfect" if maze.perfect else "imperfect"
        self._labels["seed"].set_text(f"Seed: {maze.seed}")
        self._labels["size"].set_text(
            f"Size: {maze.width}x{maze.height} {kind}")
        self._labels["algorithm"].set_text(f"Algorithm: {maze.algorithm}")
        if not maze.path:
            path = "Path: none"
        else:
            path = f"Path: {len(maze.path)} steps"
            if not self.show_path:
                path += " (hidden)"
        self._labels["path"].set_text(path)
        self.update_cell_info()

    def update_cell_info(self) -> None:
        """Show info about the cell under the mouse, or a hint if none."""
        if self._cell_under_cursor is None:
            self._labels["cell"].set_text("Cell: point at one")
            self._labels["walls"].set_text("")
            return
        x, y = self._cell_under_cursor
        self._labels["cell"].set_text(f"Cell: ({x}, {y}){self._role(x, y)}")
        self._labels["walls"].set_text(f"Walls: {self._walls_text(x, y)}")

    def _role(self, x: int, y: int) -> str:
        """Return " entry", " exit", " 42", or "" for other cells."""
        if (x, y) == self.maze.entry:
            return " entry"
        if (x, y) == self.maze.exit:
            return " exit"
        if (x, y) in self.maze.pattern:
            return " 42"
        return ""

    def _walls_text(self, x: int, y: int) -> str:
        """Return the walls of a cell as text, e.g. "D (N-SW)"."""
        walls = self.maze.grid[y][x]
        letters = "".join(letter if walls & bit else "-"
                          for letter, bit in WALL_LETTERS)
        return f"{walls:X} ({letters})"

    # Actions (shared by keys and buttons) ---------------------------------

    def new_maze(self) -> None:
        """Generate a new maze and display it."""
        self.regenerate()
        self.start_animation()
        self.update_info()

    def toggle_path(self) -> None:
        """Toggle the shortest path on or off."""
        self.show_path = not self.show_path
        if self._path_button is not None and self._path_button.label:
            word = "Hide" if self.show_path else "Show"
            self._path_button.label.set_text(f"{word} path     P")
        self.draw()
        self.update_info()

    def next_wall_color(self) -> None:
        """Cycle to the next wall colour."""
        self.wall_index = (self.wall_index + 1) % len(WALL_COLORS)
        self.draw()

    def next_pattern_color(self) -> None:
        """Cycle to the next colour for the "42" cells."""
        self.pattern_index = (self.pattern_index + 1) % len(PATTERN_COLORS)
        self.draw()

    def quit(self) -> None:
        """Close the window."""
        if self._window is not None:
            self._window.close()

    # Events ---------------------------------------------------------------

    def _on_key(self, key: int, action: int) -> None:
        """Run the action bound to the pressed key."""
        if action != keys.PRESS:
            return
        actions = {
            keys.ESCAPE: self.quit,
            keys.letter("R"): self.new_maze,
            keys.letter("P"): self.toggle_path,
            keys.letter("C"): self.next_wall_color,
            keys.letter("F"): self.next_pattern_color,
            keys.letter("A"): self.start_animation,
        }
        if key in actions:
            actions[key]()

    def _on_click(self, button: int, action: int, mods: int, x: int,
                  y: int) -> None:
        """Run a clicked button's action, or print info on a clicked cell."""
        if button != mouse.LEFT or action != keys.PRESS:
            return
        for widget in self._buttons:
            if widget.contains(x, y):
                widget.on_press()
                return
        cell = self._cell_at(x, y)
        if cell is not None:
            print(f"Cell {cell}{self._role(*cell)}: "
                  f"walls {self._walls_text(*cell)}")

    def _on_mouse_move(self, x: int, y: int) -> None:
        """Update the button hover and the cell info as the mouse moves."""
        hovered = next((b for b in self._buttons if b.contains(x, y)), None)
        if hovered is not self._hovered:
            self._hovered = hovered
            self.draw_background()
        cell = self._cell_at(x, y)
        if cell != self._cell_under_cursor:
            self._cell_under_cursor = cell
            self.update_cell_info()

    def _cell_at(self, x: int, y: int) -> tuple[int, int] | None:
        """Return the maze cell at window pixel (x, y), or None."""
        if x < self.margin or y < self.margin:
            return None
        cell_x = (x - self.margin) // self.cell
        cell_y = (y - self.margin) // self.cell
        if cell_x < self.maze.width and cell_y < self.maze.height:
            return (cell_x, cell_y)
        return None
