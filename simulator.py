"""
Simulator that runs the micromouse competition.
Manages the game loop, mouse movement, and solver interaction.
Supports multiple solvers running simultaneously for comparison.
"""

import time
from typing import Type, List, Optional, Dict
from maze import Maze, Direction, create_classic_maze, create_empty_maze, create_random_maze
from mouse import MouseState, MazeInfo
from solvers import MouseSolver, Action, IdleSolver, WallFollowerSolver, LeftWallFollowerSolver, FloodFillSolver
from visualizer import Visualizer, SolverInstance


class Simulator:
    """
    Runs the micromouse simulation with multiple solvers.
    
    Manages:
    - Maze state
    - Multiple solver/mouse pairs
    - Visualization
    - Two-phase competition: exploration phase first, then run phase for all
    """
    
    # Available solver classes
    SOLVER_CLASSES = {
        'RightWallFollower': WallFollowerSolver,
        'LeftWallFollower': LeftWallFollowerSolver,
        'FloodFill': FloodFillSolver,
        'Idle': IdleSolver,
    }
    
    def __init__(self, maze: Optional[Maze] = None, fps: int = 30):
        self.maze = maze or create_random_maze()
        self.fps = fps
        
        self.visualizer = Visualizer(self.maze)
        self.visualizer.set_available_solvers(self.SOLVER_CLASSES)
        
        # Callbacks
        self.visualizer.on_reset = self.reset
        self.visualizer.on_start = self.start_selected_solvers
        
        # Solver instances (SolverInstance objects from visualizer)
        self.solver_instances: List[SolverInstance] = []
        
        # Timer state
        self.session_start_time = 0
        self.accumulated_time = 0
        self.was_paused = False
        
        # Competition phase tracking
        self.in_exploration_phase = False  # True when any solver is exploring
        self.run_phase_started = False  # True when run phase begins for all
    
    def create_solver_instance(self, solver_class: Type[MouseSolver], index: int) -> SolverInstance:
        """Create a new solver instance with its own mouse."""
        solver = solver_class()
        mouse = MouseState(row=0, col=0, direction=Direction.NORTH)
        instance = self.visualizer.add_solver(solver, mouse, index)
        
        # Initialize exploration state for solvers that need it
        if solver.needs_exploration:
            instance.is_exploring = True
            instance.exploration_complete = False
        
        return instance
    
    def start_selected_solvers(self):
        """Initialize solvers based on user selection."""
        self.visualizer.clear_solvers()
        self.solver_instances.clear()
        
        selected = self.visualizer.get_selected_solvers()
        for i, name in enumerate(selected):
            solver_class = self.SOLVER_CLASSES.get(name)
            if solver_class:
                instance = self.create_solver_instance(solver_class, i)
                self.solver_instances.append(instance)
        
        # Check if any solver needs exploration
        self.in_exploration_phase = any(
            inst.solver.needs_exploration for inst in self.solver_instances
        )
        self.run_phase_started = False
        self.visualizer.in_exploration_phase = self.in_exploration_phase
        
        # Initialize timer
        self.session_start_time = time.time() * 1000
        self.accumulated_time = 0
        self.was_paused = False
        
        if self.in_exploration_phase:
            print("Starting exploration phase...")
    
    def reset(self):
        """Reset all solvers and regenerate maze with random walls."""
        self.visualizer.clear_solvers()
        self.solver_instances.clear()
        self.visualizer.elapsed_time_ms = 0
        
        # Regenerate maze with random walls
        self.maze = create_random_maze()
        self.visualizer.maze = self.maze
        
        # Reset phase tracking
        self.in_exploration_phase = False
        self.run_phase_started = False
        self.visualizer.in_exploration_phase = False
    
    def build_maze_info(self, instance: SolverInstance) -> MazeInfo:
        """Build MazeInfo for a specific solver."""
        mouse = instance.mouse
        reading = mouse.sense_and_discover(self.maze)
        
        known_walls = [[self.maze.get_known_walls(r, c) for c in range(self.maze.SIZE)] 
                       for r in range(self.maze.SIZE)]
        
        return MazeInfo(
            row=mouse.row,
            col=mouse.col,
            direction=mouse.direction,
            sensors=reading,
            known_walls=known_walls,
            size=self.maze.SIZE,
            moves=mouse.moves,
            turns=mouse.turns,
        )
    
    def _get_elapsed_time_ms(self, now_ms: float, is_paused: bool) -> int:
        """Get elapsed time in ms, accounting for pause state."""
        if is_paused:
            return int(self.accumulated_time)
        return int(self.accumulated_time + (now_ms - self.session_start_time))
    
    def step_instance(self, instance: SolverInstance) -> bool:
        """
        Execute one step for a single solver instance.
        Returns True if the solver is still running.
        """
        if instance.goal_reached:
            return False
        
        maze_info = self.build_maze_info(instance)
        
        # During exploration phase, only exploring solvers run
        if self.in_exploration_phase and not self.run_phase_started:
            if instance.solver.needs_exploration and instance.is_exploring:
                # Exploration phase for this solver
                try:
                    action = instance.solver.explore(maze_info)
                except Exception as e:
                    print(f"Solver {instance.solver.name} exploration error: {e}")
                    action = Action.IDLE
                
                # Execute action during exploration
                if action == Action.MOVE_FORWARD:
                    if instance.mouse.move_forward(self.maze):
                        instance.visited_cells.add((instance.mouse.row, instance.mouse.col))
                elif action == Action.TURN_LEFT:
                    instance.mouse.turn_left()
                elif action == Action.TURN_RIGHT:
                    instance.mouse.turn_right()
                
                # Check if this solver's exploration is complete
                if instance.solver.is_exploration_complete() or action == Action.IDLE:
                    instance.is_exploring = False
                    instance.exploration_complete = True
                    print(f"{instance.solver.name} finished exploration")
                
                return True
            else:
                # Non-exploring solver waits during exploration phase
                return True
        
        # Run phase - all solvers run
        try:
            action = instance.solver.next_move(maze_info)
        except Exception as e:
            print(f"Solver {instance.solver.name} error: {e}")
            action = Action.IDLE
        
        # Execute action
        if action == Action.MOVE_FORWARD:
            if instance.mouse.move_forward(self.maze):
                instance.visited_cells.add((instance.mouse.row, instance.mouse.col))
        elif action == Action.TURN_LEFT:
            instance.mouse.turn_left()
        elif action == Action.TURN_RIGHT:
            instance.mouse.turn_right()
        
        # Check goal
        if self.maze.is_goal(instance.mouse.row, instance.mouse.col):
            instance.goal_reached = True
            instance.time_ms = self._get_elapsed_time_ms(time.time() * 1000, False)
            # Assign rank
            self.visualizer.assign_rank(instance)
            print(f"#{instance.rank} {instance.solver.name} reached goal! "
                  f"Moves: {instance.mouse.moves}, Turns: {instance.mouse.turns}, "
                  f"Time: {instance.time_ms}ms")
        
        return not instance.goal_reached
    
    def _check_exploration_complete(self) -> bool:
        """Check if all exploring solvers have finished exploration."""
        for instance in self.solver_instances:
            if instance.solver.needs_exploration and instance.is_exploring:
                return False
        return True
    
    def _start_run_phase(self):
        """Start the run phase for all solvers."""
        print("Exploration complete! Starting run phase for all solvers...")
        self.in_exploration_phase = False
        self.run_phase_started = True
        self.visualizer.in_exploration_phase = False
        
        # Reset all mice to start position for fair run
        for instance in self.solver_instances:
            instance.mouse.row = 0
            instance.mouse.col = 0
            instance.mouse.direction = Direction.NORTH
            instance.mouse.moves = 0
            instance.mouse.turns = 0
            instance.visited_cells.clear()
            
            # For solvers that explored, mark exploration done to preserve knowledge
            if instance.solver.needs_exploration and hasattr(instance.solver, 'mark_exploration_done'):
                instance.solver.mark_exploration_done()
            instance.solver.reset()
    
    def run(self):
        """Run the main simulation loop with visualization."""
        while self.visualizer.running:
            now_ms = time.time() * 1000
            is_paused = self.visualizer.paused
            
            # Handle pause/resume transitions for timer
            if not self.visualizer.in_settings_mode:
                if self.was_paused and not is_paused:
                    self.session_start_time = now_ms
                elif not self.was_paused and is_paused:
                    self.accumulated_time += (now_ms - self.session_start_time)
                
                self.was_paused = is_paused
                
                # Update timer display
                if not is_paused:
                    self.visualizer.elapsed_time_ms = self._get_elapsed_time_ms(now_ms, is_paused)
            
            # Handle events
            self.visualizer.handle_events()
            
            # Run simulation steps if not paused and not in settings
            if not self.visualizer.in_settings_mode:
                if not self.visualizer.paused or self.visualizer.step_mode:
                    if self.visualizer.step_mode:
                        self.visualizer.step_mode = False
                    
                    # Check if exploration phase just completed
                    if self.in_exploration_phase and not self.run_phase_started:
                        if self._check_exploration_complete():
                            self._start_run_phase()
                    
                    # Step all active solvers
                    for instance in self.solver_instances:
                        if not instance.goal_reached:
                            self.step_instance(instance)
            
            self.visualizer.render()
            self.visualizer.tick(self.fps)
        
        self.visualizer.close()


