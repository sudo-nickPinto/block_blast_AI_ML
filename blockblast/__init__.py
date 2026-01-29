"""
Block Blast AI/ML - An AI-powered Block Blast game clone.

This package provides:
- Core game logic (board, blocks, scoring)
- Pygame-based UI with multiple screens
- User profiles with statistics
- Theme customization
- ML training and inference (Phase 2)

Usage:
    python -m blockblast play          # Start GUI game
    python -m blockblast train         # Train AI model
    python -m blockblast play --ai     # Play with AI suggestions
"""

__version__ = "0.2.0"
__author__ = "Block Blast AI Team"

from blockblast.core.game import Game
from blockblast.core.board import Board
from blockblast.core.blocks import Block, BlockGenerator
from blockblast.core.scoring import ScoringSystem

__all__ = [
    "Game",
    "Board", 
    "Block",
    "BlockGenerator",
    "ScoringSystem",
]
