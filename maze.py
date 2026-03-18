"""
Maze data structure for micromouse competition.
Standard 16x16 maze with wall tracking.
"""

from typing import Tuple, Set, Optional
from enum import IntFlag, auto


class Direction(IntFlag):
    """Cardinal directions."""
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


# Direction vectors: (dr, dc) for N, E, S, W
DIR_DELTA = {
    Direction.NORTH: (-1, 0),
    Direction.EAST: (0, 1),
    Direction.SOUTH: (1, 0),
    Direction.WEST: (0, -1),
}

# Left turn mapping
TURN_LEFT = {
    Direction.NORTH: Direction.WEST,
    Direction.WEST: Direction.SOUTH,
    Direction.SOUTH: Direction.EAST,
    Direction.EAST: Direction.NORTH,
}

# Right turn mapping
TURN_RIGHT = {
    Direction.NORTH: Direction.EAST,
    Direction.EAST: Direction.SOUTH,
    Direction.SOUTH: Direction.WEST,
    Direction.WEST: Direction.NORTH,
}


class Wall(IntFlag):
    """Wall flags for a cell."""
    NONE = 0
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


class Maze:
    """
    Represents a 16x16 micromouse maze.
    
    Origin (0,0) is at top-left. Rows increase downward, cols increase rightward.
    Mouse starts at (0, 0) facing NORTH. Goal is center 4 cells.
    """
    
    SIZE = 16
    GOAL_CELLS = {(7, 7), (7, 8), (8, 7), (8, 8)}
    START = (0, 0)
    
    def __init__(self):
        self._walls: list[list[Wall]] = [[Wall.NONE] * self.SIZE for _ in range(self.SIZE)]
        self._known_walls: list[list[Wall]] = [[Wall.NONE] * self.SIZE for _ in range(self.SIZE)]
        self._has_boundary = False
    
    def set_wall(self, row: int, col: int, wall: Wall, discovered: bool = False):
        """Set a wall on a cell. Updates both sides of the wall."""
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return
        
        self._walls[row][col] |= wall
        
        # Set corresponding wall on adjacent cell
        if wall == Wall.NORTH and row > 0:
            self._walls[row - 1][col] |= Wall.SOUTH
        elif wall == Wall.SOUTH and row < self.SIZE - 1:
            self._walls[row + 1][col] |= Wall.NORTH
        elif wall == Wall.EAST and col < self.SIZE - 1:
            self._walls[row][col + 1] |= Wall.WEST
        elif wall == Wall.WEST and col > 0:
            self._walls[row][col - 1] |= Wall.EAST
        
        if discovered:
            self._known_walls[row][col] |= wall
            # Mirror known walls too
            if wall == Wall.NORTH and row > 0:
                self._known_walls[row - 1][col] |= Wall.SOUTH
            elif wall == Wall.SOUTH and row < self.SIZE - 1:
                self._known_walls[row + 1][col] |= Wall.NORTH
            elif wall == Wall.EAST and col < self.SIZE - 1:
                self._known_walls[row][col + 1] |= Wall.WEST
            elif wall == Wall.WEST and col > 0:
                self._known_walls[row][col - 1] |= Wall.EAST
    
    def has_wall(self, row: int, col: int, direction: Direction) -> bool:
        """Check if there's a wall in given direction from cell."""
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return True  # Out of bounds treated as wall
        
        if direction == Direction.NORTH:
            return bool(self._walls[row][col] & Wall.NORTH)
        elif direction == Direction.EAST:
            return bool(self._walls[row][col] & Wall.EAST)
        elif direction == Direction.SOUTH:
            return bool(self._walls[row][col] & Wall.SOUTH)
        elif direction == Direction.WEST:
            return bool(self._walls[row][col] & Wall.WEST)
        return False
    
    def mark_discovered(self, row: int, col: int, direction: Direction):
        """Mark wall as discovered (known to solver)."""
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return
        
        if direction == Direction.NORTH:
            self._known_walls[row][col] |= Wall.NORTH
            if row > 0:
                self._known_walls[row - 1][col] |= Wall.SOUTH
        elif direction == Direction.EAST:
            self._known_walls[row][col] |= Wall.EAST
            if col < self.SIZE - 1:
                self._known_walls[row][col + 1] |= Wall.WEST
        elif direction == Direction.SOUTH:
            self._known_walls[row][col] |= Wall.SOUTH
            if row < self.SIZE - 1:
                self._known_walls[row + 1][col] |= Wall.NORTH
        elif direction == Direction.WEST:
            self._known_walls[row][col] |= Wall.WEST
            if col > 0:
                self._known_walls[row][col - 1] |= Wall.EAST
    
    def is_discovered(self, row: int, col: int, direction: Direction) -> bool:
        """Check if wall has been discovered by solver."""
        if not (0 <= row < self.SIZE and 0 <= col < self.SIZE):
            return True
        
        if direction == Direction.NORTH:
            return bool(self._known_walls[row][col] & Wall.NORTH)
        elif direction == Direction.EAST:
            return bool(self._known_walls[row][col] & Wall.EAST)
        elif direction == Direction.SOUTH:
            return bool(self._known_walls[row][col] & Wall.SOUTH)
        elif direction == Direction.WEST:
            return bool(self._known_walls[row][col] & Wall.WEST)
        return False
    
    def is_goal(self, row: int, col: int) -> bool:
        """Check if cell is a goal cell."""
        return (row, col) in self.GOAL_CELLS
    
    def is_valid(self, row: int, col: int) -> bool:
        """Check if cell is within maze bounds."""
        return 0 <= row < self.SIZE and 0 <= col < self.SIZE
    
    def get_walls(self, row: int, col: int) -> Wall:
        """Get all walls at a cell."""
        if not self.is_valid(row, col):
            return Wall.NONE
        return self._walls[row][col]
    
    def get_known_walls(self, row: int, col: int) -> Wall:
        """Get known (discovered) walls at a cell."""
        if not self.is_valid(row, col):
            return Wall.NONE
        return self._known_walls[row][col]
    
    def load_from_string(self, maze_str: str):
        """
        Load maze from string representation.
        Format: Each cell is 2 lines, 2 cols per cell.
        Use '1' for wall, '0' for no wall.
        """
        lines = maze_str.strip().split('\n')
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                # Check for walls (simplified: use cell indices)
                pass  # Placeholder for custom format
    
    def create_boundary(self):
        """Add boundary walls around the maze."""
        if self._has_boundary:
            return
        for i in range(self.SIZE):
            self.set_wall(0, i, Wall.NORTH)
            self.set_wall(self.SIZE - 1, i, Wall.SOUTH)
            self.set_wall(i, 0, Wall.WEST)
            self.set_wall(i, self.SIZE - 1, Wall.EAST)
        self._has_boundary = True
    
    def clear(self):
        """Clear all walls."""
        self._walls = [[Wall.NONE] * self.SIZE for _ in range(self.SIZE)]
        self._known_walls = [[Wall.NONE] * self.SIZE for _ in range(self.SIZE)]
        self._has_boundary = False