def get_available_solvers() -> Dict[str, Type[MouseSolver]]:
    """Return dict of available solver classes."""
    return Simulator.SOLVER_CLASSES.copy()


def create_solver(name: str) -> MouseSolver:
    """Create a solver by name."""
    solvers = Simulator.SOLVER_CLASSES
    # Try exact match first, then case-insensitive
    cls = solvers.get(name)
    if not cls:
        for key, val in solvers.items():
            if key.lower() == name.lower():
                cls = val
                break
    if cls:
        return cls()
    raise ValueError(f"Unknown solver: {name}")


def benchmark_solver(solver_name: str, maze_type: str = 'classic', 
                     runs: int = 5) -> dict:
    """Benchmark a solver on a maze type."""
    if maze_type == 'classic':
        maze = create_classic_maze()
    elif maze_type == 'empty':
        maze = create_empty_maze()
    elif maze_type == 'random':
        maze = create_random_maze()
    else:
        maze = create_classic_maze()
    
    solver_class = create_solver(solver_name).__class__
    results = []
    
    for _ in range(runs):
        solver = solver_class()
        mouse = MouseState(row=0, col=0, direction=Direction.NORTH)
        goal_reached = False
        start_time = time.time() * 1000
        
        steps = 0
        max_steps = 10000
        while steps < max_steps and not goal_reached:
            # Sense
            reading = mouse.sense_and_discover(maze)
            known_walls = [[maze.get_known_walls(r, c) for c in range(maze.SIZE)] 
                          for r in range(maze.SIZE)]
            
            maze_info = MazeInfo(
                row=mouse.row, col=mouse.col, direction=mouse.direction,
                sensors=reading, known_walls=known_walls, size=maze.SIZE,
                moves=mouse.moves, turns=mouse.turns
            )
            
            # Get action
            action = solver.next_move(maze_info)
            
            # Execute
            if action == Action.MOVE_FORWARD:
                mouse.move_forward(maze)
            elif action == Action.TURN_LEFT:
                mouse.turn_left()
            elif action == Action.TURN_RIGHT:
                mouse.turn_right()
            
            # Check goal
            if maze.is_goal(mouse.row, mouse.col):
                goal_reached = True
            
            steps += 1
        
        elapsed = int(time.time() * 1000 - start_time)
        results.append({
            'moves': mouse.moves,
            'turns': mouse.turns,
            'time_ms': elapsed,
            'success': goal_reached
        })
        solver.reset()
    
    successes = [r for r in results if r['success']]
    avg_moves = sum(r['moves'] for r in successes) / len(successes) if successes else 0
    avg_turns = sum(r['turns'] for r in successes) / len(successes) if successes else 0
    avg_time = sum(r['time_ms'] for r in successes) / len(successes) if successes else 0
    
    return {
        'solver': solver_name,
        'maze': maze_type,
        'runs': runs,
        'avg_moves': avg_moves,
        'avg_turns': avg_turns,
        'avg_time_ms': avg_time,
        'success_rate': len(successes) / len(results) if results else 0,
    }
