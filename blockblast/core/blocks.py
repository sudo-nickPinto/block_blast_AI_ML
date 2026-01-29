"""
Blocks module for Block Blast game.

Defines all 19 canonical block shapes from Block Blast.
Note: Block Blast does NOT allow rotation - each shape is unique.
"""

import numpy as np
import random
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class Block:
    """
    Represents a placeable block shape.
    
    Attributes:
        name: Human-readable identifier (e.g., "L", "I4", "square2")
        shape: 2D numpy array defining the block shape (1s mark filled cells)
        cells: List of (row, col) offsets from anchor point (top-left)
        color: RGB tuple for rendering (assigned randomly from palette)
    """
    name: str
    shape: np.ndarray
    cells: List[Tuple[int, int]] = field(default_factory=list)
    color: Tuple[int, int, int] = (100, 200, 255)  # Default blue
    
    def __post_init__(self):
        """Calculate cells from shape if not provided."""
        if not self.cells:
            self.cells = self._shape_to_cells(self.shape)
    
    @staticmethod
    def _shape_to_cells(shape: np.ndarray) -> List[Tuple[int, int]]:
        """Convert shape array to list of cell coordinates."""
        cells = []
        for row in range(shape.shape[0]):
            for col in range(shape.shape[1]):
                if shape[row, col] == 1:
                    cells.append((row, col))
        return cells
    
    @property
    def height(self) -> int:
        """Height of bounding box."""
        return self.shape.shape[0]
    
    @property
    def width(self) -> int:
        """Width of bounding box."""
        return self.shape.shape[1]
    
    @property
    def size(self) -> Tuple[int, int]:
        """(height, width) of bounding box."""
        return (self.height, self.width)
    
    @property
    def cell_count(self) -> int:
        """Number of cells in the block."""
        return len(self.cells)
    
    def __str__(self) -> str:
        lines = []
        for row in self.shape:
            lines.append("".join("█" if c else " " for c in row))
        return "\n".join(lines)
    
    def __repr__(self) -> str:
        return f"Block('{self.name}', cells={self.cell_count})"


# ============================================================================
# BLOCK BLAST COLOR PALETTE
# Vibrant colors matching the original game aesthetic
# ============================================================================

BLOCK_COLORS_PALETTE = [
    (255, 107, 107),   # Red
    (255, 159, 67),    # Orange  
    (254, 202, 87),    # Yellow
    (29, 209, 161),    # Green/Teal
    (84, 160, 255),    # Blue
    (95, 39, 205),     # Purple/Indigo
    (200, 130, 255),   # Violet/Lavender
    (255, 121, 198),   # Pink
    (0, 210, 211),     # Cyan
]


# ============================================================================
# THE 19 CANONICAL BLOCK BLAST SHAPES
# No rotations - Block Blast does not allow piece rotation
# ============================================================================

BLOCK_SHAPES: Dict[str, List[List[int]]] = {
    # === 1. SINGLE CELL (1 block) ===
    "dot": [[1]],
    
    # === 2-3. DOMINO PIECES (2 blocks) ===
    "domino_h": [[1, 1]],           # Horizontal 1x2
    "domino_v": [[1], [1]],         # Vertical 2x1
    
    # === 4-5. TRIOMINO LINES (3 blocks) ===
    "i3_h": [[1, 1, 1]],            # Horizontal 1x3
    "i3_v": [[1], [1], [1]],        # Vertical 3x1
    
    # === 6-7. I-PIECES (4 blocks) ===
    "i4_h": [[1, 1, 1, 1]],         # Horizontal 1x4
    "i4_v": [[1], [1], [1], [1]],   # Vertical 4x1
    
    # === 8-9. LONG I-PIECES (5 blocks) ===
    "i5_h": [[1, 1, 1, 1, 1]],              # Horizontal 1x5
    "i5_v": [[1], [1], [1], [1], [1]],      # Vertical 5x1
    
    # === 10-11. SQUARES ===
    "square_2x2": [[1, 1], [1, 1]],                         # 2x2 square (4 blocks)
    "square_3x3": [[1, 1, 1], [1, 1, 1], [1, 1, 1]],       # 3x3 square (9 blocks)
    
    # === 12-13. L-SHAPES (5 blocks each) ===
    "L_shape": [[1, 0, 0], [1, 0, 0], [1, 1, 1]],          # L facing right
    "J_shape": [[0, 0, 1], [0, 0, 1], [1, 1, 1]],          # J (mirrored L)
    
    # === 14. T-SHAPE (4 blocks) ===
    "T_shape": [[1, 1, 1], [0, 1, 0]],
    
    # === 15-16. S/Z SHAPES (4 blocks each) ===
    "S_shape": [[0, 1, 1], [1, 1, 0]],                     # S zigzag
    "Z_shape": [[1, 1, 0], [0, 1, 1]],                     # Z zigzag
    
    # === 17-18. RECTANGLE (6 blocks) ===
    "rect_2x3_h": [[1, 1, 1], [1, 1, 1]],                  # Horizontal 2x3
    "rect_2x3_v": [[1, 1], [1, 1], [1, 1]],                # Vertical 3x2
    
    # === 19. SMALL L / CORNER (3 blocks) ===
    "small_L": [[1, 0], [1, 1]],
}


