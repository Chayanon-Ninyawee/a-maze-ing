"""Print mazes as ASCII art, as an example of using mazegen.

Run it from the repo root: python3 -m examples.ascii_demo
"""

from mazegen.algorithms import DfsAlgorithm
from mazegen.generator import MazeGenerator
from mazegen.maze import Maze, Wall
from mazegen.solver import solve_bfs

LETTER_TO_WALL: dict[str, Wall] = {
    "N": Wall.NORTH,
    "E": Wall.EAST,
    "S": Wall.SOUTH,
    "W": Wall.WEST,
}


def get_path_cells(maze: Maze, path: str) -> set[tuple[int, int]]:
    """Follow the path from the entry and return every cell it visits."""
    curr_x, curr_y = maze.entry
    cells: set[tuple[int, int]] = {(curr_x, curr_y)}
    for letter in path:
        step_x, step_y = LETTER_TO_WALL[letter].step
        curr_x += step_x
        curr_y += step_y
        cells.add((curr_x, curr_y))
    return cells


def render_ascii(
    maze: Maze,
    path_cells: set[tuple[int, int]] | None = None,
) -> str:
    """Draw the maze with +, - and |, marking entry, exit, "42" and path."""
    shown_path = path_cells or set()
    pattern_cells = maze.get_pattern_cells()
    lines: list[str] = ["+" + "---+" * maze.width]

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
            elif (x, y) in shown_path:
                marker = " * "
            else:
                marker = "   "

            east_wall = "|" if maze.has_wall(x, y, Wall.EAST) else " "
            row_cells.append(marker + east_wall)

            south_wall = "---+" if maze.has_wall(x, y, Wall.SOUTH) else "   +"
            row_bottom.append(south_wall)

        lines.append("".join(row_cells))
        lines.append("".join(row_bottom))

    return "\n".join(lines)


def run_demo(
    title: str,
    generator: MazeGenerator,
    perfect: bool,
    seed: int = 42,
) -> None:
    """Generate, solve, and print a single maze configuration."""
    maze = Maze(
        width=15,
        height=11,
        entry=(0, 0),
        exit=(14, 10),
        perfect=perfect,
        seed=seed,
    )
    generator.generate(maze)
    path = solve_bfs(maze)
    path_cells = get_path_cells(maze, path)

    print(f"\n=== {title} (perfect={perfect}, seed={maze.seed}) ===")
    print(f"Shortest path ({len(path)} steps): {path}")
    print(render_ascii(maze, path_cells))


def main() -> None:
    """Run demos for DFS and Aldous-Broder in both perfect and loop modes."""
    dfs_gen = MazeGenerator(DfsAlgorithm())
    # ab_gen = MazeGenerator(AldousBroderAlgorithm())

    run_demo("DFS Algorithm", dfs_gen, perfect=True, seed=42)
    # run_demo("DFS Algorithm (with loops)", dfs_gen, perfect=False, seed=42)
    # run_demo("Aldous-Broder Algorithm", ab_gen, perfect=True, seed=42)


if __name__ == "__main__":
    main()
