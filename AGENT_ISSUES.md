# Block Blast AI/ML - GitHub Issues for Copilot Agent

> **Purpose:** This document contains pre-written GitHub Issues that can be assigned to GitHub Copilot Coding Agent for autonomous development.
>
> **How to Use:**
> 1. Create a new Issue in the GitHub repository
> 2. Copy the content from one of the sections below
> 3. Assign the issue to Copilot (@copilot)
> 4. Copilot will create a PR with the implementation
> 5. Review, test, and merge the PR
> 6. Proceed to the next issue

---

## Issue #1: Core Game Engine - Board and Blocks

### Title
`[Phase 1.1] Implement core game engine: Board, Blocks, and basic game logic`

### Description
Implement the foundational game engine for Block Blast.

**Requirements:**
1. Create `blockblast/core/board.py`:
   - 8x8 grid using NumPy
   - `can_place(block, position)` - check if placement is valid
   - `place(block, position)` - place block on board
   - `check_lines()` - find complete rows/columns
   - `clear_lines()` - remove complete lines
   - `is_game_over(blocks)` - check if any block can be placed
   - `get_state()` - return board as array for ML
   - `reset()` - clear the board

2. Create `blockblast/core/blocks.py`:
   - Define ALL block shapes from the original game (see SYSTEM_DESIGN.md)
   - `Block` class with shape, cells, name attributes
   - `BlockGenerator` class to generate 3 random blocks per turn
   - Include: dots, I-pieces (2-5 length), L-pieces, T-pieces, S/Z pieces, squares (2x2, 3x3)

3. Create `blockblast/core/game.py`:
   - `Game` class managing overall game state
   - Track current blocks, score, game over state
   - `new_game()`, `place_block()`, `get_valid_placements()`

**Acceptance Criteria:**
- [ ] All block shapes defined and tested
- [ ] Board correctly detects and clears complete lines
- [ ] Game over detection works correctly
- [ ] Unit tests pass with >90% coverage

**Reference Documents:**
- `SYSTEM_DESIGN.md` - Section 3: Core Components
- `SCORING_SYSTEM.md` - Scoring rules

---

## Issue #2: Scoring System Implementation

### Title
`[Phase 1.2] Implement Block Blast scoring system with combos and multipliers`

### Description
Implement the complete scoring system as documented in SCORING_SYSTEM.md.

**Requirements:**
1. Create `blockblast/core/scoring.py`:
   - Base scoring: 10 points per line cleared
   - Simultaneous clear multipliers (see SCORING_SYSTEM.md)
   - Combo system for consecutive turns with clears
   - Score tracking and high score

2. Integrate with `Game` class:
   - Update score after each placement
   - Track combo streak
   - Reset combo on placement without clear

**Acceptance Criteria:**
- [ ] Single line clear awards 10 points
- [ ] Multiple simultaneous clears apply multiplier
- [ ] Combo streak increases bonus
- [ ] Combo resets when no lines cleared
- [ ] High score tracked correctly
- [ ] All scoring tests pass

**Reference Documents:**
- `SCORING_SYSTEM.md` - Complete scoring reference

---

## Issue #3: Pygame User Interface

### Title
`[Phase 1.3] Create Pygame UI matching original Block Blast design`

### Description
Build a cross-platform Pygame UI that closely matches the original Block Blast game.

**Requirements:**
1. Create `blockblast/ui/app.py`:
   - Main game window (800x700 or similar)
   - Game loop with event handling
   - Render board, blocks, score

2. Create `blockblast/ui/board_view.py`:
   - 8x8 grid rendering
   - Cell colors matching original (dark background, colored filled cells)
   - Highlight valid placements on hover

3. Create `blockblast/ui/block_view.py`:
   - Render 3 available blocks below board
   - Drag-and-drop functionality
   - Ghost preview when dragging over board

4. UI Elements:
   - Score display (current + high score)
   - Combo/streak indicator
   - New Game button
   - AI Assist toggle (placeholder for Phase 3)

