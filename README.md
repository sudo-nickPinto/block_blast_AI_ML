# 🎮 Block Blast AI

An AI-powered Block Blast puzzle game clone with machine learning capabilities to suggest optimal moves.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow.svg)

## 🎯 Project Goal

Build a fully-functional Block Blast game that:
1. **Plays identically** to the popular App Store version
2. **Uses machine learning** to analyze optimal block placements
3. **Guides users** to achieve the highest possible scores

## 📖 Table of Contents

- [Game Overview](#game-overview)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Development Phases](#development-phases)
- [ML Training](#ml-training)
- [Contributing](#contributing)

## 🎲 Game Overview

### What is Block Blast?

Block Blast is a puzzle game where players:
1. Receive **3 random blocks** each turn
2. Place blocks on an **8x8 grid**
3. Complete **rows or columns** to clear them and earn points
4. Continue until **no valid placements** remain

### Scoring System

| Action | Points |
|--------|--------|
| Place a block | 1 point per cell |
| Clear 1 line | 10 points |
| Clear 2 lines simultaneously | 30 points (1.5x combo) |
| Clear 3 lines simultaneously | 60 points (2x combo) |
| Clear 4+ lines simultaneously | Exponential bonus |
| Streak bonus | +10 points per consecutive turn with clears |

### Block Types

```
█ █ █ █    █ █      █        █ █ █      █
           █ █      █ █ █      █        █ █
                                          █

  I-4      2x2      L-3       T-3       L-3R

█ █ █    █          █ █    █ █ █ █ █    █
         █ █ █        █ █                █
                                         █
                                         █
                                         █

  I-3      L-3       S-2       I-5       I-5V
```

## ✨ Features

### Phase 1: Core Game ✅
- [ ] 8x8 interactive game board
- [ ] All standard block shapes
- [ ] Drag-and-drop block placement
- [ ] Row/column clearing mechanics
- [ ] Score tracking with combos
- [ ] Game over detection

### Phase 2: AI Training 🔄
- [ ] Game state representation for ML
- [ ] Reward function design
- [ ] Deep Q-Network (DQN) agent
- [ ] Training pipeline (1M+ games)
- [ ] Model checkpointing

### Phase 3: AI Assistant 📋
- [ ] Real-time move suggestions
- [ ] Visual overlay showing optimal placement
- [ ] Confidence scoring
- [ ] Alternative move rankings

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/blockBlast.git
cd blockBlast

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the game
python -m blockblast
```

## 🎮 Usage

### Play the Game

```bash
# Start the game UI
python -m blockblast play

# Play in terminal mode (no GUI)
python -m blockblast play --terminal
```

### Train the AI

```bash
# Start training (runs overnight)
python -m blockblast train --episodes 1000000 --checkpoint-every 10000

# Resume training from checkpoint
python -m blockblast train --resume checkpoints/model_500000.pt
```

### Get AI Suggestions

```bash
# Play with AI assistance
python -m blockblast play --ai-assist

# Analyze a specific board state
python -m blockblast analyze --board board_state.json
```

## 📁 Project Structure

```
blockBlast/
├── README.md
├── SYSTEM_DESIGN.md
├── requirements.txt
├── setup.py
│
├── blockblast/
│   ├── __init__.py
│   ├── __main__.py           # CLI entry point
│   │
│   ├── core/                  # Game logic
│   │   ├── __init__.py
│   │   ├── board.py          # 8x8 grid management
│   │   ├── blocks.py         # Block definitions & generation
│   │   ├── game.py           # Game state & rules
│   │   └── scoring.py        # Scoring system & combos
│   │
│   ├── ui/                    # User interface
│   │   ├── __init__.py
│   │   ├── app.py            # Main application window
│   │   ├── board_view.py     # Board rendering
│   │   ├── block_view.py     # Block rendering
│   │   └── assets/           # Images, sounds, fonts
│   │
│   ├── ai/                    # Machine learning
│   │   ├── __init__.py
│   │   ├── environment.py    # Gym-compatible environment
│   │   ├── agent.py          # DQN agent
│   │   ├── network.py        # Neural network architecture
│   │   ├── trainer.py        # Training loop
│   │   └── evaluator.py      # Model evaluation
│   │
│   └── utils/                 # Utilities
│       ├── __init__.py
│       ├── config.py         # Configuration management
│       └── logger.py         # Logging setup
│
├── checkpoints/               # Saved model weights
├── logs/                      # Training logs
├── tests/                     # Unit tests
│   ├── test_board.py
│   ├── test_blocks.py
│   ├── test_game.py
│   └── test_scoring.py
│
└── .github/
    ├── prompts/
    │   └── prompt.md.prompt.md
    └── workflows/
        └── train.yml         # GitHub Actions for CI/CD
```

## 📅 Development Phases

### Phase 1: Build the Game (Week 1-2)

| Task | Priority | Status |
|------|----------|--------|
| Implement 8x8 board logic | High | ⬜ |
| Create all block types | High | ⬜ |
| Implement block placement | High | ⬜ |
| Add line clearing | High | ⬜ |
| Implement scoring system | High | ⬜ |
| Build basic UI | Medium | ⬜ |
| Add drag-and-drop | Medium | ⬜ |
| Game over detection | High | ⬜ |
| Unit tests | Medium | ⬜ |

### Phase 2: Train AI (Week 3-4)

| Task | Priority | Status |
|------|----------|--------|
| Create Gym environment | High | ⬜ |
| Design reward function | High | ⬜ |
| Implement DQN agent | High | ⬜ |
| Build training loop | High | ⬜ |
| Run 1M+ training episodes | High | ⬜ |
| Evaluate & tune model | Medium | ⬜ |

### Phase 3: AI Assistant (Week 5)

| Task | Priority | Status |
|------|----------|--------|
| Integrate trained model | High | ⬜ |
| Build suggestion overlay | Medium | ⬜ |
| Show move confidence | Low | ⬜ |
| Performance optimization | Medium | ⬜ |

## 🧠 ML Training

### Training Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Training Pipeline                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────┐    ┌─────────────┐    ┌─────────────────────┐  │
│  │  Game   │───▶│ Environment │───▶│   Neural Network    │  │
│  │ Engine  │    │  (Gym API)  │    │   (DQN/PPO/A3C)     │  │
│  └─────────┘    └─────────────┘    └─────────────────────┘  │
│       │                                      │               │
│       │         ┌─────────────┐              │               │
│       └────────▶│   Replay    │◀─────────────┘               │
│                 │   Buffer    │                              │
│                 └─────────────┘                              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Running Training Overnight

```bash
# Start training with logging (runs in background)
nohup python -m blockblast train \
  --episodes 1000000 \
  --checkpoint-every 10000 \
  --log-dir logs/ \
  > training.log 2>&1 &

# Monitor progress
tail -f training.log

# Check GPU usage (if available)
watch -n 1 nvidia-smi
```

### Expected Training Time

| Hardware | Episodes | Estimated Time |
|----------|----------|----------------|
| CPU only | 100,000 | ~8 hours |
| CPU only | 1,000,000 | ~3-4 days |
| GPU (CUDA) | 1,000,000 | ~12-24 hours |
| Apple M1/M2 | 1,000,000 | ~1-2 days |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Original Block Blast game for inspiration
- OpenAI Gym for the RL framework
- PyTorch for neural network implementation