def create_classic_maze() -> Maze:
    """Create a classic micromouse competition maze."""
    maze = Maze()
    maze.create_boundary()
    
    # Classic maze pattern (subset of typical competition maze)
    # Row 0
    maze.set_wall(0, 3, Wall.EAST)
    maze.set_wall(0, 7, Wall.EAST)
    maze.set_wall(0, 11, Wall.EAST)
    # Row 1
    maze.set_wall(1, 0, Wall.EAST)
    maze.set_wall(1, 1, Wall.EAST)
    maze.set_wall(1, 2, Wall.EAST)
    maze.set_wall(1, 4, Wall.EAST)
    maze.set_wall(1, 6, Wall.EAST)
    maze.set_wall(1, 8, Wall.EAST)
    maze.set_wall(1, 10, Wall.EAST)
    maze.set_wall(1, 12, Wall.EAST)
    maze.set_wall(1, 14, Wall.EAST)
    # Row 2
    maze.set_wall(2, 1, Wall.EAST)
    maze.set_wall(2, 5, Wall.EAST)
    maze.set_wall(2, 9, Wall.EAST)
    maze.set_wall(2, 13, Wall.EAST)
    # Row 3
    maze.set_wall(3, 0, Wall.EAST)
    maze.set_wall(3, 2, Wall.EAST)
    maze.set_wall(3, 4, Wall.EAST)
    maze.set_wall(3, 6, Wall.EAST)
    maze.set_wall(3, 8, Wall.EAST)
    maze.set_wall(3, 10, Wall.EAST)
    maze.set_wall(3, 12, Wall.EAST)
    maze.set_wall(3, 14, Wall.EAST)
    # Row 4
    maze.set_wall(4, 1, Wall.EAST)
    maze.set_wall(4, 5, Wall.EAST)
    maze.set_wall(4, 9, Wall.EAST)
    maze.set_wall(4, 13, Wall.EAST)
    # Row 5
    maze.set_wall(5, 0, Wall.EAST)
    maze.set_wall(5, 2, Wall.EAST)
    maze.set_wall(5, 4, Wall.EAST)
    maze.set_wall(5, 6, Wall.EAST)
    maze.set_wall(5, 8, Wall.EAST)
    maze.set_wall(5, 10, Wall.EAST)
    maze.set_wall(5, 12, Wall.EAST)
    maze.set_wall(5, 14, Wall.EAST)
    # Row 6
    maze.set_wall(6, 1, Wall.EAST)
    maze.set_wall(6, 5, Wall.EAST)
    maze.set_wall(6, 9, Wall.EAST)
    maze.set_wall(6, 13, Wall.EAST)
    # Row 7
    maze.set_wall(7, 0, Wall.EAST)
    maze.set_wall(7, 2, Wall.EAST)
    maze.set_wall(7, 4, Wall.EAST)
    maze.set_wall(7, 6, Wall.EAST)
    maze.set_wall(7, 8, Wall.EAST)
    maze.set_wall(7, 10, Wall.EAST)
    maze.set_wall(7, 12, Wall.EAST)
    maze.set_wall(7, 14, Wall.EAST)
    # Row 8
    maze.set_wall(8, 1, Wall.EAST)
    maze.set_wall(8, 5, Wall.EAST)
    maze.set_wall(8, 9, Wall.EAST)
    maze.set_wall(8, 13, Wall.EAST)
    # Row 9
    maze.set_wall(9, 0, Wall.EAST)
    maze.set_wall(9, 2, Wall.EAST)
    maze.set_wall(9, 4, Wall.EAST)
    maze.set_wall(9, 6, Wall.EAST)
    maze.set_wall(9, 8, Wall.EAST)
    maze.set_wall(9, 10, Wall.EAST)
    maze.set_wall(9, 12, Wall.EAST)
    maze.set_wall(9, 14, Wall.EAST)
    # Row 10
    maze.set_wall(10, 1, Wall.EAST)
    maze.set_wall(10, 5, Wall.EAST)
    maze.set_wall(10, 9, Wall.EAST)
    maze.set_wall(10, 13, Wall.EAST)
    # Row 11
    maze.set_wall(11, 0, Wall.EAST)
    maze.set_wall(11, 2, Wall.EAST)
    maze.set_wall(11, 4, Wall.EAST)
    maze.set_wall(11, 6, Wall.EAST)
    maze.set_wall(11, 8, Wall.EAST)
    maze.set_wall(11, 10, Wall.EAST)
    maze.set_wall(11, 12, Wall.EAST)
    maze.set_wall(11, 14, Wall.EAST)
    # Row 12
    maze.set_wall(12, 1, Wall.EAST)
    maze.set_wall(12, 5, Wall.EAST)
    maze.set_wall(12, 9, Wall.EAST)
    maze.set_wall(12, 13, Wall.EAST)
    # Row 13
    maze.set_wall(13, 0, Wall.EAST)
    maze.set_wall(13, 2, Wall.EAST)
    maze.set_wall(13, 4, Wall.EAST)
    maze.set_wall(13, 6, Wall.EAST)
    maze.set_wall(13, 8, Wall.EAST)
    maze.set_wall(13, 10, Wall.EAST)
    maze.set_wall(13, 12, Wall.EAST)
    maze.set_wall(13, 14, Wall.EAST)
    # Row 14
    maze.set_wall(14, 1, Wall.EAST)
    maze.set_wall(14, 5, Wall.EAST)
    maze.set_wall(14, 9, Wall.EAST)
    maze.set_wall(14, 13, Wall.EAST)
    
    # Add some horizontal walls for complexity
    for c in range(0, 16, 2):
        if c != 7 and c != 8:
            maze.set_wall(7, c, Wall.SOUTH)
            maze.set_wall(8, c, Wall.NORTH)
    
    for c in range(1, 15, 2):
        maze.set_wall(6, c, Wall.SOUTH)
        maze.set_wall(9, c, Wall.NORTH)
    
    return maze


def create_empty_maze() -> Maze:
    """Create an empty maze with only boundary walls."""
    maze = Maze()
    maze.create_boundary()
    return maze


def create_random_maze(seed: Optional[int] = None) -> Maze:
    """Create a random maze using recursive backtracking."""
    import random
    if seed is not None:
        random.seed(seed)
    
    maze = Maze()
    maze.create_boundary()
    
    # Generate random internal walls (simplified approach)
    for r in range(maze.SIZE):
        for c in range(maze.SIZE):
            if random.random() < 0.3:
                if c < maze.SIZE - 1 and random.random() < 0.5:
                    maze.set_wall(r, c, Wall.EAST)
            if random.random() < 0.3:
                if r < maze.SIZE - 1 and random.random() < 0.5:
                    maze.set_wall(r, c, Wall.SOUTH)
    
    return maze
