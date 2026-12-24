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
