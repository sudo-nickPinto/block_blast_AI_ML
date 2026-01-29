"""
Terminal-based UI for Block Blast game.

Simple text-based interface for playing without graphics.
"""

import os
import sys
from typing import Optional, Tuple

from blockblast.core.game import Game


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_board(game: Game) -> None:
    """Print the game board to terminal."""
    print(f"\n{'='*40}")
    print(f"  Score: {game.score}  |  Best: {game.high_score}  |  Combo: {game.combo_streak}x")
    print(f"{'='*40}\n")
    
    # Print column numbers
    print("    ", end="")
    for col in range(8):
        print(f" {col} ", end="")
    print("\n   +" + "---" * 8 + "+")
    
    # Print rows
    for row in range(8):
        print(f" {row} |", end="")
        for col in range(8):
            if game.board.get_cell(row, col) == 1:
                print(" █ ", end="")
            else:
                print(" · ", end="")
        print("|")
    
    print("   +" + "---" * 8 + "+\n")


def print_blocks(game: Game) -> None:
    """Print available blocks."""
    print("Available blocks:")
    print("-" * 40)
    
    if not game.available_blocks:
        print("  (none)")
        return
    
    for i, block in enumerate(game.available_blocks):
        print(f"\n  [{i}] {block.name}:")
        for row in block.shape:
            print("      ", end="")
            for cell in row:
                print("█ " if cell else "  ", end="")
            print()


def get_user_input(game: Game) -> Optional[Tuple[int, int, int]]:
    """
    Get user input for block placement.
    
    Returns:
        Tuple of (block_index, row, col) or None if user wants to quit
    """
    while True:
        try:
            user_input = input("\nEnter move (block row col) or 'q' to quit: ").strip().lower()
            
            if user_input == 'q':
                return None
            
            if user_input == 'n':
                return (-1, -1, -1)  # New game signal
            
            parts = user_input.split()
            if len(parts) != 3:
                print("Invalid input. Enter: block_index row col (e.g., '0 3 4')")
                continue
            
            block_index = int(parts[0])
            row = int(parts[1])
            col = int(parts[2])
            
            if block_index < 0 or block_index >= len(game.available_blocks):
                print(f"Invalid block index. Choose 0-{len(game.available_blocks)-1}")
                continue
            
            if not (0 <= row < 8 and 0 <= col < 8):
                print("Row and column must be 0-7")
                continue
            
            return (block_index, row, col)
            
        except ValueError:
            print("Invalid input. Enter numbers only.")
        except KeyboardInterrupt:
            return None


def run_terminal_game(ai_assist: bool = False) -> None:
    """
    Run the terminal-based game.
    
    Args:
        ai_assist: Whether to show AI suggestions (placeholder for now)
    """
    game = Game()
    
    print("\n" + "=" * 50)
    print("        BLOCK BLAST - Terminal Edition")
    print("=" * 50)
    print("\nControls:")
    print("  - Enter: block_index row col (e.g., '0 3 4')")
    print("  - 'n' for new game")
    print("  - 'q' to quit")
    print("\n")
    
    while True:
        clear_screen()
        print_board(game)
        print_blocks(game)
        
        if game.is_game_over:
            print("\n" + "!" * 40)
            print(f"  GAME OVER! Final Score: {game.score}")
            print("!" * 40)
            print("\nPress 'n' for new game or 'q' to quit")
            
            user_input = get_user_input(game)
            if user_input is None:
                break
            if user_input == (-1, -1, -1):
                game.new_game()
                continue
        
        move = get_user_input(game)
        
        if move is None:
            print("\nThanks for playing!")
            break
        
        if move == (-1, -1, -1):
            game.new_game()
            continue
        
        block_index, row, col = move
        result = game.place_block(block_index, (row, col))
        
        if not result.success:
            print(f"\nInvalid move: {result.error_message}")
            input("Press Enter to continue...")
        else:
            if result.clear_result and result.clear_result.total_lines > 0:
                print(f"\n✓ Cleared {result.clear_result.total_lines} lines!")
                if result.score_event:
                    print(f"  +{result.score_event.total_points} points")
                input("Press Enter to continue...")


if __name__ == "__main__":
    run_terminal_game()
