"""
Main entry point for micromouse competition.
Run with: python main.py [--maze classic|empty|random]
"""

import argparse
from simulator import Simulator, create_solver, benchmark_solver
from maze import create_classic_maze, create_empty_maze, create_random_maze


def main():
    parser = argparse.ArgumentParser(description="Micromouse Competition Simulator")
    parser.add_argument(
        '--maze', '-m',
        default='classic',
        choices=['classic', 'empty', 'random'],
        help='Maze type (default: classic)'
    )
    parser.add_argument(
        '--fps', '-f',
        type=int,
        default=30,
        help='Frame rate (default: 30)'
    )
    parser.add_argument(
        '--benchmark', '-b',
        action='store_true',
        help='Run benchmark mode (multiple runs, headless)'
    )
    parser.add_argument(
        '--solver',
        default=None,
        help='Solver to benchmark (required for benchmark mode)'
    )
    parser.add_argument(
        '--runs',
        type=int,
        default=5,
        help='Number of benchmark runs (default: 5)'
    )
    
    args = parser.parse_args()
    
    # Create maze
    if args.maze == 'classic':
        maze = create_classic_maze()
    elif args.maze == 'empty':
        maze = create_empty_maze()
    elif args.maze == 'random':
        maze = create_random_maze()
    else:
        maze = create_classic_maze()
    
    if args.benchmark:
        if not args.solver:
            print("Error: --solver is required for benchmark mode")
            print("Available solvers: RightWallFollower, LeftWallFollower, FloodFill, Idle")
            return
        
        print(f"Benchmarking {args.solver} on {args.maze} maze ({args.runs} runs)...")
        result = benchmark_solver(args.solver, args.maze, runs=args.runs)
        print(f"\nResults:")
        print(f"  Solver: {result['solver']}")
        print(f"  Maze: {result['maze']}")
        print(f"  Success rate: {result['success_rate']*100:.0f}%")
        print(f"  Avg moves: {result['avg_moves']:.1f}")
        print(f"  Avg turns: {result['avg_turns']:.1f}")
        print(f"  Avg time: {result['avg_time_ms']:.1f}ms")
    else:
        # Interactive mode with settings panel
        sim = Simulator(maze=maze, fps=args.fps)
        sim.run()


if __name__ == '__main__':
    main()
