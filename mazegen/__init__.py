"""Reusable maze generator package for A-Maze-ing."""

from mazegen.algorithms import (
    AldousBroderAlgorithm,
    DfsAlgorithm,
    MazeAlgorithm,
)
from mazegen.generator import MazeGenerator
from mazegen.maze import Maze, Wall
from mazegen.solver import solve_bfs

__all__ = [
    "AldousBroderAlgorithm",
    "DfsAlgorithm",
    "Maze",
    "MazeAlgorithm",
    "MazeGenerator",
    "Wall",
    "solve_bfs",
]
