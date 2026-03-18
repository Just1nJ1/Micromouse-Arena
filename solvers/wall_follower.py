"""
Right-hand wall follower solver.
Classic algorithm: keep right hand on the wall.
"""

from . import MouseSolver, Action


class WallFollowerSolver(MouseSolver):
    """
    Classic right-hand wall follower.
    Keeps right wall touching, turns right when possible.
    """
    
    def __init__(self):
        super().__init__("RightWallFollower")
    
    def next_move(self, maze_info) -> Action:
        s = maze_info.sensors
        
        # Right-hand rule: prefer right, then forward, then left, then back
        if not s.right:
            return Action.TURN_RIGHT
        elif not s.front:
            return Action.MOVE_FORWARD
        elif not s.left:
            return Action.TURN_LEFT
        else:
            # Dead end, turn around (turn right twice = 180)
            return Action.TURN_RIGHT
    
    def reset(self):
        pass
