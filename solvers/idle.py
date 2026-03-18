"""
Idle solver - does nothing. Useful for testing.
"""

from . import MouseSolver, Action


class IdleSolver(MouseSolver):
    """Simple solver that does nothing (for testing)."""
    
    def __init__(self):
        super().__init__("Idle")
    
    def next_move(self, maze_info) -> Action:
        return Action.IDLE
    
    def reset(self):
        pass
