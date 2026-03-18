# Micromouse Competition Framework

A pluggable micromouse competition simulator with pygame visualization.
**Run multiple solvers simultaneously to compare algorithms side-by-side!**

## Overview

- **16x16 maze** with standard micromouse rules
- **Multi-solver comparison** - run multiple algorithms at once
- **Settings panel** - select which solvers to run before starting
- **Pluggable solver API** - implement any algorithm
- **Pygame visualization** - watch solvers navigate in real-time
- **Benchmarking** - compare algorithms headlessly

## Quick Start

```bash
# Run interactive mode with solver selection panel
python main.py

# Different mazes
python main.py --maze empty
python main.py --maze random

# Headless benchmark mode
python main.py --benchmark --solver FloodFill --runs 10
```

## Using the Interface

1. **Settings Panel** - On startup, select which solvers to run using checkboxes
2. **Start Button** - Click "Start" to begin the competition
3. **Watch** - All selected solvers run simultaneously on the same maze
4. **Compare** - Stats panel shows moves, turns, and goal status for each solver

## Controls (when running)

| Key | Action |
|-----|--------|
| SPACE | Pause/Resume |
| S | Step (when paused) |
| R | Reset & Return to Settings |
| ESC | Quit |

## Creating Custom Solvers

Implement `MouseSolver` to create your own algorithm:

```python
from micromouse_competition import MouseSolver, Action, MazeInfo

class MySolver(MouseSolver):
    def __init__(self):
        super().__init__("MyAlgorithm")
        # Initialize your state here
    
    def reset(self):
        # Clear state for new run
        pass
    
    def next_move(self, maze_info: MazeInfo) -> Action:
        # maze_info.row, maze_info.col - current position
        # maze_info.direction - current facing (NORTH/EAST/SOUTH/WEST)
        # maze_info.sensors - SensorReading(left, front, right) booleans
        # maze_info.known_walls[r][c] - discovered walls for each cell
        
        # Return one of:
        #   Action.MOVE_FORWARD
        #   Action.TURN_LEFT
        #   Action.TURN_RIGHT
        #   Action.IDLE
        
        if not maze_info.sensors.front:
            return Action.MOVE_FORWARD
        elif not maze_info.sensors.left:
            return Action.TURN_LEFT
        else:
            return Action.TURN_RIGHT
```

Add your solver to the simulator by editing `Simulator.SOLVER_CLASSES` in `simulator.py`.

## Solver Examples Included

- **RightWallFollower** - Classic right-hand rule
- **LeftWallFollower** - Left-hand rule  
- **FloodFill** - Builds map + flood-fill distances to goal
- **Idle** - Does nothing (for testing)

## Architecture

```
micromouse_competition/
├── maze.py        # Maze data structure (16x16, walls, goals)
├── mouse.py       # Mouse state + sensors + MazeInfo
├── solvers/       # Solver implementations (one per file)
│   ├── __init__.py      # MouseSolver base class + exports
│   ├── idle.py          # IdleSolver
│   ├── wall_follower.py # WallFollowerSolver (right-hand rule)
│   ├── left_follower.py # LeftWallFollowerSolver
│   └── flood_fill.py    # FloodFillSolver
├── visualizer.py  # Pygame rendering + settings panel
├── simulator.py   # Game loop + multi-solver control
├── main.py        # CLI entry point
└── __init__.py    # Public API exports
```

## API Reference

### MouseSolver (abstract base)

```python
class MouseSolver(ABC):
    name: str                    # Solver display name
    
    @abstractmethod
    def next_move(maze_info: MazeInfo) -> Action
    @abstractmethod  
    def reset()
```

### MazeInfo (passed to solver each step)

```python
@dataclass
class MazeInfo:
    row: int
    col: int
    direction: Direction
    sensors: SensorReading       # left, front, right booleans
    known_walls: list[list[Wall]]  # Discovered walls
    size: int = 16
    moves: int
    turns: int
```

### Action enum

```python
class Action(Enum):
    MOVE_FORWARD
    TURN_LEFT
    TURN_RIGHT
    IDLE
```

## Headless Benchmarking

```python
from micromouse_competition import benchmark_solver

result = benchmark_solver('FloodFill', 'classic', runs=10)
print(f"Avg moves: {result['avg_moves']}")
print(f"Avg turns: {result['avg_turns']}")
print(f"Time: {result['avg_time_ms']}ms")
```
