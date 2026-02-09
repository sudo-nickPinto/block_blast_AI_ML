# Flask UI Refactor Plan

## Overview
Refactor the Block Blast game from Pygame to Flask + HTML/CSS/JS for a modern, "dopamine-rewarding" web-based UI similar to the real Block Blast mobile app.

## Architecture

### Backend (Flask)
```
blockblast/
├── web/
│   ├── __init__.py
│   ├── app.py              # Flask app factory
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── api.py          # REST API endpoints
│   │   ├── game.py         # Game page routes
│   │   └── users.py        # User management routes
│   ├── static/
│   │   ├── css/
│   │   │   ├── main.css    # Main styles
│   │   │   ├── game.css    # Game board styles
│   │   │   ├── animations.css
│   │   │   └── themes.css  # Dark/light/custom themes
│   │   ├── js/
│   │   │   ├── game.js     # Game logic & rendering
│   │   │   ├── api.js      # API client
│   │   │   ├── sounds.js   # Sound effects
│   │   │   ├── particles.js # Particle effects
│   │   │   └── splash.js   # Splash screen animation
│   │   ├── sounds/         # Audio files
│   │   └── images/
│   │       ├── logo.svg    # Block Blast logo
│   │       └── blocks/     # Block piece icons
│   └── templates/
│       ├── base.html       # Base template
│       ├── splash.html     # Animated splash screen
│       ├── home.html       # Main menu
│       ├── game.html       # Game board
│       ├── users.html      # User selection
│       ├── profile.html    # Profile edit
│       ├── stats.html      # Statistics
│       └── settings.html   # Settings
```

### Frontend Stack
- **HTML5 Canvas** for game board rendering
- **CSS3 Animations** for smooth transitions & particle effects
- **Vanilla JS** or lightweight framework for interactivity
- **Web Audio API** for sound effects

## Key Features

### 1. Splash Screen
- Animated "Block Blast: Revamped" logo
- Blocks falling/assembling animation
- Auto-transition after 2-3 seconds or tap to skip

### 2. Game Board (Canvas-based)
- 8x8 grid with smooth cell highlighting
- Drag-and-drop blocks with touch support
- Block pieces with subtle logos/patterns
- Combo animations with screen shake
- Particle explosions on line clears
- Score popups (+100, +200, etc.)

### 3. Visual Polish
- Glassmorphism cards
- Gradient backgrounds
- Micro-interactions on buttons
- Satisfying haptic-like feedback (visual + audio)
- Theme support (dark/light/custom hue)

### 4. Progressive Web App (Optional)
- Service worker for offline play
- Installable on mobile devices
- App-like experience

## API Endpoints

### Users
- `GET /api/users` - List all users
- `POST /api/users` - Create user
- `GET /api/users/<id>` - Get user details
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user
- `POST /api/users/<id>/select` - Select current user

### Game
- `GET /api/game/state` - Get current game state
- `POST /api/game/new` - Start new game
- `POST /api/game/move` - Place a block
- `POST /api/game/save` - Save game state
- `GET /api/game/load` - Load saved game

### Settings
- `GET /api/settings` - Get current settings
- `PUT /api/settings` - Update settings

## Implementation Phases

### Phase 1: Backend API
1. Create Flask app structure
2. Implement REST API for users, game, settings
3. Reuse existing core game logic
4. Add CORS support for development

### Phase 2: Basic Frontend
1. Create base template with navigation
2. Implement user selection screen
3. Implement home screen
4. Implement game board (Canvas)
5. Wire up API calls

### Phase 3: Visual Polish
1. Add CSS animations and transitions
2. Implement particle effects (CSS/Canvas)
3. Add sound effects (Web Audio)
4. Implement themes

### Phase 4: Splash & Extras
1. Create animated splash screen
2. Add block logos/patterns
3. Implement combo animations
4. Add statistics visualization

## Migration Strategy

1. Keep existing Pygame app functional
2. Build Flask app in parallel in `/blockblast/web/`
3. Add new entry point: `python -m blockblast --web`
4. Test thoroughly before replacing default

## Dependencies to Add
```
flask>=2.0
flask-cors
```

## Next Steps
1. Create Flask app structure
2. Port API endpoints
3. Build game board with Canvas
4. Style with CSS animations
