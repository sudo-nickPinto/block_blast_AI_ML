# Block Blast Scoring System Reference

> This document serves as the authoritative reference for implementing the Block Blast scoring system.

---

## Base Scoring

| Action | Points |
|--------|--------|
| Clear 1 row or column | 10 points |
| Clear multiple lines simultaneously | 10 × lines × multiplier (bonus) |

---

## Multipliers and Bonuses

### Simultaneous Line Clears
Clearing multiple rows/columns **in a single move** awards bonus points beyond the base:

| Lines Cleared | Estimated Formula |
|---------------|-------------------|
| 1 line | 10 points |
| 2 lines | 10 × 2 × 1.5 = 30 points |
| 3 lines | 10 × 3 × 2.0 = 60 points |
| 4 lines | 10 × 4 × 2.5 = 100 points |
| 5+ lines | Exponential bonus |

> **Note:** The exact multiplier formula needs to be verified through gameplay testing.

---

## Combo System

### Consecutive Turn Combos
- Clearing lines on **consecutive turns** builds a combo streak
- Each consecutive turn with a line clear multiplies points further
- Missing a clear (placing blocks without clearing a line) resets the combo

### Estimated Combo Bonuses

| Combo Streak | Bonus |
|--------------|-------|
| 1st clear | Base points |
| 2nd consecutive | +10 bonus |
| 3rd consecutive | +20 bonus |
| 4th consecutive | +30 bonus |
| N consecutive | +(N-1) × 10 bonus |

---

## Chain Reactions

- **Definition:** When clearing lines causes remaining blocks to create new complete lines
- **Behavior:** Additional clears triggered without extra player moves
- **Scoring:** Chain clears award extra bonus points
- **Implementation Note:** In Block Blast, blocks do NOT fall after clearing (unlike Tetris). Chain reactions occur when a single placement clears multiple intersecting lines.

---

## Special Blocks and Power-Ups

> **Note:** For the base ML training version, we will NOT implement power-ups initially. This keeps the game deterministic for better ML training.

| Power-Up | Effect | Implementation Status |
|----------|--------|----------------------|
| Bombs | Clear larger areas | ❌ Phase 1 (Not implemented) |
| Boosters | Clear entire rows/columns | ❌ Phase 1 (Not implemented) |

---

## Scoring Implementation Code

```python
class ScoringSystem:
    """
    Block Blast scoring implementation.
    
    Reference: SCORING_SYSTEM.md
    """
    
    def __init__(self):
        self.score = 0
        self.combo_streak = 0
        self.high_score = 0
    
    def calculate_clear_score(self, lines_cleared: int) -> int:
        """
        Calculate score for clearing lines.
        
        Args:
            lines_cleared: Number of rows + columns cleared simultaneously
            
        Returns:
            Total points earned for this clear
        """
        if lines_cleared == 0:
            return 0
        
        # Base points: 10 per line
        base_points = lines_cleared * 10
        
        # Multiplier for simultaneous clears
        if lines_cleared == 1:
            multiplier = 1.0
        elif lines_cleared == 2:
            multiplier = 1.5
        elif lines_cleared == 3:
            multiplier = 2.0
        elif lines_cleared == 4:
            multiplier = 2.5
        else:
            # 5+ lines: exponential bonus
            multiplier = 3.0 + (lines_cleared - 5) * 0.5
        
        clear_score = int(base_points * multiplier)
        
        # Combo bonus for consecutive clears
        combo_bonus = self.combo_streak * 10
        
        # Update combo streak
        self.combo_streak += 1
        
        total = clear_score + combo_bonus
        self.score += total
        self.high_score = max(self.high_score, self.score)
        
        return total
    
    def on_placement_no_clear(self):
        """Called when blocks are placed but no lines cleared."""
        self.combo_streak = 0
    
    def reset(self):
        """Reset for new game."""
        self.score = 0
        self.combo_streak = 0
```

---

## Key Implementation Notes

1. **Simultaneous Clears:** When a block placement completes both a row AND a column, both count toward the multiplier.

2. **Combo vs Chain:** 
   - **Combo** = consecutive TURNS with clears
   - **Chain** = multiple clears from ONE placement (intersecting lines)

3. **No Gravity:** Unlike Tetris, blocks in Block Blast do NOT fall down after lines are cleared. The grid simply has empty cells where the cleared line was.

4. **Placement Points:** Some versions award 1 point per cell placed. We will NOT implement this to keep scoring focused on line clears.

---

## Verification Needed

The following values need to be verified by playing the actual game:

- [ ] Exact multiplier values for 2, 3, 4, 5+ line clears
- [ ] Exact combo bonus formula
- [ ] Whether placement itself awards points
- [ ] Maximum possible combo streak
- [ ] Any caps on multipliers

---

## References

- Original Block Blast game (App Store)
- Block Blast community guides
- Gameplay observation and testing
