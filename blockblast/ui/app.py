"""
Main application window for Block Blast game.

Pygame-based UI that closely matches the original Block Blast aesthetic.
"""

import pygame
import sys
from typing import Optional, Tuple, List

from blockblast.core.game import Game, GameState
from blockblast.core.blocks import Block


# ============================================================================
# COLORS - Dark theme matching Block Blast style
# ============================================================================

class Colors:
    """Color palette matching Block Blast aesthetic."""
    
    # Background colors
    BACKGROUND = (20, 20, 35)           # Very dark blue
    BOARD_BG = (35, 35, 55)             # Dark blue-gray
    
    # Grid colors
    GRID_LINE = (50, 50, 75)            # Subtle grid lines
    EMPTY_CELL = (45, 45, 65)           # Empty cell background
    CELL_BORDER = (60, 60, 85)          # Cell border
    
    # Block colors (vibrant)
    BLOCK_BLUE = (80, 180, 255)
    BLOCK_ORANGE = (255, 150, 80)
    BLOCK_GREEN = (100, 220, 120)
    BLOCK_PURPLE = (180, 130, 255)
    BLOCK_PINK = (255, 130, 180)
    BLOCK_YELLOW = (255, 220, 80)
    BLOCK_CYAN = (80, 230, 220)
    
    # UI colors
    TEXT = (255, 255, 255)
    TEXT_DIM = (150, 150, 170)
    HIGHLIGHT = (255, 255, 150)
    VALID_PLACEMENT = (100, 255, 150, 100)  # Semi-transparent green
    INVALID_PLACEMENT = (255, 100, 100, 100)  # Semi-transparent red
    
    # Button colors
    BUTTON_BG = (60, 60, 90)
    BUTTON_HOVER = (80, 80, 120)
    BUTTON_TEXT = (255, 255, 255)
    
    # Game over overlay
    OVERLAY = (0, 0, 0, 180)


# ============================================================================
# UI CONSTANTS
# ============================================================================