**Visual Style:**
- Dark theme (dark blue/purple background)
- Bright colored blocks (blue, orange, green, etc.)
- Clean, modern aesthetic
- No audio required

**Acceptance Criteria:**
- [ ] Game is fully playable with mouse
- [ ] Drag-and-drop works smoothly
- [ ] Score updates correctly
- [ ] Game over screen displays
- [ ] Runs on macOS, Windows, Linux

**Reference Documents:**
- `SYSTEM_DESIGN.md` - Section 7: User Interface

---

## Issue #4: CLI and Package Structure

### Title
`[Phase 1.4] Create CLI entry point and package structure`

### Description
Set up the Python package structure and command-line interface.

**Requirements:**
1. Create `blockblast/__init__.py` and `blockblast/__main__.py`
2. Create `setup.py` or `pyproject.toml` for installation
3. Create `requirements.txt` with dependencies:
   - pygame>=2.5.0
   - numpy>=1.24.0
   - (pytorch and gymnasium for later phases)

4. CLI Commands:
   ```bash
   python -m blockblast play          # Start GUI game
   python -m blockblast play --terminal  # Terminal mode (optional)
   python -m blockblast --version     # Show version
   ```

**Acceptance Criteria:**
- [ ] `pip install -e .` works
- [ ] `python -m blockblast play` launches game
- [ ] Package imports work correctly
- [ ] README installation instructions work

---

## Issue #5: Unit Tests for Core Game

### Title
`[Phase 1.5] Comprehensive unit tests for game logic`

### Description
Create thorough unit tests for all core game components.

**Requirements:**
1. Create `tests/test_board.py`:
   - Test empty board initialization
   - Test block placement validation
   - Test line detection (rows, columns, both)
   - Test line clearing
   - Test game over detection

2. Create `tests/test_blocks.py`:
   - Test all block shapes are valid
   - Test block generator randomness
   - Test block cell positions

3. Create `tests/test_scoring.py`:
   - Test base scoring
   - Test multipliers for 1-5+ lines
   - Test combo streak
   - Test combo reset

4. Create `tests/test_game.py`:
   - Test full game flow
   - Test new game reset
   - Test edge cases

**Acceptance Criteria:**
- [ ] All tests pass
- [ ] Coverage >90% for core modules
- [ ] Edge cases covered
- [ ] Tests run with `pytest tests/`

---

## Issue #6: ML Environment (Gymnasium)

### Title
`[Phase 2.1] Create Gymnasium environment for ML training`

### Description
Implement an OpenAI Gymnasium-compatible environment for reinforcement learning.

**Requirements:**
1. Create `blockblast/ai/environment.py`:
   - `BlockBlastEnv` class extending `gymnasium.Env`
   - Observation space: board (8x8) + blocks (3x5x5) + metadata
   - Action space: Discrete(192) = 3 blocks × 64 positions
   - Reward function (see SYSTEM_DESIGN.md Section 6.4)

2. Methods:
   - `reset()` - start new game
   - `step(action)` - execute action, return (obs, reward, done, truncated, info)
   - `render()` - optional visualization
   - `get_valid_actions()` - mask invalid actions

**Acceptance Criteria:**
- [ ] Environment passes Gymnasium API checks
- [ ] Random agent can play games
- [ ] Reward function encourages line clears
- [ ] Invalid actions handled correctly

**Reference Documents:**
- `SYSTEM_DESIGN.md` - Section 6: Machine Learning System

---

## Issue #7: DQN Neural Network

### Title
`[Phase 2.2] Implement Deep Q-Network architecture`

### Description
Create the neural network for the DQN agent.

**Requirements:**
1. Create `blockblast/ai/network.py`:
   - CNN encoder for board state
   - CNN encoder for block shapes
   - Combined MLP for Q-value prediction
   - Output: Q-values for 192 actions

