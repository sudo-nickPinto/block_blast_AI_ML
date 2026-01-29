# 🏗️ System Design Document

## Block Blast AI - Technical Architecture

**Version:** 1.0  
**Last Updated:** January 29, 2026  
**Author:** Development Team

---

## 📋 Table of Contents

1. [Overview](#1-overview)
2. [System Architecture](#2-system-architecture)
3. [Core Components](#3-core-components)
4. [Data Models](#4-data-models)
5. [Game Logic](#5-game-logic)
6. [Machine Learning System](#6-machine-learning-system)
7. [User Interface](#7-user-interface)
8. [API Design](#8-api-design)
9. [Testing Strategy](#9-testing-strategy)
10. [Deployment](#10-deployment)

---

## 1. Overview

### 1.1 Purpose

Build an AI-powered Block Blast game that:
- Replicates the original game mechanics exactly
- Trains a neural network to play optimally
- Provides real-time move suggestions to human players

### 1.2 Scope

| In Scope | Out of Scope |
|----------|--------------|
| 8x8 grid gameplay | Multiplayer support |
| All standard block types | Online leaderboards |
| Scoring with combos | Mobile app deployment |
| ML training pipeline | Monetization features |
| Move suggestion system | Social features |

### 1.3 Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│                    Technology Stack                      │
├─────────────────────────────────────────────────────────┤
│  Frontend UI     │  Pygame 2.5+ / Web (Optional)        │
│  Game Engine     │  Python 3.10+                        │
│  ML Framework    │  PyTorch 2.0+                        │
│  RL Library      │  Stable-Baselines3 / Custom DQN     │
│  Environment     │  OpenAI Gymnasium                    │
│  Data Storage    │  SQLite / JSON files                 │
│  Testing         │  pytest + hypothesis                 │
│  CI/CD           │  GitHub Actions                      │
└─────────────────────────────────────────────────────────┘
```

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Block Blast AI System                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐        │
│   │              │     │              │     │              │        │
│   │   User UI    │────▶│  Game Core   │────▶│   AI Agent   │        │
│   │   (Pygame)   │     │   (Python)   │     │  (PyTorch)   │        │
│   │              │◀────│              │◀────│              │        │
│   └──────────────┘     └──────────────┘     └──────────────┘        │
│          │                    │                    │                 │
│          │                    │                    │                 │
│          ▼                    ▼                    ▼                 │
│   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐        │
│   │   Assets     │     │  Game State  │     │   Models     │        │
│   │  (Images,    │     │   (JSON)     │     │ (Checkpoints)│        │
│   │   Sounds)    │     │              │     │              │        │
│   └──────────────┘     └──────────────┘     └──────────────┘        │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 Component Interaction Flow

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  User   │    │   UI    │    │  Game   │    │   AI    │    │ Neural  │
│  Input  │───▶│ Handler │───▶│  Logic  │───▶│  Agent  │───▶│ Network │
└─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
                    │              │              │              │
                    │              │              │              │
                    ▼              ▼              ▼              ▼
              ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
              │ Render  │    │  State  │    │ Action  │    │  Q-Val  │
              │  Frame  │    │ Update  │    │ Select  │    │  Calc   │
              └─────────┘    └─────────┘    └─────────┘    └─────────┘
```

---

## 3. Core Components

### 3.1 Board Module (`core/board.py`)

```python
class Board:
    """
    Manages the 8x8 game grid.
    
    Attributes:
        grid: 8x8 numpy array (0 = empty, 1 = filled)
        size: Tuple of (rows, cols) = (8, 8)
    
    Methods:
        can_place(block, position) -> bool
        place(block, position) -> int  # Returns cells placed
        check_lines() -> List[int]  # Returns cleared line indices
        clear_lines(indices) -> int  # Returns cells cleared
        is_game_over(available_blocks) -> bool
        get_state() -> np.ndarray  # For ML input
        reset() -> None
    """
```

**Key Design Decisions:**
- Use NumPy for efficient array operations
- Immutable operations return new state (for RL replay buffer)
- Coordinate system: (0,0) is top-left

### 3.2 Blocks Module (`core/blocks.py`)

```python
class Block:
    """
    Represents a placeable block shape.
    
    Attributes:
        shape: 2D numpy array defining the block
        cells: List of (row, col) offsets from anchor point
        size: (height, width) of bounding box
        name: Human-readable identifier
    """

class BlockGenerator:
    """
    Generates random blocks according to Block Blast distribution.
    
    Methods:
        generate_three() -> Tuple[Block, Block, Block]
        get_all_blocks() -> List[Block]
    """
```

**Block Definitions:**

```python
BLOCK_SHAPES = {
    # Single cells
    "dot": [[1]],
    
    # Lines
    "i2": [[1, 1]],
    "i3": [[1, 1, 1]],
    "i4": [[1, 1, 1, 1]],
    "i5": [[1, 1, 1, 1, 1]],
    "i2v": [[1], [1]],
    "i3v": [[1], [1], [1]],
    "i4v": [[1], [1], [1], [1]],
    "i5v": [[1], [1], [1], [1], [1]],
    
    # Squares
    "square2": [[1, 1], [1, 1]],
    "square3": [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
    
    # L-shapes (4 rotations each)
    "l3": [[1, 0], [1, 0], [1, 1]],
    "l3_90": [[1, 1, 1], [1, 0, 0]],
    "l3_180": [[1, 1], [0, 1], [0, 1]],
    "l3_270": [[0, 0, 1], [1, 1, 1]],
    
    # T-shapes
    "t3": [[1, 1, 1], [0, 1, 0]],
    "t3_90": [[0, 1], [1, 1], [0, 1]],
    "t3_180": [[0, 1, 0], [1, 1, 1]],
    "t3_270": [[1, 0], [1, 1], [1, 0]],
    
    # S/Z shapes
    "s2": [[0, 1, 1], [1, 1, 0]],
    "z2": [[1, 1, 0], [0, 1, 1]],
    
    # Big L
    "big_l": [[1, 0, 0], [1, 0, 0], [1, 1, 1]],
    # ... more rotations
}
```

### 3.3 Scoring Module (`core/scoring.py`)

```python
class ScoreManager:
    """
    Calculates scores following Block Blast rules.
    
    Attributes:
        score: Current total score
        combo_streak: Consecutive turns with line clears
        high_score: Best score achieved
    
    Methods:
        add_placement_score(cells_placed: int) -> int
        add_clear_score(lines_cleared: int) -> int
        reset_streak() -> None
        get_multiplier(lines: int) -> float
    """
```

**Scoring Formula (Estimated - needs verification):**

```python
def calculate_clear_score(lines_cleared: int, streak: int) -> int:
    """
    Calculate score for clearing lines.
    
    Base points per line: 10
    Combo multiplier:
        - 1 line: 1.0x
        - 2 lines: 1.5x (30 points)
        - 3 lines: 2.0x (60 points)
        - 4 lines: 2.5x (100 points)
        - 5+ lines: 3.0x + 0.5 per additional line
    
    Streak bonus: +10 per consecutive turn with clears
    """
    base_points = lines_cleared * 10
    
    multipliers = {1: 1.0, 2: 1.5, 3: 2.0, 4: 2.5}
    multiplier = multipliers.get(lines_cleared, 3.0 + 0.5 * (lines_cleared - 5))
    
    combo_score = int(base_points * multiplier)
    streak_bonus = streak * 10
    
    return combo_score + streak_bonus
```

### 3.4 Game Module (`core/game.py`)

```python
class Game:
    """
    Main game controller.
    
    Attributes:
        board: Board instance
        current_blocks: List of 3 available blocks
        score_manager: ScoreManager instance
        game_over: Boolean flag
    
    Methods:
        new_game() -> None
        place_block(block_index: int, position: Tuple[int, int]) -> PlaceResult
        get_valid_placements(block: Block) -> List[Tuple[int, int]]
        get_state() -> GameState
        step(action: Action) -> Tuple[GameState, reward, done, info]
    """
```

---

## 4. Data Models

### 4.1 Game State

```python
@dataclass
class GameState:
    """Complete game state for ML and serialization."""
    board: np.ndarray           # 8x8 grid
    available_blocks: List[Block]  # 0-3 blocks available
    blocks_placed_this_turn: int   # 0-3
    score: int
    streak: int
    game_over: bool
    
    def to_tensor(self) -> torch.Tensor:
        """Convert to neural network input format."""
        # Board: 8x8 = 64 features
        # Each block: 5x5 max = 25 features (padded)
        # 3 blocks = 75 features
        # Total: 64 + 75 + meta = ~150 features
        pass
```

### 4.2 Action Space

```python
@dataclass
class Action:
    """
    Represents a player action.
    
    Action space size: 3 blocks × 8 rows × 8 cols = 192 possible actions
    (Many will be invalid depending on board state)
    """
    block_index: int  # 0, 1, or 2
    row: int          # 0-7
    col: int          # 0-7
    
    def to_index(self) -> int:
        """Convert to flat action index for neural network."""
        return self.block_index * 64 + self.row * 8 + self.col
    
    @staticmethod
    def from_index(index: int) -> 'Action':
        """Convert from flat action index."""
        block_index = index // 64
        remainder = index % 64
        row = remainder // 8
        col = remainder % 8
        return Action(block_index, row, col)
```

### 4.3 Placement Result

```python
@dataclass
class PlaceResult:
    """Result of placing a block."""
    success: bool
    cells_placed: int
    lines_cleared: int
    score_gained: int
    new_blocks_given: bool
    game_over: bool
```

---

## 5. Game Logic

### 5.1 Game Flow State Machine

```
                    ┌─────────────┐
                    │    START    │
                    └──────┬──────┘
                           │
                           ▼
                    ┌─────────────┐
           ┌───────│  NEW TURN   │◀──────────────────┐
           │       │ (3 blocks)  │                   │
           │       └──────┬──────┘                   │
           │              │                          │
           │              ▼                          │
           │       ┌─────────────┐                   │
           │       │   WAITING   │                   │
           │       │  FOR INPUT  │                   │
           │       └──────┬──────┘                   │
           │              │                          │
           │              ▼                          │
           │       ┌─────────────┐     Invalid       │
           │       │   VALIDATE  │────────┐          │
           │       │  PLACEMENT  │        │          │
           │       └──────┬──────┘        │          │
           │              │ Valid         │          │
           │              ▼               ▼          │
           │       ┌─────────────┐  ┌──────────┐    │
           │       │   PLACE     │  │  REJECT  │    │
           │       │   BLOCK     │  │  (error) │    │
           │       └──────┬──────┘  └──────────┘    │
           │              │                          │
           │              ▼                          │
           │       ┌─────────────┐                   │
           │       │   CHECK     │                   │
           │       │   LINES     │                   │
           │       └──────┬──────┘                   │
           │              │                          │
           │    ┌─────────┴─────────┐               │
           │    │                   │               │
           │    ▼                   ▼               │
           │ ┌─────────┐      ┌─────────┐          │
           │ │  CLEAR  │      │   NO    │          │
           │ │  LINES  │      │ CLEARS  │          │
           │ └────┬────┘      └────┬────┘          │
           │      │                │               │
           │      └───────┬────────┘               │
           │              │                         │
           │              ▼                         │
           │       ┌─────────────┐                  │
           │       │   UPDATE    │                  │
           │       │   SCORE     │                  │
           │       └──────┬──────┘                  │
           │              │                         │
           │              ▼                         │
           │       ┌─────────────┐   More blocks    │
           │       │  BLOCKS     │──────────────────┘
           │       │  REMAINING? │
           │       └──────┬──────┘
           │              │ None left
           │              ▼
           │       ┌─────────────┐
           │       │  CAN PLACE  │───Yes────────────┘
           │       │  ANY BLOCK? │   (new turn)
           │       └──────┬──────┘
           │              │ No
           │              ▼
           │       ┌─────────────┐
           └──────▶│  GAME OVER  │
                   └─────────────┘
```

### 5.2 Line Clearing Algorithm

```python
def check_and_clear_lines(board: np.ndarray) -> Tuple[np.ndarray, int]:
    """
    Check for complete lines and clear them.
    
    Algorithm:
    1. Find all complete rows (all cells filled)
    2. Find all complete columns (all cells filled)
    3. Clear all marked cells simultaneously
    4. Return count of lines cleared
    
    Note: Cells at intersections only count once
    """
    rows_to_clear = []
    cols_to_clear = []
    
    # Check rows
    for i in range(8):
        if np.all(board[i, :] == 1):
            rows_to_clear.append(i)
    
    # Check columns
    for j in range(8):
        if np.all(board[:, j] == 1):
            cols_to_clear.append(j)
    
    # Clear simultaneously
    new_board = board.copy()
    for row in rows_to_clear:
        new_board[row, :] = 0
    for col in cols_to_clear:
        new_board[:, col] = 0
    
    lines_cleared = len(rows_to_clear) + len(cols_to_clear)
    return new_board, lines_cleared
```

### 5.3 Valid Placement Detection

```python
def get_valid_placements(board: np.ndarray, block: Block) -> List[Tuple[int, int]]:
    """
    Find all valid positions where a block can be placed.
    
    A placement is valid if:
    1. Block fits within board boundaries
    2. All block cells land on empty board cells
    """
    valid = []
    block_h, block_w = block.shape.shape
    
    for row in range(9 - block_h):
        for col in range(9 - block_w):
            if can_place(board, block, (row, col)):
                valid.append((row, col))
    
    return valid

def can_place(board: np.ndarray, block: Block, pos: Tuple[int, int]) -> bool:
    """Check if block can be placed at position."""
    row, col = pos
    for dr, dc in block.cells:
        r, c = row + dr, col + dc
        if r < 0 or r >= 8 or c < 0 or c >= 8:
            return False
        if board[r, c] == 1:
            return False
    return True
```

---

## 6. Machine Learning System

### 6.1 Environment Design (Gymnasium API)

```python
class BlockBlastEnv(gymnasium.Env):
    """
    OpenAI Gymnasium environment for Block Blast.
    
    Observation Space:
        - Board state: 8x8 binary grid
        - Available blocks: 3 × 5x5 binary grids (padded)
        - Metadata: score, streak, blocks_remaining
        
    Action Space:
        - Discrete(192): 3 blocks × 64 positions
        
    Rewards:
        - Placement: +0.1 per cell placed
        - Line clear: +1.0 per line
        - Combo bonus: +0.5 per additional simultaneous line
        - Game over: -10.0
        - Invalid move: -1.0
    """
    
    def __init__(self):
        super().__init__()
        self.observation_space = spaces.Dict({
            'board': spaces.Box(0, 1, shape=(8, 8), dtype=np.int8),
            'blocks': spaces.Box(0, 1, shape=(3, 5, 5), dtype=np.int8),
            'meta': spaces.Box(0, 1e6, shape=(3,), dtype=np.float32)
        })
        self.action_space = spaces.Discrete(192)
        self.game = Game()
    
    def step(self, action: int) -> Tuple[dict, float, bool, bool, dict]:
        """Execute action and return new state."""
        pass
    
    def reset(self) -> Tuple[dict, dict]:
        """Reset environment to initial state."""
        pass
    
    def render(self) -> None:
        """Render current state (optional)."""
        pass
```

### 6.2 Neural Network Architecture

```python
class BlockBlastDQN(nn.Module):
    """
    Deep Q-Network for Block Blast.
    
    Architecture:
        Input Layer:
            - Board: 8×8 → CNN → features
            - Blocks: 3×5×5 → CNN → features
            - Meta: 3 values → Dense → features
        
        Shared Layers:
            - Combined features → Dense(256) → ReLU
            - Dense(256) → ReLU
            - Dense(128) → ReLU
        
        Output:
            - Dense(192) → Q-values for each action
    """
    
    def __init__(self):
        super().__init__()
        
        # Board encoder
        self.board_conv = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(64 * 8 * 8, 128)
        )
        
        # Block encoder (shared weights for all 3 blocks)
        self.block_conv = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(16 * 5 * 5, 32)
        )
        
        # Combined processing
        self.fc = nn.Sequential(
            nn.Linear(128 + 32*3 + 3, 256),
            nn.ReLU(),
            nn.Linear(256, 256),
            nn.ReLU(),
            nn.Linear(256, 192)  # Q-value for each action
        )
    
    def forward(self, board, blocks, meta):
        board_features = self.board_conv(board)
        block_features = [self.block_conv(b) for b in blocks]
        combined = torch.cat([board_features] + block_features + [meta], dim=1)
        return self.fc(combined)
```

### 6.3 Training Algorithm

```python
class DQNTrainer:
    """
    Deep Q-Network trainer with experience replay and target network.
    
    Hyperparameters:
        - Learning rate: 1e-4
        - Discount factor (gamma): 0.99
        - Epsilon (exploration): 1.0 → 0.01 over 100k steps
        - Replay buffer size: 100,000
        - Batch size: 64
        - Target network update: every 1000 steps
        - Episodes: 1,000,000+
    """
    
    def __init__(self, env, config):
        self.env = env
        self.policy_net = BlockBlastDQN()
        self.target_net = BlockBlastDQN()
        self.target_net.load_state_dict(self.policy_net.state_dict())
        
        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=1e-4)
        self.replay_buffer = ReplayBuffer(capacity=100000)
        self.epsilon = 1.0
        self.epsilon_decay = 0.99999
        self.epsilon_min = 0.01
        self.gamma = 0.99
        self.batch_size = 64
        
    def train(self, num_episodes: int):
        """Main training loop."""
        for episode in range(num_episodes):
            state = self.env.reset()
            total_reward = 0
            
            while True:
                # Epsilon-greedy action selection
                action = self.select_action(state)
                
                # Execute action
                next_state, reward, done, _, info = self.env.step(action)
                
                # Store transition
                self.replay_buffer.push(state, action, reward, next_state, done)
                
                # Learn from replay buffer
                if len(self.replay_buffer) >= self.batch_size:
                    self.learn()
                
                total_reward += reward
                state = next_state
                
                if done:
                    break
            
            # Update epsilon
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
            
            # Logging
            if episode % 100 == 0:
                self.log_progress(episode, total_reward)
            
            # Checkpoint
            if episode % 10000 == 0:
                self.save_checkpoint(episode)
```

### 6.4 Reward Function Design

```python
def calculate_reward(
    cells_placed: int,
    lines_cleared: int,
    game_over: bool,
    invalid_move: bool
) -> float:
    """
    Calculate reward for a single action.
    
    Reward shaping priorities:
    1. Avoid game over (strong negative)
    2. Clear lines (strong positive)
    3. Place blocks (weak positive)
    4. Penalize invalid moves
    """
    if invalid_move:
        return -1.0
    
    if game_over:
        return -10.0
    
    reward = 0.0
    
    # Placement reward (encourages any valid move)
    reward += cells_placed * 0.1
    
    # Line clearing reward (main objective)
    if lines_cleared > 0:
        reward += lines_cleared * 1.0
        # Combo bonus
        reward += (lines_cleared - 1) * 0.5
    
    return reward
```

---

## 7. User Interface

### 7.1 UI Layout

```
┌─────────────────────────────────────────────────────────────────┐
│                      BLOCK BLAST AI                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────────────────────────┐   ┌───────────────────┐   │
│   │                                 │   │    SCORE: 1,250   │   │
│   │                                 │   │   BEST: 15,432    │   │
│   │                                 │   │   STREAK: 5       │   │
│   │         8 × 8 GAME BOARD        │   ├───────────────────┤   │
│   │                                 │   │                   │   │
│   │     (Cells light up when        │   │   AI SUGGESTION:  │   │
│   │      AI suggests placement)     │   │   Block 2 → (3,4) │   │
│   │                                 │   │   Confidence: 94% │   │
│   │                                 │   │                   │   │
│   └─────────────────────────────────┘   └───────────────────┘   │
│                                                                  │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │                                                         │   │
│   │   [Block 1]       [Block 2]       [Block 3]            │   │
│   │      ▲               ▲               ▲                  │   │
│   │   (drag)          (drag)          (drag)               │   │
│   │                                                         │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│   [ NEW GAME ]   [ AI MODE: ON ]   [ SETTINGS ]                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 7.2 UI Components (Pygame)

```python
class GameUI:
    """Main game window using Pygame."""
    
    WINDOW_WIDTH = 800
    WINDOW_HEIGHT = 700
    CELL_SIZE = 50
    BOARD_OFFSET = (75, 50)
    
    COLORS = {
        'background': (30, 30, 40),
        'grid_line': (60, 60, 80),
        'empty_cell': (45, 45, 60),
        'filled_cell': (100, 200, 255),
        'highlight': (255, 200, 100),
        'suggestion': (100, 255, 150, 128),  # Semi-transparent
        'text': (255, 255, 255),
    }
    
    def __init__(self, game: Game, ai_agent=None):
        pygame.init()
        self.screen = pygame.display.set_mode((self.WINDOW_WIDTH, self.WINDOW_HEIGHT))
        self.game = game
        self.ai_agent = ai_agent
        self.dragging_block = None
        
    def run(self):
        """Main game loop."""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_event(event)
            
            self.draw()
            pygame.display.flip()
        
        pygame.quit()
```

---

## 8. API Design

### 8.1 CLI Interface

```bash
# Main entry point
python -m blockblast <command> [options]

# Commands:
#   play      - Start interactive game
#   train     - Train AI model
#   evaluate  - Evaluate model performance
#   analyze   - Analyze specific board state

# Play options:
#   --terminal        Use terminal UI (no graphics)
#   --ai-assist       Show AI suggestions while playing
#   --ai-play         Let AI play automatically

# Train options:
#   --episodes N      Number of training episodes (default: 1000000)
#   --checkpoint N    Save every N episodes (default: 10000)
#   --resume PATH     Resume from checkpoint
#   --log-dir PATH    Directory for logs (default: logs/)

# Evaluate options:
#   --model PATH      Model checkpoint to evaluate
#   --games N         Number of games to play (default: 100)
```

### 8.2 Python API

```python
# High-level usage
from blockblast import Game, AIAgent

# Create game
game = Game()
game.new_game()

# Manual play
result = game.place_block(block_index=0, position=(3, 4))
print(f"Score: {game.score}, Lines cleared: {result.lines_cleared}")

# Get AI suggestion
agent = AIAgent.load("checkpoints/model_best.pt")
suggestion = agent.suggest_move(game.get_state())
print(f"Suggested: Block {suggestion.block_index} at {suggestion.position}")
print(f"Confidence: {suggestion.confidence:.1%}")

# Auto-play with AI
while not game.game_over:
    move = agent.get_best_move(game.get_state())
    game.place_block(move.block_index, move.position)
```

---

## 9. Testing Strategy

### 9.1 Test Categories

| Category | Tools | Coverage Target |
|----------|-------|-----------------|
| Unit Tests | pytest | 90%+ |
| Property Tests | hypothesis | Edge cases |
| Integration Tests | pytest | Game flow |
| Performance Tests | pytest-benchmark | Response time |
| ML Tests | Custom metrics | Win rate, score |

### 9.2 Key Test Cases

```python
# Board tests
def test_empty_board_has_all_positions_valid():
    board = Board()
    block = Block.from_name("dot")
    assert len(board.get_valid_placements(block)) == 64

def test_full_row_clears():
    board = Board()
    board.grid[0, :] = 1  # Fill first row
    _, lines = board.check_and_clear()
    assert lines == 1
    assert np.all(board.grid[0, :] == 0)

def test_simultaneous_row_column_clear():
    board = Board()
    board.grid[0, :] = 1  # Fill row 0
    board.grid[:, 0] = 1  # Fill col 0
    _, lines = board.check_and_clear()
    assert lines == 2

# Scoring tests
def test_combo_multiplier():
    score = ScoreManager()
    assert score.calculate_clear(1) == 10
    assert score.calculate_clear(2) == 30
    assert score.calculate_clear(3) == 60

# AI tests
def test_ai_suggests_valid_move():
    game = Game()
    game.new_game()
    agent = AIAgent.load("test_model.pt")
    move = agent.suggest_move(game.get_state())
    assert game.is_valid_move(move)
```

### 9.3 ML Evaluation Metrics

```python
def evaluate_model(agent, num_games=100):
    """
    Evaluate trained model performance.
    
    Metrics:
        - Average score
        - Max score
        - Average game length (moves)
        - Win rate (score > threshold)
        - Invalid move rate
    """
    scores = []
    game_lengths = []
    
    for _ in range(num_games):
        game = Game()
        game.new_game()
        moves = 0
        
        while not game.game_over:
            action = agent.get_best_action(game.get_state())
            game.step(action)
            moves += 1
        
        scores.append(game.score)
        game_lengths.append(moves)
    
    return {
        'avg_score': np.mean(scores),
        'max_score': np.max(scores),
        'avg_length': np.mean(game_lengths),
        'score_std': np.std(scores),
    }
```

---

## 10. Deployment

### 10.1 Local Installation

```bash
# Requirements
python >= 3.10
pygame >= 2.5.0
pytorch >= 2.0.0
numpy >= 1.24.0
gymnasium >= 0.29.0

# Install
pip install -e .
```

### 10.2 Training Script (For Overnight Runs)

```bash
#!/bin/bash
# train_overnight.sh

# Activate virtual environment
source venv/bin/activate

# Set up logging
LOG_DIR="logs/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$LOG_DIR"

# Start training with nohup (continues after terminal closes)
nohup python -m blockblast train \
    --episodes 1000000 \
    --checkpoint-every 10000 \
    --log-dir "$LOG_DIR" \
    > "$LOG_DIR/training.log" 2>&1 &

echo "Training started. PID: $!"
echo "Logs: $LOG_DIR/training.log"
echo "Monitor with: tail -f $LOG_DIR/training.log"
```

### 10.3 GitHub Actions for CI

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - run: pip install -e ".[dev]"
      - run: pytest tests/ -v --cov=blockblast
```

---

## Appendix A: Block Probability Distribution

```python
# Estimated block spawn probabilities (needs verification)
BLOCK_WEIGHTS = {
    "dot": 5,
    "i2": 10,
    "i2v": 10,
    "i3": 8,
    "i3v": 8,
    "i4": 4,
    "i4v": 4,
    "i5": 2,
    "i5v": 2,
    "square2": 10,
    "square3": 3,
    "l3": 6,
    "l3_90": 6,
    "l3_180": 6,
    "l3_270": 6,
    "t3": 5,
    "t3_90": 5,
    "t3_180": 5,
    "t3_270": 5,
    "s2": 4,
    "z2": 4,
    "big_l": 2,
    # ... etc
}
```

---

## Appendix B: Known Unknowns (To Research)

1. **Exact scoring formula** - Need to verify multipliers with actual game
2. **Block spawn algorithm** - Is it truly random or weighted?
3. **Streak mechanics** - How exactly does the streak bonus work?
4. **UI/UX details** - Animations, sounds, exact colors
5. **Edge cases** - What happens with partial row+column overlap clears?

---

**Document Status:** Draft  
**Next Steps:** Verify game mechanics, then begin Phase 1 implementation
