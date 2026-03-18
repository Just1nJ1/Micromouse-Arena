"""
Flood-fill algorithm solver.
Uses BFS to compute distances and navigate to goal.
Has an exploration phase to discover the maze, then runs the optimal path.
"""

from typing import Optional, Set, Tuple, List
from collections import deque
from . import MouseSolver, Action
from maze import Direction, Wall


class FloodFillSolver(MouseSolver):
    """
    Flood-fill algorithm with exploration phase.
    
    Phase 1 (Exploration): Explores the maze to discover all reachable cells
    Phase 2 (Run): Uses discovered information to find and run the optimal path
    """
    
    def __init__(self):
        super().__init__("FloodFill", needs_exploration=True)
        self._init_state()
    
    def _init_state(self):
        self.map_size = 16
        self.known_walls: list[list[Wall]] = [[Wall.NONE] * self.map_size for _ in range(self.map_size)]
        self.visited: set[tuple[int, int]] = set()
        self.distances: list[list[int]] = [[999] * self.map_size for _ in range(self.map_size)]
        self.exploration_complete = False
        self.goal_cells = {(7, 7), (7, 8), (8, 7), (8, 8)}
        # For exploration: track unvisited accessible cells
        self.unvisited: Set[Tuple[int, int]] = set()
        # Track if this is a fresh start (new competition) vs run phase after exploration
        self._fresh_start = True
    
    def reset(self):
        """Reset solver state for a new maze run."""
        if self._fresh_start:
            # Full reset for new competition
            self._init_state()
        else:
            # Just reset for run phase after exploration - keep wall knowledge
            self.visited.clear()
            self.unvisited.clear()
            self._fresh_start = True
    
    def mark_exploration_done(self):
        """Mark that exploration is complete, prepare for run phase."""
        self._fresh_start = False
    
    def _dir_to_wall(self, direction: Direction) -> Wall:
        return {Direction.NORTH: Wall.NORTH, Direction.EAST: Wall.EAST,
                Direction.SOUTH: Wall.SOUTH, Direction.WEST: Wall.WEST}[direction]
    
    def _wall_to_dir(self, wall: Wall) -> Direction:
        return {Wall.NORTH: Direction.NORTH, Wall.EAST: Direction.EAST,
                Wall.SOUTH: Direction.SOUTH, Wall.WEST: Direction.WEST}[wall]
    
    def _update_known_walls(self, maze_info):
        """Update internal wall map from maze_info."""
        for r in range(self.map_size):
            for c in range(self.map_size):
                self.known_walls[r][c] = maze_info.known_walls[r][c]
    
    def _get_neighbors(self, r: int, c: int) -> List[Tuple[int, int, Direction]]:
        """Get accessible neighbors of a cell based on known walls."""
        neighbors = []
        for direction in [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]:
            wall = self._dir_to_wall(direction)
            if not (self.known_walls[r][c] & wall):
                dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                         Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[direction]
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                    neighbors.append((nr, nc, direction))
        return neighbors
    
    def _flood_fill(self):
        """Flood fill distances from goals."""
        self.distances = [[999] * self.map_size for _ in range(self.map_size)]
        queue = deque()
        
        for g in self.goal_cells:
            if 0 <= g[0] < self.map_size and 0 <= g[1] < self.map_size:
                self.distances[g[0]][g[1]] = 0
                queue.append(g)
        
        while queue:
            r, c = queue.popleft()
            d = self.distances[r][c]
            
            for nr, nc, _ in self._get_neighbors(r, c):
                if self.distances[nr][nc] > d + 1:
                    self.distances[nr][nc] = d + 1
                    queue.append((nr, nc))
    
    def _get_unvisited_accessible(self, row: int, col: int) -> Set[Tuple[int, int]]:
        """Find all unvisited cells that are accessible from current position."""
        accessible = set()
        queue = deque([(row, col)])
        seen = {(row, col)}
        
        while queue:
            r, c = queue.popleft()
            if (r, c) not in self.visited:
                accessible.add((r, c))
            
            for nr, nc, _ in self._get_neighbors(r, c):
                if (nr, nc) not in seen:
                    seen.add((nr, nc))
                    queue.append((nr, nc))
        
        return accessible
    
    def _find_nearest_unvisited(self, row: int, col: int) -> Optional[Tuple[int, int]]:
        """Find the nearest unvisited cell using BFS."""
        if not self.unvisited:
            return None
        
        # BFS from current position
        queue = deque([(row, col)])
        seen = {(row, col)}
        
        while queue:
            r, c = queue.popleft()
            
            if (r, c) in self.unvisited:
                return (r, c)
            
            for nr, nc, _ in self._get_neighbors(r, c):
                if (nr, nc) not in seen:
                    seen.add((nr, nc))
                    queue.append((nr, nc))
        
        return None
    
    def _get_action_to_target(self, maze_info, target: Tuple[int, int]) -> Action:
        """Get action to move towards target cell using flood fill."""
        self._flood_fill()
        
        r, c = maze_info.row, maze_info.col
        facing = maze_info.direction
        s = maze_info.sensors
        
        # Get available moves sorted by distance
        options = []
        
        # Forward
        if not s.front:
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[facing]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.MOVE_FORWARD))
        
        # Left turn (check if we can move left after turning)
        if not s.left:
            left_dir = {Direction.NORTH: Direction.WEST, Direction.WEST: Direction.SOUTH,
                       Direction.SOUTH: Direction.EAST, Direction.EAST: Direction.NORTH}[facing]
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[left_dir]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.TURN_LEFT))
        
        # Right turn
        if not s.right:
            right_dir = {Direction.NORTH: Direction.EAST, Direction.EAST: Direction.SOUTH,
                        Direction.SOUTH: Direction.WEST, Direction.WEST: Direction.NORTH}[facing]
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[right_dir]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.TURN_RIGHT))
        
        if not options:
            return Action.TURN_RIGHT  # Dead end, turn around
        
        # Sort by distance (lower is better)
        options.sort(key=lambda x: x[0])
        return options[0][1]
    
    def explore(self, maze_info) -> Action:
        """Exploration phase: discover the maze."""
        # Update known walls
        self._update_known_walls(maze_info)
        
        # Mark current as visited
        self.visited.add((maze_info.row, maze_info.col))
        
        # Update unvisited accessible cells
        self.unvisited = self._get_unvisited_accessible(maze_info.row, maze_info.col) - self.visited
        
        # Check if exploration is complete
        if not self.unvisited:
            self.exploration_complete = True
            return Action.IDLE
        
        # Find nearest unvisited cell and move towards it
        target = self._find_nearest_unvisited(maze_info.row, maze_info.col)
        if target:
            return self._get_action_to_target(maze_info, target)
        
        return Action.IDLE
    
    def is_exploration_complete(self) -> bool:
        return self.exploration_complete
    
    def next_move(self, maze_info) -> Action:
        """Run phase: follow the optimal path to goal."""
        # Update walls (in case we need to recalculate)
        self._update_known_walls(maze_info)
        
        # Check if at goal
        if (maze_info.row, maze_info.col) in self.goal_cells:
            return Action.IDLE
        
        # Recalculate path from current position
        self._flood_fill()
        
        r, c = maze_info.row, maze_info.col
        facing = maze_info.direction
        s = maze_info.sensors
        
        # Get available moves sorted by distance
        options = []
        
        # Forward
        if not s.front:
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[facing]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.MOVE_FORWARD))
        
        # Left
        if not s.left:
            left_dir = {Direction.NORTH: Direction.WEST, Direction.WEST: Direction.SOUTH,
                       Direction.SOUTH: Direction.EAST, Direction.EAST: Direction.NORTH}[facing]
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[left_dir]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.TURN_LEFT))
        
        # Right
        if not s.right:
            right_dir = {Direction.NORTH: Direction.EAST, Direction.EAST: Direction.SOUTH,
                        Direction.SOUTH: Direction.WEST, Direction.WEST: Direction.NORTH}[facing]
            dr, dc = {Direction.NORTH: (-1, 0), Direction.EAST: (0, 1),
                     Direction.SOUTH: (1, 0), Direction.WEST: (0, -1)}[right_dir]
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.map_size and 0 <= nc < self.map_size:
                options.append((self.distances[nr][nc], Action.TURN_RIGHT))
        
        if not options:
            return Action.TURN_RIGHT  # Dead end, turn around
        
        # Sort by distance (lower is better)
        options.sort(key=lambda x: x[0])
        return options[0][1]
