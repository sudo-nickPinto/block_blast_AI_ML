"""
Scoring system for Block Blast game.

Implements the scoring rules as documented in SCORING_SYSTEM.md:
- Base points: 10 per line cleared
- Multipliers for simultaneous clears
- Combo bonuses for consecutive turns with clears
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ScoreEvent:
    """Details about a scoring event."""
    lines_cleared: int
    base_points: int
    multiplier: float
    clear_score: int
    combo_bonus: int
    total_points: int
    new_streak: int


class ScoringSystem:
    """
    Block Blast scoring system.
    
    Scoring rules (from SCORING_SYSTEM.md):
    - Base: 10 points per line cleared
    - Simultaneous clear multipliers:
        - 1 line: 1.0x
        - 2 lines: 1.5x (30 points)
        - 3 lines: 2.0x (60 points)
        - 4 lines: 2.5x (100 points)
        - 5+ lines: 3.0x + 0.5 per additional line
    - Combo: +10 points per consecutive turn with clears
    
    Attributes:
        score: Current total score
        combo_streak: Number of consecutive turns with line clears
        high_score: Best score achieved this session
    """
    
    # Base points per line
    BASE_POINTS_PER_LINE = 10
    
    # Multipliers for simultaneous clears
    MULTIPLIERS = {
        1: 1.0,
        2: 1.5,
        3: 2.0,
        4: 2.5,
    }
    
    # Combo bonus per streak
    COMBO_BONUS_PER_STREAK = 10
    
    def __init__(self, initial_score: int = 0):
        """
        Initialize the scoring system.
        
        Args:
            initial_score: Starting score (default 0)
        """
        self.score = initial_score
        self.combo_streak = 0
        self.high_score = initial_score
        self._history: list[ScoreEvent] = []
    
    def get_multiplier(self, lines_cleared: int) -> float:
        """
        Get the score multiplier for clearing lines.
        
        Args:
            lines_cleared: Number of lines cleared simultaneously
            
        Returns:
            Multiplier value
        """
        if lines_cleared <= 0:
            return 0.0
        
        if lines_cleared in self.MULTIPLIERS:
            return self.MULTIPLIERS[lines_cleared]
        else:
            # 5+ lines: 3.0 base + 0.5 per additional line beyond 5
            return 3.0 + (lines_cleared - 5) * 0.5
    
    def calculate_clear_score(self, lines_cleared: int) -> ScoreEvent:
        """
        Calculate and apply score for clearing lines.
        
        This method:
        1. Calculates base points
        2. Applies simultaneous clear multiplier
        3. Adds combo bonus
        4. Updates total score and streak
        
        Args:
            lines_cleared: Number of lines cleared (rows + columns)
            
        Returns:
            ScoreEvent with detailed breakdown
        """
        if lines_cleared <= 0:
            # No lines cleared - reset combo
            self.combo_streak = 0
            return ScoreEvent(
                lines_cleared=0,
                base_points=0,
                multiplier=0.0,
                clear_score=0,
                combo_bonus=0,
                total_points=0,
                new_streak=0
            )
        
        # Calculate base points
        base_points = lines_cleared * self.BASE_POINTS_PER_LINE
        
        # Get multiplier
        multiplier = self.get_multiplier(lines_cleared)
        
        # Calculate clear score (base × multiplier)
        clear_score = int(base_points * multiplier)
        
        # Calculate combo bonus
        combo_bonus = self.combo_streak * self.COMBO_BONUS_PER_STREAK
        
        # Total points for this action
        total_points = clear_score + combo_bonus
        
        # Update state
        self.score += total_points
        self.combo_streak += 1
        self.high_score = max(self.high_score, self.score)
        
        event = ScoreEvent(
            lines_cleared=lines_cleared,
            base_points=base_points,
            multiplier=multiplier,
            clear_score=clear_score,
            combo_bonus=combo_bonus,
            total_points=total_points,
            new_streak=self.combo_streak
        )
        
        self._history.append(event)
        return event
    
    def on_placement_no_clear(self) -> None:
        """
        Called when blocks are placed but no lines were cleared.
        Resets the combo streak.
        """
        self.combo_streak = 0
    
    def reset(self) -> None:
        """Reset scoring for a new game (preserves high score)."""
        self.score = 0
        self.combo_streak = 0
        self._history.clear()
    
    def full_reset(self) -> None:
        """Full reset including high score."""
        self.reset()
        self.high_score = 0
    
    def get_history(self) -> list[ScoreEvent]:
        """Get scoring history for current game."""
        return self._history.copy()
    
    def __str__(self) -> str:
        return f"Score: {self.score} | Combo: {self.combo_streak}x | Best: {self.high_score}"
    
    def __repr__(self) -> str:
        return f"ScoringSystem(score={self.score}, streak={self.combo_streak}, high={self.high_score})"


# ============================================================================
# Scoring calculation examples (for reference/testing)
# ============================================================================

def calculate_example_scores():
    """
    Example score calculations for verification.
    
    Single line clear:
        10 × 1.0 = 10 points
        
    Double line clear (2 lines at once):
        10 × 2 × 1.5 = 30 points
        
    Triple line clear (3 lines at once):
        10 × 3 × 2.0 = 60 points
        
    Quad line clear (4 lines at once):
        10 × 4 × 2.5 = 100 points
        
    5 lines at once:
        10 × 5 × 3.0 = 150 points
        
    With combo (3rd consecutive turn clearing 2 lines):
        30 (clear) + 20 (combo: 2×10) = 50 points
    """
    scorer = ScoringSystem()
    
    examples = [
        ("Single line", 1),
        ("Double line", 2),
        ("Triple line", 3),
        ("Quad line", 4),
        ("5 lines", 5),
    ]
    
    results = []
    for name, lines in examples:
        scorer.reset()
        event = scorer.calculate_clear_score(lines)
        results.append(f"{name}: {event.total_points} pts (base={event.base_points}, mult={event.multiplier}x)")
    
    # Combo example
    scorer.reset()
    scorer.calculate_clear_score(1)  # Turn 1: streak becomes 1
    scorer.calculate_clear_score(2)  # Turn 2: streak becomes 2, +10 combo
    event = scorer.calculate_clear_score(2)  # Turn 3: streak becomes 3, +20 combo
    results.append(f"Turn 3 with combo: {event.total_points} pts (clear={event.clear_score}, combo={event.combo_bonus})")
    
    return results


if __name__ == "__main__":
    # Print example calculations
    for result in calculate_example_scores():
        print(result)
