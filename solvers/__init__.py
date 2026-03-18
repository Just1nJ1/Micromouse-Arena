"""
Pluggable solver API for micromouse competition.

Implement your own solver by subclassing MouseSolver and overriding
next_move() and reset().

For solvers that need exploration (like FloodFill), set needs_exploration=True
and implement explore() for the exploration phase and next_move() for the run phase.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional


class Action(Enum):
    """Actions the mouse can take."""
    MOVE_FORWARD = "forward"
    TURN_LEFT = "left"
    TURN_RIGHT = "right"
    IDLE = "idle"


class MouseSolver(ABC):
    """
    Base class for micromouse solving algorithms.
    
    Subclass this and implement:
    - next_move(maze_info): Return the next Action during the run phase
    - reset(): Clear internal state for a new run
    
    For solvers that need exploration (like FloodFill):
    - Set needs_exploration = True
    - Implement explore(maze_info) for the exploration phase
    - Implement next_move(maze_info) for the run phase (after exploration)
    
    The solver receives:
    - Current position (row, col)
    - Current direction
    - Sensor readings (left, front, right walls)
    - Known/discovered walls
    
    The solver should track its own map of the maze and plan paths.
    """
    
    def __init__(self, name: str = "BaseSolver", needs_exploration: bool = False):
        self.name = name
        self.needs_exploration = needs_exploration
        self.stats = {
            'moves': 0,
            'turns': 0,
            'sensors_used': 0,
        }
    
    @abstractmethod
    def next_move(self, maze_info) -> Action:
        """
        Determine the next action to take during the run phase.
        
        For solvers with needs_exploration=True, this is called after
        exploration is complete. For solvers without exploration, this
        is the main solving method.
        
        Args:
            maze_info: Current sensor readings and known maze state
            (MazeInfo from mouse module)
            
        Returns:
            Action to perform
        """
        pass
    
    def explore(self, maze_info) -> Action:
        """
        Determine the next action during exploration phase.
        
        Override this method if needs_exploration=True.
        This method is called during the exploration phase to build
        the solver's internal map of the maze.
        
        Return Action.IDLE when exploration is complete.
        
        Args:
            maze_info: Current sensor readings and known maze state
            
        Returns:
            Action to perform during exploration
        """
        return Action.IDLE
    
    def is_exploration_complete(self) -> bool:
        """
        Check if exploration phase is complete.
        
        Override this to indicate when exploration is done.
        Only used if needs_exploration=True.
        
        Returns:
            True if exploration is complete, False to continue exploring
        """
        return True
    
    @abstractmethod
    def reset(self):
        """Reset solver state for a new maze run."""
        pass
    
    def on_wall_detected(self, row: int, col: int, direction):
        """Called when a wall is discovered. Override for custom handling."""
        pass
    
    def on_move(self, from_pos: tuple, to_pos: tuple):
        """Called after successful move. Override for custom handling."""
        pass
    
    def __repr__(self):
        return f"{self.__class__.__name__}({self.name!r})"


# Import all solvers for easy access
from .idle import IdleSolver
from .wall_follower import WallFollowerSolver
from .left_follower import LeftWallFollowerSolver
from .flood_fill import FloodFillSolver

__all__ = [
    'Action',
    'MouseSolver',
    'IdleSolver',
    'WallFollowerSolver',
    'LeftWallFollowerSolver',
    'FloodFillSolver',
]
