"""
Pygame visualizer for micromouse competition arena.
Supports multiple solvers running simultaneously for comparison.
"""

import pygame
from typing import Optional, Set, Tuple, List, Callable, Dict
from maze import Maze, Direction, Wall, DIR_DELTA
from mouse import MouseState, SensorReading
from solvers import MouseSolver, Action


# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (200, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 100, 200)
YELLOW = (255, 200, 0)
ORANGE = (255, 140, 0)
CYAN = (0, 200, 200)
PURPLE = (150, 0, 150)
PINK = (255, 150, 200)

# Mouse colors for different solvers
MOUSE_COLORS = [BLUE, RED, GREEN, ORANGE, CYAN, PURPLE, PINK, YELLOW]

# Goal cell color
GOAL_COLOR = (255, 255, 150)


class SolverInstance:
    """Data for a single solver instance."""
    def __init__(self, solver: MouseSolver, mouse: MouseState, color: Tuple[int, int, int], index: int):
        self.solver = solver
        self.mouse = mouse
        self.color = color
        self.index = index
        self.visited_cells: Set[Tuple[int, int]] = set()
        self.goal_reached = False
        self.time_ms = 0
        self.enabled = True
        self.rank = 0  # 0 means not ranked yet, 1 = 1st place, etc.
        # Exploration phase tracking
        self.is_exploring = False  # True during exploration phase
        self.exploration_complete = False  # True when exploration is done