class Layout:
    """Layout constants for UI positioning."""
    
    # Window
    WINDOW_WIDTH = 500
    WINDOW_HEIGHT = 750
    
    # Board
    BOARD_SIZE = 8
    CELL_SIZE = 45
    CELL_PADDING = 2
    BOARD_PADDING = 20
    
    # Calculated board dimensions
    BOARD_WIDTH = BOARD_SIZE * CELL_SIZE
    BOARD_HEIGHT = BOARD_SIZE * CELL_SIZE
    BOARD_X = (WINDOW_WIDTH - BOARD_WIDTH) // 2
    BOARD_Y = 120
    
    # Score area
    SCORE_Y = 20
    
    # Block selection area
    BLOCKS_Y = BOARD_Y + BOARD_HEIGHT + 40
    BLOCK_AREA_HEIGHT = 120
    BLOCK_SPACING = 130
    
    # Buttons
    BUTTON_WIDTH = 120
    BUTTON_HEIGHT = 40
    BUTTON_Y = WINDOW_HEIGHT - 60


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_block_color(block: Block) -> Tuple[int, int, int]:
    """Get display color for a block."""
    name = block.name.lower()
    
    if "dot" in name:
        return Colors.BLOCK_YELLOW
    elif name.startswith("i"):
        return Colors.BLOCK_BLUE
    elif "square" in name:
        return Colors.BLOCK_ORANGE
    elif name.startswith("l") or name.startswith("j"):
        return Colors.BLOCK_GREEN
    elif name.startswith("t"):
        return Colors.BLOCK_PURPLE
    elif name.startswith("s") or name.startswith("z"):
        return Colors.BLOCK_PINK
    elif "rect" in name or "corner" in name:
        return Colors.BLOCK_CYAN
    else:
        return Colors.BLOCK_BLUE


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class BlockBlastApp:
    """
    Main Block Blast game application.
    
    Handles:
    - Rendering the game board and blocks
    - Processing mouse input for drag-and-drop
    - Game state management
    - UI elements (score, buttons)
    """
    
    def __init__(self, ai_assist: bool = False):
        """
        Initialize the application.
        
        Args:
            ai_assist: Whether to show AI move suggestions
        """
        pygame.init()
        pygame.display.set_caption("Block Blast AI")
        
        self.screen = pygame.display.set_mode(
            (Layout.WINDOW_WIDTH, Layout.WINDOW_HEIGHT)
        )
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        self.game = Game()
        self.ai_assist = ai_assist
        
        # Drag state
        self.dragging_block: Optional[int] = None
        self.drag_offset: Tuple[int, int] = (0, 0)
        self.mouse_pos: Tuple[int, int] = (0, 0)
        
        # Animation state (for future enhancements)
        self.clearing_animation = False
        
        self.running = True
    
    def run(self) -> None:
        """Main game loop."""
        while self.running:
            self._handle_events()
            self._update()
            self._render()
            self.clock.tick(60)
        
        pygame.quit()
    
    def _handle_events(self) -> None:
        """Process input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self._on_mouse_down(event.pos)
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self._on_mouse_up(event.pos)
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.game.new_game()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
    
    def _on_mouse_down(self, pos: Tuple[int, int]) -> None:
        """Handle mouse button down."""
        if self.game.is_game_over:
            # Check if clicking "New Game" button
            if self._is_new_game_button_click(pos):
                self.game.new_game()
            return
        
        # Check if clicking on a block
        block_index = self._get_block_at_pos(pos)
        if block_index is not None:
            self.dragging_block = block_index
            block = self.game.get_block(block_index)
            if block:
                # Calculate offset so block doesn't jump
                block_pos = self._get_block_display_pos(block_index)
                self.drag_offset = (pos[0] - block_pos[0], pos[1] - block_pos[1])
    
    def _on_mouse_up(self, pos: Tuple[int, int]) -> None:
        """Handle mouse button up."""
        if self.dragging_block is not None:
            # Try to place the block
            board_pos = self._screen_to_board_pos(pos)
            if board_pos:
                result = self.game.place_block(self.dragging_block, board_pos)
                if not result.success:
                    # Invalid placement - block returns to original position
                    pass
            
            self.dragging_block = None
    
    def _get_block_at_pos(self, pos: Tuple[int, int]) -> Optional[int]:
        """Get index of block at screen position, if any."""
        for i in range(len(self.game.available_blocks)):
            block_rect = self._get_block_rect(i)
            if block_rect and block_rect.collidepoint(pos):
                return i
        return None
    
    def _get_block_rect(self, index: int) -> Optional[pygame.Rect]:
        """Get bounding rectangle for a block in the selection area."""
        if index >= len(self.game.available_blocks):
            return None
        
        block = self.game.available_blocks[index]
        pos = self._get_block_display_pos(index)
        
        # Calculate block size
        width = block.width * Layout.CELL_SIZE
        height = block.height * Layout.CELL_SIZE
        
        return pygame.Rect(pos[0], pos[1], width, height)
    
    def _get_block_display_pos(self, index: int) -> Tuple[int, int]:
        """Get the display position for a block in selection area."""
        num_blocks = len(self.game.available_blocks)
        total_width = (num_blocks - 1) * Layout.BLOCK_SPACING
        start_x = (Layout.WINDOW_WIDTH - total_width) // 2
        
        x = start_x + index * Layout.BLOCK_SPACING
        y = Layout.BLOCKS_Y + 20
        
        # Center the block
        block = self.game.available_blocks[index]
        x -= (block.width * Layout.CELL_SIZE) // 2
        
        return (x, y)
    
    def _screen_to_board_pos(self, screen_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Convert screen coordinates to board position."""
        x, y = screen_pos
        
        # Account for drag offset when placing
        if self.dragging_block is not None:
            block = self.game.get_block(self.dragging_block)
            if block:
                # Use center of block for placement
                x = x - self.drag_offset[0] + (block.width * Layout.CELL_SIZE) // 2
                y = y - self.drag_offset[1] + (block.height * Layout.CELL_SIZE) // 2
        
        # Convert to board coordinates
        board_x = x - Layout.BOARD_X
        board_y = y - Layout.BOARD_Y
        
        col = board_x // Layout.CELL_SIZE
        row = board_y // Layout.CELL_SIZE
        
        # Adjust for block anchor (top-left of block)
        if self.dragging_block is not None:
            block = self.game.get_block(self.dragging_block)
            if block:
                col -= block.width // 2
                row -= block.height // 2
        
        if 0 <= row < Layout.BOARD_SIZE and 0 <= col < Layout.BOARD_SIZE:
            return (row, col)
        return None
    
    def _is_new_game_button_click(self, pos: Tuple[int, int]) -> bool:
        """Check if position is within new game button."""
        button_x = (Layout.WINDOW_WIDTH - Layout.BUTTON_WIDTH) // 2
        button_rect = pygame.Rect(
            button_x, Layout.BUTTON_Y,
            Layout.BUTTON_WIDTH, Layout.BUTTON_HEIGHT
        )
        return button_rect.collidepoint(pos)
    
    def _update(self) -> None:
        """Update game state."""
        # Future: Handle animations, AI suggestions, etc.
        pass
    
    def _render(self) -> None:
        """Render the game."""
        # Clear screen
        self.screen.fill(Colors.BACKGROUND)
        
        # Draw components
        self._draw_score()
        self._draw_board()
        self._draw_ghost_piece()
        self._draw_blocks()
        self._draw_button()
        
        # Draw game over overlay
        if self.game.is_game_over:
            self._draw_game_over()
        
        pygame.display.flip()
    
    def _draw_score(self) -> None:
        """Draw score display."""
        # Current score
        score_text = self.font_large.render(f"{self.game.score}", True, Colors.TEXT)
        score_rect = score_text.get_rect(centerx=Layout.WINDOW_WIDTH // 2, top=Layout.SCORE_Y)
        self.screen.blit(score_text, score_rect)
        
        # Best score
        best_text = self.font_small.render(f"Best: {self.game.high_score}", True, Colors.TEXT_DIM)
        best_rect = best_text.get_rect(centerx=Layout.WINDOW_WIDTH // 2, top=score_rect.bottom + 5)
        self.screen.blit(best_text, best_rect)
        
        # Combo indicator
        if self.game.combo_streak > 0:
            combo_text = self.font_medium.render(f"Combo x{self.game.combo_streak}", True, Colors.HIGHLIGHT)
            combo_rect = combo_text.get_rect(centerx=Layout.WINDOW_WIDTH // 2, top=best_rect.bottom + 5)
            self.screen.blit(combo_text, combo_rect)
    
    def _draw_board(self) -> None:
        """Draw the game board."""
        # Board background
        board_rect = pygame.Rect(
            Layout.BOARD_X - Layout.BOARD_PADDING // 2,
            Layout.BOARD_Y - Layout.BOARD_PADDING // 2,
            Layout.BOARD_WIDTH + Layout.BOARD_PADDING,
            Layout.BOARD_HEIGHT + Layout.BOARD_PADDING
        )
        pygame.draw.rect(self.screen, Colors.BOARD_BG, board_rect, border_radius=10)
        
        # Draw cells
        for row in range(Layout.BOARD_SIZE):
            for col in range(Layout.BOARD_SIZE):
                self._draw_cell(row, col)
    
    def _draw_cell(self, row: int, col: int) -> None:
        """Draw a single cell."""
        x = Layout.BOARD_X + col * Layout.CELL_SIZE
        y = Layout.BOARD_Y + row * Layout.CELL_SIZE
        
        cell_rect = pygame.Rect(
            x + Layout.CELL_PADDING,
            y + Layout.CELL_PADDING,
            Layout.CELL_SIZE - 2 * Layout.CELL_PADDING,
            Layout.CELL_SIZE - 2 * Layout.CELL_PADDING
        )
        
        if self.game.board.get_cell(row, col) == 1:
            # Filled cell
            pygame.draw.rect(self.screen, Colors.BLOCK_BLUE, cell_rect, border_radius=5)
            # Slight highlight on top-left
            highlight_rect = pygame.Rect(cell_rect.x + 2, cell_rect.y + 2, cell_rect.width - 4, 4)
            pygame.draw.rect(self.screen, (150, 220, 255), highlight_rect, border_radius=2)
        else:
            # Empty cell
            pygame.draw.rect(self.screen, Colors.EMPTY_CELL, cell_rect, border_radius=5)
    
    def _draw_ghost_piece(self) -> None:
        """Draw ghost piece showing where block will be placed."""
        if self.dragging_block is None:
            return
        
        block = self.game.get_block(self.dragging_block)
        if not block:
            return
        
        # Get potential board position
        board_pos = self._screen_to_board_pos(self.mouse_pos)
        if board_pos is None:
            return
        
        row, col = board_pos
        can_place = self.game.can_place(self.dragging_block, board_pos)
        
        # Draw ghost cells
        ghost_color = Colors.VALID_PLACEMENT if can_place else Colors.INVALID_PLACEMENT
        
        ghost_surface = pygame.Surface(
            (Layout.CELL_SIZE - 4, Layout.CELL_SIZE - 4),
            pygame.SRCALPHA
        )
        ghost_surface.fill(ghost_color)
        
        for dr, dc in block.cells:
            r, c = row + dr, col + dc
            if 0 <= r < Layout.BOARD_SIZE and 0 <= c < Layout.BOARD_SIZE:
                x = Layout.BOARD_X + c * Layout.CELL_SIZE + 2
                y = Layout.BOARD_Y + r * Layout.CELL_SIZE + 2
                self.screen.blit(ghost_surface, (x, y))
    
    def _draw_blocks(self) -> None:
        """Draw available blocks in selection area."""
        for i, block in enumerate(self.game.available_blocks):
            if i == self.dragging_block:
                # Draw at mouse position
                x = self.mouse_pos[0] - self.drag_offset[0]
                y = self.mouse_pos[1] - self.drag_offset[1]
            else:
                # Draw in selection area
                x, y = self._get_block_display_pos(i)
            
            self._draw_block(block, x, y)
    
    def _draw_block(self, block: Block, x: int, y: int) -> None:
        """Draw a block at the given position."""
        color = get_block_color(block)
        
        for row in range(block.height):
            for col in range(block.width):
                if block.shape[row, col] == 1:
                    cell_x = x + col * Layout.CELL_SIZE
                    cell_y = y + row * Layout.CELL_SIZE
                    
                    cell_rect = pygame.Rect(
                        cell_x + Layout.CELL_PADDING,
                        cell_y + Layout.CELL_PADDING,
                        Layout.CELL_SIZE - 2 * Layout.CELL_PADDING,
                        Layout.CELL_SIZE - 2 * Layout.CELL_PADDING
                    )
                    
                    pygame.draw.rect(self.screen, color, cell_rect, border_radius=5)
                    
                    # Highlight
                    highlight_rect = pygame.Rect(
                        cell_rect.x + 2, cell_rect.y + 2,
                        cell_rect.width - 4, 4
                    )
                    lighter_color = tuple(min(c + 50, 255) for c in color)
                    pygame.draw.rect(self.screen, lighter_color, highlight_rect, border_radius=2)
    
    def _draw_button(self) -> None:
        """Draw the new game button."""
        button_x = (Layout.WINDOW_WIDTH - Layout.BUTTON_WIDTH) // 2
        button_rect = pygame.Rect(
            button_x, Layout.BUTTON_Y,
            Layout.BUTTON_WIDTH, Layout.BUTTON_HEIGHT
        )
        
        # Check hover
        color = Colors.BUTTON_HOVER if button_rect.collidepoint(self.mouse_pos) else Colors.BUTTON_BG
        
        pygame.draw.rect(self.screen, color, button_rect, border_radius=8)
        
        text = self.font_small.render("New Game", True, Colors.BUTTON_TEXT)
        text_rect = text.get_rect(center=button_rect.center)
        self.screen.blit(text, text_rect)
    
    def _draw_game_over(self) -> None:
        """Draw game over overlay."""
        # Semi-transparent overlay
        overlay = pygame.Surface((Layout.WINDOW_WIDTH, Layout.WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        text = self.font_large.render("GAME OVER", True, Colors.TEXT)
        text_rect = text.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT // 2 - 40))
        self.screen.blit(text, text_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Score: {self.game.score}", True, Colors.TEXT)
        score_rect = score_text.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT // 2 + 10))
        self.screen.blit(score_text, score_rect)
        
        # Instruction
        hint_text = self.font_small.render("Press R or click New Game to restart", True, Colors.TEXT_DIM)
        hint_rect = hint_text.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)


def run_game(ai_assist: bool = False) -> None:
    """
    Start the Block Blast game.
    
    Args:
        ai_assist: Whether to show AI move suggestions
    """
    app = BlockBlastApp(ai_assist=ai_assist)
    app.run()


if __name__ == "__main__":
    run_game()
