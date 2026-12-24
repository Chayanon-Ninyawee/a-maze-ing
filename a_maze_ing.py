"""A-Maze-ing: build a maze from a config file, save it and display it.

Usage: python3 a_maze_ing.py config.txt
"""

import sys

from amazeing.config import ConfigError, load_config
from amazeing.output import write_output
from amazeing.renderer import MazeRenderer
from amazeing.maze_state import MazeState, RecordingMaze
from mazegen import (AldousBroderAlgorithm, DfsAlgorithm, MazeAlgorithm,
                     MazeGenerator)
from mlxpy import MlxError

ALGORITHMS: dict[str, type[MazeAlgorithm]] = {
    "dfs": DfsAlgorithm,
    "aldous-broder": AldousBroderAlgorithm,
}


def build(maze: MazeState, output_file: str,
          seed: int | None = None) -> None:
    """Generate a new maze, solve it and write it to the output file.

    Args:
        maze: The maze to rebuild, modified in place.
        output_file: Path of the output file.
        seed: Seed for the new maze. If None, the current seed is reused.

    Raises:
        OSError: If the output file can't be written.
    """
    maze.generate(seed)
    maze.solve()
    write_output(output_file, maze)
    print(f"Maze written to '{output_file}' (seed {maze.seed})")


def main(argv: list[str]) -> int:
    """Run the program and return the exit code."""
    if len(argv) != 2:
        print(f"Usage: python3 {argv[0]} <config_file>", file=sys.stderr)
        return 1
    try:
        config = load_config(argv[1])
        maze = MazeState(
            RecordingMaze(config.width, config.height, config.entry,
                          config.exit, config.perfect, config.seed),
            MazeGenerator(ALGORITHMS[config.algorithm]()),
            config.algorithm)
    except (ConfigError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    try:
        build(maze, config.output_file)
    except OSError as error:
        print(f"Error: can't write '{config.output_file}': "
              f"{error.strerror}", file=sys.stderr)
        return 1

    def regenerate() -> None:
        """Called by the renderer to build a new maze with the next seed."""
        build(maze, config.output_file, maze.seed + 1)

    try:
        MazeRenderer(maze, regenerate).run()
    except MlxError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
