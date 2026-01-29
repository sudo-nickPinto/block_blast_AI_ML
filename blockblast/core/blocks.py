"""
Blocks module for Block Blast game.

Defines all block shapes and provides block generation.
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
        name: Human-readable identifier (e.g., "L3", "I4", "square2")
        shape: 2D numpy array defining the block shape (1s mark filled cells)
        cells: List of (row, col) offsets from anchor point (top-left)
        color: RGB tuple for rendering (optional, assigned by UI)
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
# BLOCK DEFINITIONS
# All shapes from the original Block Blast game
# ============================================================================

# Color palette for different block types
BLOCK_COLORS = {
    'dot': (255, 200, 100),      # Yellow
    'i': (100, 200, 255),        # Blue
    'square': (255, 150, 100),   # Orange
    'l': (150, 255, 150),        # Green
    't': (200, 150, 255),        # Purple
    's': (255, 150, 200),        # Pink
    'big': (100, 255, 200),      # Cyan
}

# Shape definitions as 2D lists (converted to numpy arrays)
BLOCK_SHAPES: Dict[str, List[List[int]]] = {
    # === SINGLE CELL ===
    "dot": [[1]],
    
    # === HORIZONTAL LINES ===
    "i2h": [[1, 1]],
    "i3h": [[1, 1, 1]],
    "i4h": [[1, 1, 1, 1]],
    "i5h": [[1, 1, 1, 1, 1]],
    
    # === VERTICAL LINES ===
    "i2v": [[1], [1]],
    "i3v": [[1], [1], [1]],
    "i4v": [[1], [1], [1], [1]],
    "i5v": [[1], [1], [1], [1], [1]],
    
    # === SQUARES ===
    "square2": [[1, 1], [1, 1]],
    "square3": [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
    
    # === L-SHAPES (4 rotations each) ===
    # Small L (3 cells)
    "l3_0": [[1, 0], [1, 1]],
    "l3_90": [[1, 1], [1, 0]],
    "l3_180": [[1, 1], [0, 1]],
    "l3_270": [[0, 1], [1, 1]],
    
    # Medium L (4 cells, 2x3)
    "l4_0": [[1, 0], [1, 0], [1, 1]],
    "l4_90": [[1, 1, 1], [1, 0, 0]],
    "l4_180": [[1, 1], [0, 1], [0, 1]],
    "l4_270": [[0, 0, 1], [1, 1, 1]],
    
    # Medium L mirrored (J-shape)
    "j4_0": [[0, 1], [0, 1], [1, 1]],
    "j4_90": [[1, 0, 0], [1, 1, 1]],
    "j4_180": [[1, 1], [1, 0], [1, 0]],
    "j4_270": [[1, 1, 1], [0, 0, 1]],
    
    # Big L (5 cells, 3x3)
    "l5_0": [[1, 0, 0], [1, 0, 0], [1, 1, 1]],
    "l5_90": [[1, 1, 1], [1, 0, 0], [1, 0, 0]],
    "l5_180": [[1, 1, 1], [0, 0, 1], [0, 0, 1]],
    "l5_270": [[0, 0, 1], [0, 0, 1], [1, 1, 1]],
    
    # Big L mirrored (Big J)
    "j5_0": [[0, 0, 1], [0, 0, 1], [1, 1, 1]],
    "j5_90": [[1, 0, 0], [1, 0, 0], [1, 1, 1]],
    "j5_180": [[1, 1, 1], [1, 0, 0], [1, 0, 0]],
    "j5_270": [[1, 1, 1], [0, 0, 1], [0, 0, 1]],
    
    # === T-SHAPES (4 rotations each) ===
    "t4_0": [[1, 1, 1], [0, 1, 0]],
    "t4_90": [[0, 1], [1, 1], [0, 1]],
    "t4_180": [[0, 1, 0], [1, 1, 1]],
    "t4_270": [[1, 0], [1, 1], [1, 0]],
    
    # === S/Z SHAPES (2 rotations each) ===
    "s_0": [[0, 1, 1], [1, 1, 0]],
    "s_90": [[1, 0], [1, 1], [0, 1]],
    
    "z_0": [[1, 1, 0], [0, 1, 1]],
    "z_90": [[0, 1], [1, 1], [1, 0]],
    
    # === SPECIAL SHAPES ===
    # 2x3 rectangle
    "rect_2x3h": [[1, 1, 1], [1, 1, 1]],
    "rect_2x3v": [[1, 1], [1, 1], [1, 1]],
    
    # Corner (2x2 with one missing)
    "corner_0": [[1, 1], [1, 0]],
    "corner_90": [[1, 1], [0, 1]],
    "corner_180": [[0, 1], [1, 1]],
    "corner_270": [[1, 0], [1, 1]],
}


def get_block_color(name: str) -> Tuple[int, int, int]:
    """Get color for a block based on its name."""
    if name == "dot":
        return BLOCK_COLORS['dot']
    elif name.startswith("i"):
        return BLOCK_COLORS['i']
    elif name.startswith("square"):
        return BLOCK_COLORS['square']
    elif name.startswith("l") or name.startswith("j"):
        return BLOCK_COLORS['l']
    elif name.startswith("t"):
        return BLOCK_COLORS['t']
    elif name.startswith("s") or name.startswith("z"):
        return BLOCK_COLORS['s']
    else:
        return BLOCK_COLORS['big']


def create_block(name: str) -> Block:
    """
    Create a Block instance from a shape name.
    
    Args:
        name: Name of the block shape (e.g., "i3h", "l4_0", "square2")
        
    Returns:
        Block instance
        
    Raises:
        ValueError: If block name is not recognized
    """
    if name not in BLOCK_SHAPES:
        raise ValueError(f"Unknown block shape: {name}")
    
    shape = np.array(BLOCK_SHAPES[name], dtype=np.int8)
    color = get_block_color(name)
    
    return Block(name=name, shape=shape, color=color)


def get_all_block_names() -> List[str]:
    """Get list of all available block shape names."""
    return list(BLOCK_SHAPES.keys())


def get_all_blocks() -> List[Block]:
    """Get list of all available blocks."""
    return [create_block(name) for name in BLOCK_SHAPES.keys()]


class BlockGenerator:
    """
    Generates random blocks for the game.
    
    Uses weighted random selection to match Block Blast distribution.
    Some blocks are more common than others.
    """
    
    # Block spawn weights (higher = more common)
    # These are estimates and can be tuned
    DEFAULT_WEIGHTS: Dict[str, float] = {
        # Single cell - moderately common
        "dot": 8,
        
        # Lines - common for small, rare for large
        "i2h": 12, "i2v": 12,
        "i3h": 10, "i3v": 10,
        "i4h": 6, "i4v": 6,
        "i5h": 3, "i5v": 3,
        
        # Squares - 2x2 common, 3x3 rare
        "square2": 12,
        "square3": 2,
        
        # Small L shapes - common
        "l3_0": 8, "l3_90": 8, "l3_180": 8, "l3_270": 8,
        
        # Medium L shapes - moderately common
        "l4_0": 5, "l4_90": 5, "l4_180": 5, "l4_270": 5,
        "j4_0": 5, "j4_90": 5, "j4_180": 5, "j4_270": 5,
        
        # Big L shapes - rare
        "l5_0": 2, "l5_90": 2, "l5_180": 2, "l5_270": 2,
        "j5_0": 2, "j5_90": 2, "j5_180": 2, "j5_270": 2,
        
        # T shapes - moderately common
        "t4_0": 6, "t4_90": 6, "t4_180": 6, "t4_270": 6,
        
        # S/Z shapes - moderately common
        "s_0": 6, "s_90": 6,
        "z_0": 6, "z_90": 6,
        
        # Rectangles - rare
        "rect_2x3h": 3, "rect_2x3v": 3,
        
        # Corners - common
        "corner_0": 8, "corner_90": 8, "corner_180": 8, "corner_270": 8,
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
