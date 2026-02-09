"""
Command-line interface for Block Blast AI/ML.

Usage:
    python -m blockblast play          # Start GUI game (Pygame)
    python -m blockblast play --web    # Start web UI (Flask)
    python -m blockblast play --terminal  # Terminal mode
    python -m blockblast train         # Train AI
    python -m blockblast --version     # Show version
"""

import argparse
import sys
from blockblast import __version__


def main():
    parser = argparse.ArgumentParser(
        prog="blockblast",
        description="Block Blast AI/ML - An AI-powered Block Blast game"
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"Block Blast AI/ML v{__version__}"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Play command
    play_parser = subparsers.add_parser("play", help="Start the game")
    play_parser.add_argument(
        "--terminal", "-t",
        action="store_true",
        help="Run in terminal mode (no GUI)"
    )
    play_parser.add_argument(
        "--web", "-w",
        action="store_true",
        help="Run web UI (Flask-based)"
    )
    play_parser.add_argument(
        "--port", "-p",
        type=int,
        default=5000,
        help="Port for web UI (default: 5000)"
    )
    play_parser.add_argument(
        "--ai", "-a",
        action="store_true",
        help="Enable AI move suggestions"
    )
    
    # Train command
    train_parser = subparsers.add_parser("train", help="Train the AI model")
    train_parser.add_argument(
        "--episodes", "-e",
        type=int,
        default=100000,
        help="Number of training episodes (default: 100000)"
    )
    train_parser.add_argument(
        "--checkpoint-every", "-c",
        type=int,
        default=10000,
        help="Save checkpoint every N episodes (default: 10000)"
    )
    train_parser.add_argument(
        "--resume", "-r",
        type=str,
        help="Resume training from checkpoint file"
    )
    train_parser.add_argument(
        "--log-dir", "-l",
        type=str,
        default="logs",
        help="Directory for training logs (default: logs)"
    )
    
    args = parser.parse_args()
    
    if args.command == "play":
        if args.terminal:
            from blockblast.ui.terminal import run_terminal_game
            run_terminal_game(ai_assist=args.ai)
        elif args.web:
            from blockblast.web import run_web_app
            print(f"Starting Block Blast Web UI on http://127.0.0.1:{args.port}")
            print("Press Ctrl+C to stop")
            run_web_app(port=args.port, debug=True)
        else:
            from blockblast.ui.app import run_game
            run_game(ai_assist=args.ai)
    
    elif args.command == "train":
        from blockblast.ai.trainer import train
        train(
            episodes=args.episodes,
            checkpoint_every=args.checkpoint_every,
            resume_from=args.resume,
            log_dir=args.log_dir
        )
    
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