2. Create `blockblast/ai/agent.py`:
   - `DQNAgent` class
   - Epsilon-greedy action selection
   - Experience replay buffer
   - Target network with periodic updates

**Acceptance Criteria:**
- [ ] Network accepts correct input shapes
- [ ] Forward pass produces 192 Q-values
- [ ] Agent can select actions
- [ ] Replay buffer stores transitions

**Reference Documents:**
- `SYSTEM_DESIGN.md` - Section 6.2: Neural Network Architecture

---

## Issue #8: Training Pipeline

### Title
`[Phase 2.3] Build complete training pipeline`

### Description
Implement the training loop for running overnight.

**Requirements:**
1. Create `blockblast/ai/trainer.py`:
   - Training loop with configurable episodes
   - Checkpointing every N episodes
   - Logging (tensorboard or CSV)
   - Resume from checkpoint

2. CLI Integration:
   ```bash
   python -m blockblast train --episodes 1000000 --checkpoint-every 10000
   python -m blockblast train --resume checkpoints/model_500000.pt
   ```

3. Create `train_overnight.sh` script for background training

**Acceptance Criteria:**
- [ ] Training runs without errors
- [ ] Checkpoints saved correctly
- [ ] Training can resume from checkpoint
- [ ] Logs show progress (loss, score, epsilon)

---

## Issue #9: AI Move Suggestion UI

### Title
`[Phase 3.1] Integrate trained model with UI for move suggestions`

### Description
Add AI assistance to the game UI.

**Requirements:**
1. Create `blockblast/ai/evaluator.py`:
   - Load trained model
   - `suggest_move(state)` - return best action with confidence
   - `get_top_moves(state, n)` - return top N moves

2. Update UI:
   - Toggle for AI assist mode
   - Highlight suggested placement on board
   - Show confidence score
   - Show alternative moves (optional)

**Acceptance Criteria:**
- [ ] AI suggestions display correctly
- [ ] Suggestions update in real-time
- [ ] User can still make their own moves
- [ ] Performance is smooth (<100ms per suggestion)

---

## Issue #10: Documentation and Polish

### Title
`[Phase 3.2] Final documentation, testing, and polish`

### Description
Complete documentation and final testing.

**Requirements:**
1. Update README with:
   - Final installation instructions
   - Usage examples
   - Screenshots/GIFs of gameplay
   - Training results and metrics

2. Code cleanup:
   - Add docstrings to all public methods
   - Type hints throughout
   - Remove dead code

3. Final testing:
   - Integration tests
   - Cross-platform testing
   - Performance profiling

**Acceptance Criteria:**
- [ ] README is complete and accurate
- [ ] Code passes linting (flake8/black)
- [ ] All tests pass on macOS, Windows, Linux
- [ ] Game runs smoothly

---

## Quick Reference: Issue Order

| Order | Issue | Dependency | Est. Time |
|-------|-------|------------|-----------|
| 1 | Core Game Engine | None | 2-3 hours |
| 2 | Scoring System | Issue #1 | 1 hour |
| 3 | Pygame UI | Issues #1, #2 | 3-4 hours |
| 4 | CLI & Package | Issues #1-3 | 1 hour |
| 5 | Unit Tests | Issues #1-4 | 2 hours |
| 6 | ML Environment | Issue #1 | 2 hours |
| 7 | DQN Network | Issue #6 | 2-3 hours |
| 8 | Training Pipeline | Issues #6, #7 | 2-3 hours |
| 9 | AI Suggestion UI | Issues #3, #7 | 2 hours |
| 10 | Documentation | All | 2 hours |

---

## Notes for Copilot Agent

When working on these issues:

1. **Read reference documents first** - SYSTEM_DESIGN.md and SCORING_SYSTEM.md contain detailed specifications
2. **Write tests alongside code** - Don't skip testing
3. **Follow Python best practices** - Type hints, docstrings, PEP 8
4. **Keep commits atomic** - One logical change per commit
5. **Update README** as features are added