def get_random_color() -> Tuple[int, int, int]:
    """Get a random color from the Block Blast palette."""
    return random.choice(BLOCK_COLORS_PALETTE)


def create_block(name: str) -> Block:
    """
    Create a Block instance from a shape name.
    
    Args:
        name: Name of the block shape (e.g., "i3_h", "L_shape", "square_2x2")
        
    Returns:
        Block instance with random color
        
    Raises:
        ValueError: If block name is not recognized
    """
    if name not in BLOCK_SHAPES:
        raise ValueError(f"Unknown block shape: {name}")
    
    shape = np.array(BLOCK_SHAPES[name], dtype=np.int8)
    color = get_random_color()
    
    return Block(name=name, shape=shape, color=color)


def get_all_block_names() -> List[str]:
    """Get list of all 19 canonical block shape names."""
    return list(BLOCK_SHAPES.keys())


def get_all_blocks() -> List[Block]:
    """Get list of all 19 canonical blocks."""
    return [create_block(name) for name in BLOCK_SHAPES.keys()]


class BlockGenerator:
    """
    Generates random blocks for the game.
    
    Uses weighted random selection to match Block Blast distribution.
    Smaller/simpler blocks are more common than large complex ones.
    """
    
    # Block spawn weights (higher = more common)
    # Tuned to match Block Blast feel
    DEFAULT_WEIGHTS: Dict[str, float] = {
        # Single - common
        "dot": 10,
        
        # Dominoes - very common
        "domino_h": 15,
        "domino_v": 15,
        
        # Triominoes - common
        "i3_h": 12,
        "i3_v": 12,
        
        # I-4 pieces - moderately common
        "i4_h": 8,
        "i4_v": 8,
        
        # I-5 pieces - rare
        "i5_h": 4,
        "i5_v": 4,
        
        # Squares - 2x2 common, 3x3 rare
        "square_2x2": 12,
        "square_3x3": 2,
        
        # L/J shapes - moderately rare
        "L_shape": 5,
        "J_shape": 5,
        
        # T shape - moderately common
        "T_shape": 8,
        
        # S/Z shapes - moderately common
        "S_shape": 7,
        "Z_shape": 7,
        
        # Rectangles - rare
        "rect_2x3_h": 4,
        "rect_2x3_v": 4,
        
        # Small L - common
        "small_L": 10,
    }
    
    def __init__(self, weights: Optional[Dict[str, float]] = None, seed: Optional[int] = None):
        """
        Initialize the block generator.
        
        Args:
            weights: Optional custom weights for block selection
            seed: Optional random seed for reproducibility
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.rng = random.Random(seed)
        
        # Precompute for weighted selection
        self._block_names = list(self.weights.keys())
        self._block_weights = [self.weights[name] for name in self._block_names]
    
    def generate_one(self) -> Block:
        """Generate a single random block."""
        name = self.rng.choices(self._block_names, weights=self._block_weights, k=1)[0]
        return create_block(name)
    
    def generate_three(self) -> Tuple[Block, Block, Block]:
        """Generate three random blocks (standard Block Blast turn)."""
        blocks = [self.generate_one() for _ in range(3)]
        return (blocks[0], blocks[1], blocks[2])
    
    def generate_n(self, n: int) -> List[Block]:
        """Generate n random blocks."""
        return [self.generate_one() for _ in range(n)]
    
    def set_seed(self, seed: int) -> None:
        """Set random seed for reproducibility."""
        self.rng.seed(seed)


# Convenience function
def generate_blocks() -> Tuple[Block, Block, Block]:
    """Generate three random blocks using default generator."""
    return BlockGenerator().generate_three()