class Visualizer:
    """
    Pygame-based visualizer for the micromouse arena.
    Supports multiple solvers running simultaneously.
    """
    
    def __init__(self, maze: Maze, cell_size: int = 40):
        pygame.init()
        
        self.maze = maze
        self.cell_size = cell_size
        
        # Calculate window size - match maze height exactly
        self.maze_width = maze.SIZE * cell_size
        self.maze_height = maze.SIZE * cell_size
        self.panel_width = 280
        self.width = self.maze_width + self.panel_width + 20
        self.height = self.maze_height + 20  # Just maze + small margins
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Micromouse Competition")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        self.large_font = pygame.font.Font(None, 32)
        self.tiny_font = pygame.font.Font(None, 14)
        
        # Multi-solver support
        self.solvers: List[SolverInstance] = []
        
        # Available solver classes for selection
        self.available_solvers: Dict[str, type] = {}
        self.selected_solvers: Set[str] = set()  # Solver names that are selected
        
        # State
        self.running = True
        self.paused = True  # Start paused for setup
        self.step_mode = False
        self.in_settings_mode = True  # Start in settings mode
        
        # Ranking tracker
        self.next_rank = 1  # Next rank to assign
        
        # Callbacks
        self.on_reset: Optional[Callable[[], None]] = None
        self.on_start: Optional[Callable[[], None]] = None
        
        # Timer display (set by simulator)
        self.elapsed_time_ms = 0
        
        # Phase display (set by simulator)
        self.in_exploration_phase = False
        
        # Checkbox positions for settings
        self.checkbox_rects: Dict[str, pygame.Rect] = {}
    
    def set_available_solvers(self, solvers: Dict[str, type]):
        """Set available solver classes."""
        self.available_solvers = solvers
        # Default: select all
        self.selected_solvers = set(solvers.keys())
    
    def add_solver(self, solver: MouseSolver, mouse: MouseState, index: int):
        """Add a solver instance to visualize."""
        color = MOUSE_COLORS[index % len(MOUSE_COLORS)]
        instance = SolverInstance(solver, mouse, color, index)
        self.solvers.append(instance)
        return instance
    
    def clear_solvers(self):
        """Clear all solver instances."""
        self.solvers.clear()
        self.next_rank = 1  # Reset ranking
    
    def assign_rank(self, instance: SolverInstance):
        """Assign a rank to a solver when it completes."""
        if instance.rank == 0:  # Not yet ranked
            instance.rank = self.next_rank
            self.next_rank += 1
    
    def get_selected_solvers(self) -> List[str]:
        """Get list of selected solver names."""
        return list(self.selected_solvers)
    
    def draw_maze(self):
        """Draw the maze grid and walls."""
        offset_x, offset_y = 10, 10
        
        # Draw goal cells
        for gr, gc in Maze.GOAL_CELLS:
            rect = pygame.Rect(
                offset_x + gc * self.cell_size,
                offset_y + gr * self.cell_size,
                self.cell_size, self.cell_size
            )
            pygame.draw.rect(self.screen, GOAL_COLOR, rect)
        
        # Draw visited cells for each solver (lighter version of their color)
        for instance in self.solvers:
            if not instance.enabled:
                continue
            light_color = tuple(min(255, c + 100) for c in instance.color)
            for r, c in instance.visited_cells:
                rect = pygame.Rect(
                    offset_x + c * self.cell_size + 4,
                    offset_y + r * self.cell_size + 4,
                    self.cell_size - 8, self.cell_size - 8
                )
                pygame.draw.rect(self.screen, light_color, rect, border_radius=4)
        
        # Draw grid lines
        for i in range(self.maze.SIZE + 1):
            # Vertical lines
            x = offset_x + i * self.cell_size
            pygame.draw.line(self.screen, GRAY, (x, offset_y), (x, offset_y + self.maze_height))
            # Horizontal lines
            y = offset_y + i * self.cell_size
            pygame.draw.line(self.screen, GRAY, (offset_x, y), (offset_x + self.maze_width, y))
        
        # Draw walls
        wall_thickness = 4
        for r in range(self.maze.SIZE):
            for c in range(self.maze.SIZE):
                x = offset_x + c * self.cell_size
                y = offset_y + r * self.cell_size
                
                walls = self.maze.get_walls(r, c)
                
                if walls & Wall.NORTH:
                    pygame.draw.line(self.screen, BLACK, 
                        (x, y), (x + self.cell_size, y), wall_thickness)
                if walls & Wall.SOUTH:
                    pygame.draw.line(self.screen, BLACK,
                        (x, y + self.cell_size), (x + self.cell_size, y + self.cell_size), wall_thickness)
                if walls & Wall.EAST:
                    pygame.draw.line(self.screen, BLACK,
                        (x + self.cell_size, y), (x + self.cell_size, y + self.cell_size), wall_thickness)
                if walls & Wall.WEST:
                    pygame.draw.line(self.screen, BLACK,
                        (x, y), (x, y + self.cell_size), wall_thickness)
    
    def draw_mice(self):
        """Draw all mice on the maze."""
        offset_x, offset_y = 10, 10
        
        for instance in self.solvers:
            if not instance.enabled:
                continue
            
            mouse = instance.mouse
            r, c = mouse.row, mouse.col
            
            center_x = offset_x + c * self.cell_size + self.cell_size // 2
            center_y = offset_y + r * self.cell_size + self.cell_size // 2
            
            # Mouse body
            body_radius = self.cell_size // 3
            pygame.draw.circle(self.screen, instance.color, (center_x, center_y), body_radius)
            pygame.draw.circle(self.screen, BLACK, (center_x, center_y), body_radius, 2)
            
            # Direction indicator
            dr, dc = DIR_DELTA[mouse.direction]
            arrow_length = self.cell_size // 4
            end_x = center_x + dc * arrow_length
            end_y = center_y + dr * arrow_length
            pygame.draw.line(self.screen, WHITE, (center_x, center_y), (end_x, end_y), 3)
            pygame.draw.circle(self.screen, WHITE, (end_x, end_y), 3)
    
    def draw_settings_panel(self):
        """Draw the settings panel for solver selection."""
        panel_x = self.maze_width + 30
        panel_y = 10
        
        # Background
        pygame.draw.rect(self.screen, (240, 240, 240),
            (panel_x - 10, panel_y - 10, self.panel_width - 10, 400), border_radius=5)
        
        y = panel_y
        
        # Title
        title = self.large_font.render("Settings", True, BLACK)
        self.screen.blit(title, (panel_x, y))
        y += 35
        
        # Instructions
        instr = self.small_font.render("Select solvers to run:", True, DARK_GRAY)
        self.screen.blit(instr, (panel_x, y))
        y += 25
        
        # Solver checkboxes
        self.checkbox_rects.clear()
        for name in self.available_solvers:
            is_selected = name in self.selected_solvers
            
            # Checkbox
            checkbox_rect = pygame.Rect(panel_x, y + 2, 16, 16)
            self.checkbox_rects[name] = checkbox_rect
            
            if is_selected:
                pygame.draw.rect(self.screen, GREEN, checkbox_rect)
                pygame.draw.rect(self.screen, BLACK, checkbox_rect, 1)
                # Checkmark
                pygame.draw.line(self.screen, WHITE, 
                    (panel_x + 3, y + 8), (panel_x + 6, y + 12), 2)
                pygame.draw.line(self.screen, WHITE,
                    (panel_x + 6, y + 12), (panel_x + 13, y + 5), 2)
            else:
                pygame.draw.rect(self.screen, WHITE, checkbox_rect)
                pygame.draw.rect(self.screen, BLACK, checkbox_rect, 1)
            
            # Label
            label = self.font.render(name, True, BLACK)
            self.screen.blit(label, (panel_x + 22, y))
            y += 25
        
        # Start button
        y += 20
        button_rect = pygame.Rect(panel_x, y, 120, 35)
        pygame.draw.rect(self.screen, GREEN if self.selected_solvers else GRAY, button_rect, border_radius=5)
        pygame.draw.rect(self.screen, BLACK, button_rect, 2, border_radius=5)
        
        start_text = self.font.render("Start", True, WHITE if self.selected_solvers else DARK_GRAY)
        text_rect = start_text.get_rect(center=button_rect.center)
        self.screen.blit(start_text, text_rect)
        self.start_button_rect = button_rect
        
        # Message if no solvers selected
        if not self.selected_solvers:
            y += 45
            msg = self.small_font.render("Select at least one solver", True, RED)
            self.screen.blit(msg, (panel_x, y))
    
    def draw_stats_panel(self):
        """Draw the stats panel showing all solvers."""
        panel_x = self.maze_width + 30
        panel_y = 10
        
        # Calculate panel height based on number of solvers
        panel_height = self.maze_height
        
        # Background
        pygame.draw.rect(self.screen, (240, 240, 240),
            (panel_x - 10, panel_y - 10, self.panel_width - 10, panel_height), border_radius=5)
        
        y = panel_y
        
        # Title
        title = self.large_font.render("Competition", True, BLACK)
        self.screen.blit(title, (panel_x, y))
        y += 30
        
        # Time
        time_text = self.font.render(f"Time: {self.elapsed_time_ms}ms", True, BLACK)
        self.screen.blit(time_text, (panel_x, y))
        y += 25
        
        # Phase indicator
        if self.in_exploration_phase:
            phase_text = self.font.render("Phase: EXPLORING", True, ORANGE)
        else:
            phase_text = self.font.render("Phase: RUNNING", True, GREEN)
        self.screen.blit(phase_text, (panel_x, y))
        y += 25
        
        # Separator
        pygame.draw.line(self.screen, GRAY, (panel_x, y), (panel_x + self.panel_width - 30, y))
        y += 8
        
        # Sort solvers: completed (by rank) first, then others
        sorted_solvers = sorted(
            self.solvers,
            key=lambda s: (0 if s.goal_reached else 1, s.rank if s.rank > 0 else 999)
        )
        
        # Solver stats
        for instance in sorted_solvers:
            # Color indicator
            pygame.draw.circle(self.screen, instance.color, (panel_x + 8, y + 8), 6)
            pygame.draw.circle(self.screen, BLACK, (panel_x + 8, y + 8), 6, 1)
            
            # Name (with rank if completed)
            if instance.goal_reached and instance.rank > 0:
                name_text = self.font.render(
                    f"#{instance.rank} {instance.solver.name}", True, BLACK)
            else:
                name_text = self.font.render(instance.solver.name, True, BLACK)
            self.screen.blit(name_text, (panel_x + 20, y))
            y += 20
            
            # Stats
            stats_text = self.small_font.render(
                f"  Moves: {instance.mouse.moves}  Turns: {instance.mouse.turns}", True, DARK_GRAY)
            self.screen.blit(stats_text, (panel_x, y))
            y += 16
            
            # Position or completion info
            if instance.goal_reached:
                # Show completion time
                pos_text = self.tiny_font.render(
                    f"  Finished: {instance.time_ms}ms", True, GREEN)
            elif instance.is_exploring:
                pos_text = self.tiny_font.render(
                    f"  Exploring... ({instance.mouse.row}, {instance.mouse.col})", True, ORANGE)
            else:
                pos_text = self.tiny_font.render(
                    f"  Pos: ({instance.mouse.row}, {instance.mouse.col})", True, GRAY)
            self.screen.blit(pos_text, (panel_x, y))
            y += 14
            
            y += 6
        
        # Controls at bottom
        y = self.maze_height - 80
        pygame.draw.line(self.screen, GRAY, (panel_x, y), (panel_x + self.panel_width - 30, y))
        y += 8
        
        controls_title = self.font.render("Controls:", True, BLACK)
        self.screen.blit(controls_title, (panel_x, y))
        y += 20
        
        controls = [
            "SPACE: Pause/Resume",
            "S: Step  R: Reset",
            "ESC: Quit",
        ]
        for ctrl in controls:
            ctrl_text = self.small_font.render(ctrl, True, DARK_GRAY)
            self.screen.blit(ctrl_text, (panel_x, y))
            y += 14
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    if not self.in_settings_mode:
                        self.paused = not self.paused
                elif event.key == pygame.K_s:
                    if not self.in_settings_mode:
                        self.step_mode = True
                elif event.key == pygame.K_r:
                    # Reset - go back to settings
                    self.in_settings_mode = True
                    self.paused = True
                    if self.on_reset:
                        self.on_reset()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.in_settings_mode:
                    self._handle_settings_click(event.pos)
    
    def _handle_settings_click(self, pos: Tuple[int, int]):
        """Handle clicks in settings mode."""
        # Check checkbox clicks
        for name, rect in self.checkbox_rects.items():
            if rect.collidepoint(pos):
                if name in self.selected_solvers:
                    self.selected_solvers.discard(name)
                else:
                    self.selected_solvers.add(name)
                return
        
        # Check start button
        if hasattr(self, 'start_button_rect') and self.start_button_rect.collidepoint(pos):
            if self.selected_solvers and self.on_start:
                self.in_settings_mode = False
                self.paused = False
                self.on_start()
    
    def render(self):
        """Full render cycle."""
        self.screen.fill(WHITE)
        
        self.draw_maze()
        
        if self.in_settings_mode:
            self.draw_settings_panel()
        else:
            self.draw_mice()
            self.draw_stats_panel()
        
        pygame.display.flip()
    
    def tick(self, fps: int = 60):
        """Tick clock."""
        self.clock.tick(fps)
    
    def close(self):
        """Cleanup."""
        pygame.quit()

