"""Write a maze to the output file, in the format the subject asks for."""

from mazegen import MazeGenerator


def maze_to_text(maze: MazeGenerator) -> str:
    """Format a maze as the content of the output file.

    The grid comes first, one hex digit per cell and one line per row.
    After an empty line come the entry, the exit and the shortest path.

    Args:
        maze: A generated and solved maze.

    Returns:
        The file content, with every line ending in a newline.
    """
    lines = ["".join(f"{cell:X}" for cell in row) for row in maze.grid]
    lines.append("")
    lines.append(f"{maze.entry[0]},{maze.entry[1]}")
    lines.append(f"{maze.exit[0]},{maze.exit[1]}")
    lines.append(maze.path)
    return "\n".join(lines) + "\n"


def write_output(file_name: str, maze: MazeGenerator) -> None:
    """Write a maze to a file, overwriting it if it already exists.

    Args:
        file_name: Path of the output file.
        maze: A generated and solved maze.

    Raises:
        OSError: If the file can't be written.
    """
    with open(file_name, "w", encoding="utf-8") as file:
        file.write(maze_to_text(maze))
