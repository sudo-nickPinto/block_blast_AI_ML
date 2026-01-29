"""
Board module for Block Blast game.

Manages the 8x8 game grid, block placement, and line clearing.
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass


@dataclass
class ClearResult:
    """Result of checking and clearing lines."""
    rows_cleared: List[int]
    cols_cleared: List[int]
    total_lines: int
    cells_cleared: int


class Board:
    """
    Manages the 8x8 Block Blast game grid.
    
    The board is represented as an 8x8 numpy array where:
    - 0 = empty cell
    - 1 = filled cell
    
    Additionally, a color grid stores the RGB color for each filled cell.
    
    Coordinate system:
    - (0, 0) is top-left
    - row increases downward
    - col increases rightward
    
    Attributes:
        grid: 8x8 numpy array representing the board state
        colors: Dict mapping (row, col) to RGB tuple for filled cells
        size: Tuple of (rows, cols) = (8, 8)
    """
    
    SIZE = 8
    
    def __init__(self, grid: Optional[np.ndarray] = None, 
                 colors: Optional[Dict[Tuple[int, int], Tuple[int, int, int]]] = None):
        """
        Initialize the board.
        
        Args:
            grid: Optional initial grid state. If None, creates empty board.
            colors: Optional dict of (row, col) -> RGB color for filled cells.
        """
        if grid is not None:
            if grid.shape != (self.SIZE, self.SIZE):
                raise ValueError(f"Grid must be {self.SIZE}x{self.SIZE}")
            self.grid = grid.copy().astype(np.int8)
        else:
            self.grid = np.zeros((self.SIZE, self.SIZE), dtype=np.int8)
        
        # Color storage: (row, col) -> RGB tuple
        self.colors: Dict[Tuple[int, int], Tuple[int, int, int]] = colors.copy() if colors else {}
    
    def copy(self) -> 'Board':
        """Create a deep copy of the board."""
        return Board(self.grid.copy(), self.colors.copy())
    
    def reset(self) -> None:
        """Clear the board to empty state."""
        self.grid.fill(0)
        self.colors.clear()
    
    def get_cell(self, row: int, col: int) -> int:
        """
        Get the value of a cell.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            
        Returns:
            0 if empty, 1 if filled
            
        Raises:
            IndexError: If coordinates are out of bounds
        """
        if not self._is_valid_position(row, col):
            raise IndexError(f"Position ({row}, {col}) is out of bounds")
        return self.grid[row, col]
    
    def set_cell(self, row: int, col: int, value: int) -> None:
        """
        Set the value of a cell.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            value: 0 for empty, 1 for filled
            
        Raises:
            IndexError: If coordinates are out of bounds
        """
        if not self._is_valid_position(row, col):
            raise IndexError(f"Position ({row}, {col}) is out of bounds")
        self.grid[row, col] = value
    
    def _is_valid_position(self, row: int, col: int) -> bool:
        """Check if a position is within board bounds."""
        return 0 <= row < self.SIZE and 0 <= col < self.SIZE
    
    def can_place_block(self, block_cells: List[Tuple[int, int]], 
                        position: Tuple[int, int]) -> bool:
        """
        Check if a block can be placed at the given position.
        
        A block can be placed if:
        1. All cells would be within board bounds
        2. All cells would land on empty board cells
        
        Args:
            block_cells: List of (row_offset, col_offset) for block cells
            position: (row, col) anchor position for placement
            
        Returns:
            True if placement is valid, False otherwise
        """
        anchor_row, anchor_col = position
        
        for dr, dc in block_cells:
            r = anchor_row + dr
            c = anchor_col + dc
            
            # Check bounds
            if not self._is_valid_position(r, c):
                return False
            
            # Check if cell is empty
            if self.grid[r, c] != 0:
                return False
        
        return True
    
    def place_block(self, block_cells: List[Tuple[int, int]], 
                    position: Tuple[int, int],
                    color: Optional[Tuple[int, int, int]] = None) -> int:
        """
        Place a block on the board.
        
        Args:
            block_cells: List of (row_offset, col_offset) for block cells
            position: (row, col) anchor position for placement
            color: RGB tuple for the block color (optional)
            
        Returns:
            Number of cells placed
            
        Raises:
            ValueError: If placement is invalid
        """
        if not self.can_place_block(block_cells, position):
            raise ValueError(f"Cannot place block at position {position}")
        
        anchor_row, anchor_col = position
        cells_placed = 0
        
        for dr, dc in block_cells:
            r = anchor_row + dr
            c = anchor_col + dc
            self.grid[r, c] = 1
            if color:
                self.colors[(r, c)] = color
            cells_placed += 1
        
        return cells_placed
    
    def get_cell_color(self, row: int, col: int) -> Optional[Tuple[int, int, int]]:
        """
        Get the color of a filled cell.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            
        Returns:
            RGB tuple if cell is filled and has color, None otherwise
        """
        return self.colors.get((row, col))
    
    def check_lines(self) -> ClearResult:
        """
        Check for complete rows and columns.
        
        Returns:
            ClearResult with lists of complete row/column indices
        """
        rows_complete = []
        cols_complete = []
        
        # Check rows
        for i in range(self.SIZE):
            if np.all(self.grid[i, :] == 1):
                rows_complete.append(i)
        
        # Check columns
        for j in range(self.SIZE):
            if np.all(self.grid[:, j] == 1):
                cols_complete.append(j)
        
        total_lines = len(rows_complete) + len(cols_complete)
        
        # Calculate cells that would be cleared (accounting for intersections)
        cells = set()
        for row in rows_complete:
            for col in range(self.SIZE):
                cells.add((row, col))
        for col in cols_complete:
            for row in range(self.SIZE):
                cells.add((row, col))
        
        return ClearResult(
            rows_cleared=rows_complete,
            cols_cleared=cols_complete,
            total_lines=total_lines,
            cells_cleared=len(cells)
        )
    
    def clear_lines(self, result: Optional[ClearResult] = None) -> ClearResult:
        """
        Clear complete rows and columns.
        
        Note: In Block Blast, cleared cells become empty but blocks
        do NOT fall down (unlike Tetris).
        
        Args:
            result: Optional pre-computed ClearResult. If None, will check lines.
            
        Returns:
            ClearResult with information about what was cleared
        """
        if result is None:
            result = self.check_lines()
        
        # Clear rows
        for row in result.rows_cleared:
            self.grid[row, :] = 0
            # Clear colors for this row
            for col in range(self.SIZE):
                self.colors.pop((row, col), None)
        
        # Clear columns
        for col in result.cols_cleared:
            self.grid[:, col] = 0
            # Clear colors for this column
            for row in range(self.SIZE):
                self.colors.pop((row, col), None)
        
        return result
    
    def check_and_clear_lines(self) -> ClearResult:
        """
        Check for and clear complete lines in one operation.
        
        Returns:
            ClearResult with information about what was cleared
        """
        result = self.check_lines()
        if result.total_lines > 0:
            self.clear_lines(result)
        return result
    
    def get_valid_placements(self, block_cells: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Find all valid positions where a block can be placed.
        
        Args:
            block_cells: List of (row_offset, col_offset) for block cells
            
        Returns:
            List of valid (row, col) positions
        """
        valid_positions = []
        
        for row in range(self.SIZE):
            for col in range(self.SIZE):
                if self.can_place_block(block_cells, (row, col)):
                    valid_positions.append((row, col))
        
        return valid_positions
    
    def can_place_any_block(self, blocks: List[List[Tuple[int, int]]]) -> bool:
        """
        Check if any of the given blocks can be placed anywhere on the board.
        
        Args:
            blocks: List of block_cells lists
            
        Returns:
            True if at least one block can be placed somewhere
        """
        for block_cells in blocks:
            if len(self.get_valid_placements(block_cells)) > 0:
                return True
        return False
    
    def get_state(self) -> np.ndarray:
        """
        Get board state as numpy array for ML input.
        
        Returns:
            Copy of the grid as numpy array
        """
        return self.grid.copy()
    
    def get_filled_count(self) -> int:
        """Get number of filled cells."""
        return int(np.sum(self.grid))
    
    def get_empty_count(self) -> int:
        """Get number of empty cells."""
        return self.SIZE * self.SIZE - self.get_filled_count()
    
    def __str__(self) -> str:
        """String representation of the board for debugging."""
        lines = []
        lines.append("  " + " ".join(str(i) for i in range(self.SIZE)))
        lines.append("  " + "-" * (self.SIZE * 2 - 1))
        
        for i, row in enumerate(self.grid):
            cells = " ".join("█" if c else "·" for c in row)
            lines.append(f"{i}|{cells}")
        
        return "\n".join(lines)
    
    def __repr__(self) -> str:
        return f"Board(filled={self.get_filled_count()}/64)"
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Board):
            return False
        return np.array_equal(self.grid, other.grid)
