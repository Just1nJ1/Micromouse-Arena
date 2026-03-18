"""
Mouse state and sensor data for micromouse competition.
"""

from dataclasses import dataclass, field
from typing import Optional
from maze import Direction, DIR_DELTA, TURN_LEFT, TURN_RIGHT, Maze


@dataclass
class SensorReading:
    """Wall sensor readings from mouse's perspective."""
    left: bool = False
    front: bool = False
    right: bool = False


@dataclass
class MouseState:
    """Current state of the micromouse."""
    row: int = 0
    col: int = 0
    direction: Direction = Direction.NORTH
    moves: int = 0
    turns: int = 0
    
    def move_forward(self, maze: Maze) -> bool:
        """Attempt to move forward. Returns True if successful."""
        if maze.has_wall(self.row, self.col, self.direction):
            return False
        
        dr, dc = DIR_DELTA[self.direction]
        new_row, new_col = self.row + dr, self.col + dc
        
        if maze.is_valid(new_row, new_col):
            self.row = new_row
            self.col = new_col
            self.moves += 1
            return True
        return False
    
    def turn_left(self):
        """Turn 90 degrees counter-clockwise."""
        self.direction = TURN_LEFT[self.direction]
        self.turns += 1
    
    def turn_right(self):
        """Turn 90 degrees clockwise."""
        self.direction = TURN_RIGHT[self.direction]
        self.turns += 1
    
    def sense(self, maze: Maze) -> SensorReading:
        """Get wall sensor readings from current position."""
        return SensorReading(
            left=maze.has_wall(self.row, self.col, TURN_LEFT[self.direction]),
            front=maze.has_wall(self.row, self.col, self.direction),
            right=maze.has_wall(self.row, self.col, TURN_RIGHT[self.direction])
        )
    
    def sense_and_discover(self, maze: Maze) -> SensorReading:
        """Sense walls and mark them as discovered."""
        reading = self.sense(maze)
        
        # Mark discovered
        if reading.left:
            maze.mark_discovered(self.row, self.col, TURN_LEFT[self.direction])
        if reading.front:
            maze.mark_discovered(self.row, self.col, self.direction)
        if reading.right:
            maze.mark_discovered(self.row, self.col, TURN_RIGHT[self.direction])
        
        return reading
    
    @property
    def position(self) -> tuple[int, int]:
        return (self.row, self.col)
    
    @property
    def is_at_goal(self) -> bool:
        # This will be checked against maze in simulator
        return False  # Placeholder, checked by simulator


@dataclass
class MazeInfo:
    """
    Information provided to solver each step.
    Contains sensor data and limited maze knowledge.
    """
    # Current position and orientation
    row: int
    col: int
    direction: Direction
    
    # Sensor readings (what mouse sees now)
    sensors: SensorReading
    
    # Known maze info (discovered walls only)
    known_walls: list[list]  # Will be Wall flags
    
    # Maze dimensions
    size: int = 16
    
    # Stats
    moves: int = 0
    turns: int = 0
    
    def has_known_wall(self, row: int, col: int, direction: Direction) -> Optional[bool]:
        """Check if we've discovered a wall. None if unknown."""
        if not (0 <= row < self.size and 0 <= col < self.size):
            return True
        
        from maze import Wall
        wall_map = self.known_walls[row][col]
        
        if direction == Direction.NORTH:
            if wall_map & Wall.NORTH:
                return True
            # Check if we know there's no wall (cell was fully explored)
            return None
        elif direction == Direction.EAST:
            if wall_map & Wall.EAST:
                return True
            return None
        elif direction == Direction.SOUTH:
            if wall_map & Wall.SOUTH:
                return True
            return None
        elif direction == Direction.WEST:
            if wall_map & Wall.WEST:
                return True
            return None
        return None
