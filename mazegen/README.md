# mazegen

Generate mazes and find their shortest path. Pure Python 3.10+, no
dependencies.

## Install

```sh
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic example

```python
from mazegen import Maze, MazeGenerator, solve_bfs

maze = Maze(width=20, height=15, entry=(0, 0), exit=(19, 14))
MazeGenerator().generate(maze)
path = solve_bfs(maze)

print(path)  # e.g. "EESSENW...", one letter per step
```

## Parameters

Everything about the maze itself is set on `Maze`:

| Argument  | Meaning                                                    |
|-----------|------------------------------------------------------------|
| `width`   | Number of columns.                                         |
| `height`  | Number of rows.                                            |
| `entry`   | Start cell as `(x, y)`.                                    |
| `exit`    | Goal cell as `(x, y)`, different from `entry`.             |
| `perfect` | `True` for exactly one path between any two cells. `False` (the default) adds loops and removes dead ends. |
| `seed`    | Any int. The same seed gives the same maze. `None` (the default) picks a random one, readable afterwards as `maze.seed`. |

The carving algorithm is picked on `MazeGenerator`:

```python
from mazegen import AldousBroderAlgorithm, DfsAlgorithm, MazeGenerator

MazeGenerator(DfsAlgorithm())           # long winding corridors (default)
MazeGenerator(AldousBroderAlgorithm())  # unbiased, more short branches
```

Calling `generate()` again on the same `Maze` resets it and carves a new
one. Change `maze.seed` first to get a different maze.

## Reading the maze

`maze.grid[y][x]` is an int whose bits are the closed walls of that cell:

| Wall         | Bit |
|--------------|-----|
| `Wall.NORTH` | 1   |
| `Wall.EAST`  | 2   |
| `Wall.SOUTH` | 4   |
| `Wall.WEST`  | 8   |

```python
from mazegen import Wall

maze.has_wall(3, 2, Wall.EAST)   # True if the east wall of (3, 2) is closed
maze.get_cell(3, 2)              # all walls of (3, 2), e.g. 0b1010
maze.get_pattern_cells()         # cells of the "42" pattern, kept closed
```

When the maze is at least 9x7, a "42" made of fully closed cells is drawn
in the middle. Smaller mazes skip it and print a message.

## The solution

`solve_bfs(maze)` returns the shortest path from `entry` to `exit` as a
string of `N`, `E`, `S` and `W`. To walk it:

```python
x, y = maze.entry
for letter in path:
    dx, dy = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}[letter]
    x, y = x + dx, y + dy
```

## Example: an ASCII renderer

A complete program that only uses `mazegen`. It prints a maze in the
terminal with its shortest path, `S` for the entry, `E` for the exit and
`###` for the "42" cells:

```python
from mazegen import Maze, MazeGenerator, Wall, solve_bfs

MOVES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def get_path_cells(maze: Maze, path: str) -> set[tuple[int, int]]:
    """Follow the path from the entry and return every cell it visits."""
    x, y = maze.entry
    cells = {(x, y)}
    for letter in path:
        dx, dy = MOVES[letter]
        x, y = x + dx, y + dy
        cells.add((x, y))
    return cells


def render_ascii(maze: Maze, path_cells: set[tuple[int, int]]) -> str:
    """Draw the maze with +, - and |, marking entry, exit, "42" and path."""
    pattern_cells = maze.get_pattern_cells()
    lines = ["+" + "---+" * maze.width]
    for y in range(maze.height):
        row_cells = ["|"]
        row_bottom = ["+"]
        for x in range(maze.width):
            if (x, y) == maze.entry:
                marker = " S "
            elif (x, y) == maze.exit:
                marker = " E "
            elif (x, y) in pattern_cells:
                marker = "###"
            elif (x, y) in path_cells:
                marker = " * "
            else:
                marker = "   "
            east = "|" if maze.has_wall(x, y, Wall.EAST) else " "
            row_cells.append(marker + east)
            south = "---+" if maze.has_wall(x, y, Wall.SOUTH) else "   +"
            row_bottom.append(south)
        lines.append("".join(row_cells))
        lines.append("".join(row_bottom))
    return "\n".join(lines)


maze = Maze(width=15, height=11, entry=(0, 0), exit=(14, 10),
            perfect=True, seed=42)
MazeGenerator().generate(maze)
path = solve_bfs(maze)
print(f"Shortest path ({len(path)} steps): {path}")
print(render_ascii(maze, get_path_cells(maze, path)))
```
