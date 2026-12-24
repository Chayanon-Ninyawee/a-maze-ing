*This project has been created as part of the 42 curriculum by sisupapi, cninyawe.*

# A-Maze-ing

## Description

A-Maze-ing reads a config file, generates a maze from it, writes the maze
to a file in a hex format, and shows it in a window where you can
regenerate it, toggle the shortest path and change colours.

Two kinds of maze can be generated:

- **Perfect** (`PERFECT=True`): exactly one path between any two cells,
  no loops.
- **Pac-Man board** (`PERFECT=False`): every corridor is reachable, there
  are several independent routes, and there are no dead ends, so the
  board could be used for a Pac-Man-like game.

Every maze has a "42" drawn in the middle with fully closed cells, as long
as it's at least 9x7.

The generator lives in its own package, `mazegen`, so it can be reused in
later projects (see [Reusable code](#reusable-code)).

## Instructions

### Requirements

- Python 3.10 or later
- git, CMake and a C/C++ compiler, to build MLX42
- GLFW and OpenGL development files. On Ubuntu:
  `sudo apt install build-essential cmake libglfw3-dev xorg-dev`

### Install

```sh
make install
```

This creates a virtual environment in `.venv` with the dev tools from
`requirements.txt` (flake8, mypy, build), then clones and builds
[MLX42](https://github.com/codam-coding-college/MLX42) as a shared library.

### Run

```sh
make run
# or
python3 a_maze_ing.py config.txt
```

The maze is written to `OUTPUT_FILE` and a window opens, where it gets
built wall by wall in about 2 seconds.

| Key | Button | Action |
|-----|-------------|----------------------------------------|
| R | New maze | Generate a new maze (next seed) |
| P | Hide path | Show or hide the shortest path |
| C | Wall colour | Cycle through wall colours |
| F | 42 colour | Cycle through colours for the "42" |
| A | Replay | Replay the generation animation |
| ESC | Quit | Close the window |

Hovering a cell shows its coordinates and walls in the side panel, and
clicking it prints them in the terminal.

### Other make rules

| Rule | What it does |
|--------------------|-------------------------------------------------------|
| `make debug` | Run the program under `pdb` |
| `make lint` | `flake8 .` and `mypy .` with the subject's flags |
| `make lint-strict` | `flake8 .` and `mypy . --strict` |
| `make package` | Build `mazegen-1.0.0-py3-none-any.whl` at the root |
| `make clean` | Remove caches and build files |
| `make fclean` | `clean`, plus remove `.venv` and `MLX42` |

## Config file

One `KEY=VALUE` per line. Empty lines and lines starting with `#` are
ignored, and spaces around keys and values are allowed.

| Key | Required | Value |
|---------------|----------|----------------------------------------------------|
| `WIDTH` | yes | Number of columns, 1 to 500 |
| `HEIGHT` | yes | Number of rows, 1 to 500 |
| `ENTRY` | yes | Entry cell as `x,y`, inside the maze |
| `EXIT` | yes | Exit cell as `x,y`, inside the maze, not the entry |
| `OUTPUT_FILE` | yes | Path of the output file |
| `PERFECT` | yes | `True` or `False` (case doesn't matter) |
| `SEED` | no | Any int. Same seed, same maze. Random if missing. |
| `ALGORITHM` | no | `dfs` (default) or `aldous-broder` (case doesn't matter) |

Sizes are capped at 500 to keep the program usable: at 500x500 each cell
is already 2 px and the window is about 1010 px tall, DFS takes around
4 s and Aldous-Broder around 30 s. Bigger mazes wouldn't fit on screen
and would take minutes to generate.

Unknown keys, repeated keys, empty values and missing required keys are
errors. Each error message says what's wrong, with the line number when
it's about one line, and the program exits with status 1 instead of
crashing. The entry and exit also
can't be inside the "42" pattern.

The default `config.txt`:

```
# A-Maze-ing default configuration
# One KEY=VALUE per line. Lines starting with # are ignored.
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
# Optional: carving algorithm, dfs (default) or aldous-broder
# ALGORITHM=dfs
# Optional: fix the seed to get the same maze every time
# SEED=42
```

### Output file

One hex digit per cell, one line per row. Each bit is a closed wall:
North = 1, East = 2, South = 4, West = 8. After an empty line come the
entry, the exit and the shortest path as `N`/`E`/`S`/`W` letters:

```
D3B95139393D1553D13B
96C696AAC6A96D3C56C2
...

0,0
19,14
ESWSEEEENENESSSSEEESSSS...
```

## Maze generation

### Algorithm

The program uses an iterative **depth-first search** (recursive
backtracker). Starting from the entry, it walks to a random unvisited
neighbour, opens the wall between them, and backtracks when it gets stuck,
until every cell has been visited. The "42" cells are marked as visited
from the start, so they're never opened. The result is a perfect maze.

For `PERFECT=False`, the perfect maze is then braided: for every dead end,
it tries the closed walls in random order and opens the first one that
doesn't create a fully open 3x3 area. Walls on the border or facing the
"42" are never opened. This adds loops and
removes dead ends.

The second algorithm, **Aldous-Broder**, builds a uniform spanning tree
with a random walk. Pick it with `ALGORITHM=aldous-broder` in the config
file. The panel shows which algorithm made the current maze.

The shortest path is found with a breadth-first search from the entry.

### Why this algorithm

DFS is simple, runs in linear time, works without recursion limits on big
mazes, and gives long winding corridors that look good on screen. Its
long corridors also leave relatively few dead ends, which makes the
braiding step for Pac-Man boards cheaper. Aldous-Broder gives unbiased
mazes but gets slow on big grids, so it's kept as an option instead of the
default.

## Reusable code

The `mazegen` package (`mazegen/`) is the reusable part. It has no
dependencies and doesn't know about the config file, the output format or
the display. It's built as `mazegen-1.0.0-py3-none-any.whl` at the root of
the repo, and the same documentation ships inside it
(`mazegen/README.md`).

To rebuild it from source:

```sh
make package
# or, in any virtualenv:
pip install build && python -m build --wheel --outdir .
```

### Install

```sh
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic example

```python
from mazegen import Maze, MazeGenerator, solve_bfs

maze = Maze(width=20, height=15, entry=(0, 0), exit=(19, 14))
MazeGenerator().generate(maze)
path = solve_bfs(maze)

print(path)  # e.g. "EESSENW...", one letter per step
```

### Parameters

Everything about the maze itself is set on `Maze`:

| Argument | Meaning |
|-----------|------------------------------------------------------------|
| `width` | Number of columns. |
| `height` | Number of rows. |
| `entry` | Start cell as `(x, y)`. |
| `exit` | Goal cell as `(x, y)`, different from `entry`. |
| `perfect` | `True` for exactly one path between any two cells. `False` (the default) adds loops and removes dead ends. |
| `seed` | Any int. The same seed gives the same maze. `None` (the default) picks a random one, readable afterwards as `maze.seed`. |

The carving algorithm is picked on `MazeGenerator`:

```python
from mazegen import AldousBroderAlgorithm, DfsAlgorithm, MazeGenerator

MazeGenerator(DfsAlgorithm())           # long winding corridors (default)
MazeGenerator(AldousBroderAlgorithm())  # unbiased, more short branches
```

Calling `generate()` again on the same `Maze` resets it and carves a new
one. Change `maze.seed` first to get a different maze.

### Reading the maze

`maze.grid[y][x]` is an int whose bits are the closed walls of that cell
(`Wall.NORTH` = 1, `Wall.EAST` = 2, `Wall.SOUTH` = 4, `Wall.WEST` = 8):

```python
from mazegen import Wall

maze.has_wall(3, 2, Wall.EAST)   # True if the east wall of (3, 2) is closed
maze.get_cell(3, 2)              # all walls of (3, 2), e.g. 0b1010
maze.get_pattern_cells()         # cells of the "42" pattern, kept closed
```

### The solution

`solve_bfs(maze)` returns the shortest path from `entry` to `exit` as a
string of `N`, `E`, `S` and `W`. To walk it:

```python
x, y = maze.entry
for letter in path:
    dx, dy = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}[letter]
    x, y = x + dx, y + dy
```

### Example: an ASCII renderer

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

### Also reusable: mlxpy

`mlxpy/` is a small, typed Python binding for MLX42 written for this
project, with a window class, an RGBA canvas, text labels, buttons, and
keyboard and mouse hooks. It doesn't depend on the maze code, so it can be
copied into another project that needs a simple window.

## Features

- Graphical display with MLX42, with a side panel of buttons that mirror
  the keyboard shortcuts
- Mouse support: clickable buttons, hover highlight, and info about the
  cell under the cursor
- Wall and "42" colours that can be cycled at runtime
- **Bonus, no dead ends:** with `PERFECT=False` the board is fully
  braided. `python3 maze_analyzer.py maze.txt --max-dead-ends 0` confirms
  it.
- **Bonus, animation:** every new maze is built on screen wall by wall,
  in about 2 seconds whatever its size, and A replays it. `mazegen` isn't
  changed for this: `RecordingMaze` (in `amazeing/maze_state.py`) is a
  `Maze` subclass that logs each wall the generator opens or closes, and
  the renderer replays that log a few walls per frame
- **Bonus, multiple algorithms:** DFS and Aldous-Broder, picked with the
  `ALGORITHM` config key

## Team and project management

### Roles

- **sisupapi**: the `mazegen` package: the `Maze` model and its walls,
  the DFS and Aldous-Broder algorithms, braiding for Pac-Man boards, the
  BFS solver, and the ASCII renderer shown in the README.
- **cninyawe**: repo setup, the config parser, the output file, the MLX42
  display (`mlxpy` and the renderer), the Makefile, packaging, and
  connecting the generator to the rest of the program.

### Planning

We split the project in two from the start: one person on the generator,
one on everything around it (config, output, display, tooling), meeting
on the interface between them. The generator was written on its own
branch (`maze-gen`) from Dec 21 to Dec 23, the rest on `renderer`, and
both were merged on Dec 24 through a small adapter class
(`amazeing/maze_state.py`).

The plan changed in a few places:

- We first planned a single `MazeGenerator` class with `generate()` and
  `solve()` methods for the display to call. The generator ended up split
  into a `Maze` model, a `MazeGenerator` with pluggable algorithms and a
  `solve_bfs()` function, which is cleaner to reuse. Instead of rewriting
  either side, we connected them with an adapter class.
- For the display we looked at both the MiniLibX wheel provided with the
  subject and MLX42. We went with MLX42 once our campus confirmed it was
  allowed, and wrote our own typed binding for it.
- Packaging, the license and this README were left for the end, after
  both parts were merged.

### What worked well and what could be improved

Worked well:

- Splitting along the generator / everything-else line let us work in
  parallel on separate branches, and the merge had no conflicts.
- Having `make lint` in the Makefile caught type and style problems
  early.
- `maze_analyzer.py` made it quick to check both maze modes, and it
  confirmed the no-dead-end bonus.

Could be improved:

- We should have agreed on the exact generator interface earlier. The
  adapter was only needed because each side assumed a different one.
- There are no automated tests. Everything was checked by running the
  program and the analyzer.

### Tools

- git and GitHub, with one branch per part
- flake8 and mypy, run with `make lint`
- Python virtual environments and `build` for packaging
- CMake, to build MLX42
- The provided `maze_analyzer.py`, to check the generated mazes
- Claude Code (see below)

## Resources

- Jamis Buck, *Mazes for Programmers* (Pragmatic Bookshelf, 2015)
- Jamis Buck, [Maze generation algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap),
  a series of blog posts covering DFS, Aldous-Broder and others
- [Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
  on Wikipedia
- [Maze Generation Algorithms - An Exploration](https://professor-l.github.io/mazes/),
  an overview of common maze generation algorithms
- [MLX42 documentation](https://github.com/codam-coding-college/MLX42/tree/master/docs)
- Python docs: [ctypes](https://docs.python.org/3/library/ctypes.html),
  [dataclasses](https://docs.python.org/3/library/dataclasses.html),
  [enum.IntFlag](https://docs.python.org/3/library/enum.html#enum.IntFlag)
- [PEP 257](https://peps.python.org/pep-0257/), docstring conventions
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

### How AI was used

Claude Code was used to help write this README and test the program.
