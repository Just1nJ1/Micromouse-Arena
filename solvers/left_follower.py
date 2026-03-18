"""
Left-hand wall follower solver.
"""

from . import MouseSolver, Action


class LeftWallFollowerSolver(MouseSolver):
    """Left-hand wall follower."""
    
    def __init__(self):
        super().__init__("LeftWallFollower")
    
    def next_move(self, maze_info) -> Action:
        s = maze_info.sensors
        
        if not s.left:
            return Action.TURN_LEFT
        elif not s.front:
            return Action.MOVE_FORWARD
        elif not s.right:
            return Action.TURN_RIGHT
        else:
            return Action.TURN_RIGHT  # Turn around
    
    def reset(self):
        pass
