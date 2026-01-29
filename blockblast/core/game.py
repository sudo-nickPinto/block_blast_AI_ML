"""
Game module for Block Blast.

Main game controller that coordinates board, blocks, and scoring.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
from enum import Enum

from blockblast.core.board import Board, ClearResult
from blockblast.core.blocks import Block, BlockGenerator
from blockblast.core.scoring import ScoringSystem, ScoreEvent


class GameState(Enum):
    """Possible game states."""
    PLAYING = "playing"
    GAME_OVER = "game_over"
    PAUSED = "paused"


@dataclass
class PlaceResult:
    """Result of placing a block."""
    success: bool
    cells_placed: int
    clear_result: Optional[ClearResult]
    score_event: Optional[ScoreEvent]
    blocks_remaining: int
    new_blocks_given: bool
    game_over: bool
    error_message: Optional[str] = None


@dataclass 
class GameSnapshot:
    """Complete game state for ML or save/load."""
    board_state: np.ndarray
    available_blocks: List[Block]
    blocks_placed_this_turn: int
    score: int
    high_score: int
    combo_streak: int
    state: GameState
    turn_number: int


class Game:
    """
    Main Block Blast game controller.
    
    Manages the game loop:
    1. Generate 3 random blocks at start of turn
    2. Player places blocks one at a time
    3. After each placement, check and clear lines
    4. When all 3 blocks placed (or none can be placed), generate new blocks
    5. Game ends when no blocks can be placed
    
    Attributes:
        board: The game board
        available_blocks: List of 0-3 blocks available to place
        scoring: Scoring system
        state: Current game state (PLAYING, GAME_OVER, PAUSED)
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize a new game.
        
        Args:
            seed: Optional random seed for reproducible block generation
        """
        self.board = Board()
        self.scoring = ScoringSystem()
        self.block_generator = BlockGenerator(seed=seed)
        
        self.available_blocks: List[Block] = []
        self.state = GameState.PLAYING
        self.turn_number = 0
        self.blocks_placed_this_turn = 0
        
        # Track statistics
        self.total_blocks_placed = 0
        self.total_lines_cleared = 0
        self.blocks_placed_by_type: Dict[str, int] = {}
        self.best_combo_this_game = 0
        
        # Start the first turn
        self._start_new_turn()
    
    def _track_block_placed(self, block_name: str) -> None:
        """Track block type placement for statistics."""
        self.blocks_placed_by_type[block_name] = self.blocks_placed_by_type.get(block_name, 0) + 1
    
    def _start_new_turn(self) -> None:
        """Generate new blocks and start a new turn."""
        self.turn_number += 1
        self.blocks_placed_this_turn = 0
        
        # Generate 3 new blocks
        b1, b2, b3 = self.block_generator.generate_three()
        self.available_blocks = [b1, b2, b3]
        
        # Check if any block can be placed
        if not self._can_place_any_block():
            self.state = GameState.GAME_OVER
    
    def _can_place_any_block(self) -> bool:
        """Check if any available block can be placed anywhere."""
        for block in self.available_blocks:
            if self.board.get_valid_placements(block.cells):
                return True
        return False
    
    def new_game(self) -> None:
        """Reset and start a new game."""
        self.board.reset()
        self.scoring.reset()
        self.state = GameState.PLAYING
        self.turn_number = 0
        self.blocks_placed_this_turn = 0
        self.total_blocks_placed = 0
        self.total_lines_cleared = 0
        self.blocks_placed_by_type = {}
        self.best_combo_this_game = 0
        self._start_new_turn()
    
    def get_block(self, index: int) -> Optional[Block]:
        """
        Get a block by index.
        
        Args:
            index: 0, 1, or 2
            
        Returns:
            Block if available, None if already placed
        """
        if 0 <= index < len(self.available_blocks):
            return self.available_blocks[index]
        return None
    
    def get_valid_placements(self, block_index: int) -> List[Tuple[int, int]]:
        """
        Get all valid placements for a block.
        
        Args:
            block_index: Index of the block (0, 1, or 2)
            
        Returns:
            List of valid (row, col) positions
        """
        block = self.get_block(block_index)
        if block is None:
            return []
        return self.board.get_valid_placements(block.cells)
    
    def can_place(self, block_index: int, position: Tuple[int, int]) -> bool:
        """
        Check if a block can be placed at position.
        
        Args:
            block_index: Index of the block (0, 1, or 2)
            position: (row, col) to place at
            
        Returns:
            True if placement is valid
        """
        block = self.get_block(block_index)
        if block is None:
            return False
        return self.board.can_place_block(block.cells, position)
    
    def place_block(self, block_index: int, position: Tuple[int, int]) -> PlaceResult:
        """
        Place a block on the board.
        
        Args:
            block_index: Index of the block to place (0, 1, or 2)
            position: (row, col) position to place the block
            
        Returns:
            PlaceResult with details about the placement
        """
        # Check game state
        if self.state != GameState.PLAYING:
            return PlaceResult(
                success=False,
                cells_placed=0,
                clear_result=None,
                score_event=None,
                blocks_remaining=len(self.available_blocks),
                new_blocks_given=False,
                game_over=self.state == GameState.GAME_OVER,
                error_message="Game is not in playing state"
            )
        
        # Get the block
        block = self.get_block(block_index)
        if block is None:
            return PlaceResult(
                success=False,
                cells_placed=0,
                clear_result=None,
                score_event=None,
                blocks_remaining=len(self.available_blocks),
                new_blocks_given=False,
                game_over=False,
                error_message=f"Invalid block index: {block_index}"
            )
        
        # Check if placement is valid
        if not self.board.can_place_block(block.cells, position):
            return PlaceResult(
                success=False,
                cells_placed=0,
                clear_result=None,
                score_event=None,
                blocks_remaining=len(self.available_blocks),
                new_blocks_given=False,
                game_over=False,
                error_message="Invalid placement position"
            )
        
        # Place the block
        cells_placed = self.board.place_block(block.cells, position, block.color)
        self.total_blocks_placed += 1
        self.blocks_placed_this_turn += 1
        
        # Track block type for statistics
        self._track_block_placed(block.name)
        
        # Remove the block from available blocks
        self.available_blocks.pop(block_index)
        
        # Check and clear lines
        clear_result = self.board.check_and_clear_lines()
        self.total_lines_cleared += clear_result.total_lines
        
        # Calculate score
        if clear_result.total_lines > 0:
            score_event = self.scoring.calculate_clear_score(clear_result.total_lines)
            # Track best combo
            if self.scoring.combo_streak > self.best_combo_this_game:
                self.best_combo_this_game = self.scoring.combo_streak
        else:
            self.scoring.on_placement_no_clear()
            score_event = None
        
        # Check if we need new blocks
        new_blocks_given = False
        if len(self.available_blocks) == 0:
            self._start_new_turn()
            new_blocks_given = True
        
        # Check for game over
        game_over = False
        if not self._can_place_any_block():
            self.state = GameState.GAME_OVER
            game_over = True
        
        return PlaceResult(
            success=True,
            cells_placed=cells_placed,
            clear_result=clear_result,
            score_event=score_event,
            blocks_remaining=len(self.available_blocks),
            new_blocks_given=new_blocks_given,
            game_over=game_over
        )
    
    def get_snapshot(self) -> GameSnapshot:
        """Get complete game state for ML or save/load."""
        return GameSnapshot(
            board_state=self.board.get_state(),
            available_blocks=self.available_blocks.copy(),
            blocks_placed_this_turn=self.blocks_placed_this_turn,
            score=self.scoring.score,
            high_score=self.scoring.high_score,
            combo_streak=self.scoring.combo_streak,
            state=self.state,
            turn_number=self.turn_number
        )
    
    def to_dict(self) -> dict:
        """Serialize game state to dictionary for saving."""
        # Serialize blocks
        blocks_data = []
        for block in self.available_blocks:
            blocks_data.append({
                'name': block.name,
                'color': block.color
            })
        
        # Serialize board colors
        colors_data = {f"{r},{c}": list(color) 
                       for (r, c), color in self.board.colors.items()}
        
        return {
            'board_grid': self.board.grid.tolist(),
            'board_colors': colors_data,
            'available_blocks': blocks_data,
            'blocks_placed_this_turn': self.blocks_placed_this_turn,
            'score': self.scoring.score,
            'high_score': self.scoring.high_score,
            'combo_streak': self.scoring.combo_streak,
            'state': self.state.value,
            'turn_number': self.turn_number,
            'total_blocks_placed': self.total_blocks_placed,
            'total_lines_cleared': self.total_lines_cleared,
            'blocks_placed_by_type': self.blocks_placed_by_type,
            'best_combo_this_game': self.best_combo_this_game,
        }
    
    @classmethod
    def from_dict(cls, data: dict, seed: Optional[int] = None) -> 'Game':
        """Restore game state from dictionary."""
        from blockblast.core.blocks import Block, create_block, BLOCK_SHAPES
        
        game = cls(seed=seed)
        
        # Restore board
        game.board.grid = np.array(data['board_grid'], dtype=np.int8)
        
        # Restore board colors
        game.board.colors = {}
        for key, color in data.get('board_colors', {}).items():
            r, c = map(int, key.split(','))
            game.board.colors[(r, c)] = tuple(color)
        
        # Restore available blocks
        game.available_blocks = []
        for block_data in data.get('available_blocks', []):
            block = create_block(block_data['name'])
            block.color = tuple(block_data['color'])
            game.available_blocks.append(block)
        
        # Restore game state
        game.blocks_placed_this_turn = data.get('blocks_placed_this_turn', 0)
        game.scoring.score = data.get('score', 0)
        game.scoring.high_score = data.get('high_score', 0)
        game.scoring.combo_streak = data.get('combo_streak', 0)
        game.state = GameState(data.get('state', 'playing'))
        game.turn_number = data.get('turn_number', 1)
        game.total_blocks_placed = data.get('total_blocks_placed', 0)
        game.total_lines_cleared = data.get('total_lines_cleared', 0)
        game.blocks_placed_by_type = data.get('blocks_placed_by_type', {})
        game.best_combo_this_game = data.get('best_combo_this_game', 0)
        
        return game
    
    def has_active_game(self) -> bool:
        """Check if there's an active game in progress."""
        return (self.state == GameState.PLAYING and 
                (self.total_blocks_placed > 0 or self.turn_number > 1))
    
    @property
    def score(self) -> int:
        """Current score."""
        return self.scoring.score
    
    @property
    def high_score(self) -> int:
        """High score."""
        return self.scoring.high_score
    
    @property
    def combo_streak(self) -> int:
        """Current combo streak."""
        return self.scoring.combo_streak
    
    @property
    def is_game_over(self) -> bool:
        """Check if game is over."""
        return self.state == GameState.GAME_OVER
    
    def __str__(self) -> str:
        lines = [
            f"=== Block Blast - Turn {self.turn_number} ===",
            f"Score: {self.score} | Best: {self.high_score} | Combo: {self.combo_streak}x",
            f"Blocks available: {len(self.available_blocks)}",
            "",
            str(self.board),
            "",
            "Available blocks:"
        ]
        
        for i, block in enumerate(self.available_blocks):
            lines.append(f"  [{i}] {block.name}:")
            for row in str(block).split('\n'):
                lines.append(f"      {row}")
        
        if self.is_game_over:
            lines.append("")
            lines.append("*** GAME OVER ***")
        
        return "\n".join(lines)


# ============================================================================
# Game step function for ML environment
# ============================================================================

@dataclass
class StepResult:
    """Result of taking a step in the game (for ML)."""
    observation: np.ndarray
    reward: float
    done: bool
    info: dict


def calculate_reward(result: PlaceResult) -> float:
    """
    Calculate reward for ML training.
    
    Reward shaping:
    - Invalid move: -1.0
    - Game over: -10.0
    - Placement: +0.1 per cell
    - Line clear: +1.0 per line
    - Combo: +0.5 per additional line
    """
    if not result.success:
        return -1.0
    
    if result.game_over:
        return -10.0
    
    reward = 0.0
    
    # Placement reward
    reward += result.cells_placed * 0.1
    
    # Line clear reward
    if result.clear_result and result.clear_result.total_lines > 0:
        lines = result.clear_result.total_lines
        reward += lines * 1.0
        reward += (lines - 1) * 0.5  # Combo bonus
    
    return reward
