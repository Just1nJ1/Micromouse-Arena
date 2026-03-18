"""
Micromouse Competition Framework

A pluggable micromouse competition simulator with pygame visualization.
Supports running multiple solvers simultaneously for comparison.

Usage:
    from micromouse_competition import Simulator
    
    # Run interactive mode with solver selection panel
    sim = Simulator()
    sim.run()
    
    # Or benchmark a specific solver headlessly
    from micromouse_competition import benchmark_solver
    result = benchmark_solver('FloodFill', 'classic', runs=5)
"""

from .maze import (
    Maze, Wall, Direction,
    create_classic_maze, create_empty_maze, create_random_maze,
    DIR_DELTA, TURN_LEFT, TURN_RIGHT,
)
from .mouse import MouseState, SensorReading, MazeInfo
from .solvers import (
    MouseSolver, Action,
    IdleSolver, WallFollowerSolver, LeftWallFollowerSolver, FloodFillSolver,
)
from .simulator import Simulator, get_available_solvers, create_solver, benchmark_solver

__all__ = [
    # Maze
    'Maze', 'Wall', 'Direction',
    'create_classic_maze', 'create_empty_maze', 'create_random_maze',
    'DIR_DELTA', 'TURN_LEFT', 'TURN_RIGHT',
    # Mouse
    'MouseState', 'SensorReading', 'MazeInfo',
    # Solver API
    'MouseSolver', 'Action',
    'IdleSolver', 'WallFollowerSolver', 'LeftWallFollowerSolver', 'FloodFillSolver',
    # Simulator
    'Simulator', 'get_available_solvers', 'create_solver', 'benchmark_solver',
]
