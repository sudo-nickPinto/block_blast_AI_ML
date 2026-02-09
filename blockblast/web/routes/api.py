"""API routes for Block Blast."""
from flask import Blueprint, jsonify, request
from ...data.user_manager import UserManager
from ...data.settings import Settings
from ...core.game import Game

bp = Blueprint('api', __name__, url_prefix='/api')

# Shared instances
_user_manager = None
_settings = None
_current_game = None


def get_user_manager() -> UserManager:
    """Get or create user manager instance."""
    global _user_manager
    if _user_manager is None:
        _user_manager = UserManager()
    return _user_manager


def get_settings() -> Settings:
    """Get or create settings instance."""
    global _settings
    if _settings is None:
        um = get_user_manager()
        _settings = Settings.load(um.data_dir / "settings.json")
    return _settings


def get_current_game() -> Game:
    """Get or create current game instance."""
    global _current_game
    return _current_game


def set_current_game(game: Game):
    """Set current game instance."""
    global _current_game
    _current_game = game


# ==============================================================================
# USER ENDPOINTS
# ==============================================================================

@bp.route('/users', methods=['GET'])
def list_users():
    """List all users."""
    um = get_user_manager()
    users = []
    for user in um.users:
        users.append({
            'id': user.id,
            'name': user.name,
            'avatar_id': user.avatar_id,
            'avatar_info': user.get_avatar_info(),
            'high_score': user.statistics.high_score,
            'games_played': user.statistics.games_played,
            'created_at': user.created_at
        })
    return jsonify({
        'users': users,
        'current_user_id': um.current_user.id if um.current_user else None
    })


@bp.route('/users', methods=['POST'])
def create_user():
    """Create a new user."""
    data = request.get_json() or {}
    name = data.get('name', 'New Player')
    
    um = get_user_manager()
    user = um.create_user(name)
    
    if user:
        return jsonify({
            'success': True,
            'user': {
                'id': user.id,
                'name': user.name,
                'avatar_id': user.avatar_id
            }
        })
    else:
        return jsonify({'success': False, 'error': 'Failed to create user'}), 400


@bp.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Get user details."""
    um = get_user_manager()
    user = um.get_user(user_id)
    
    if user:
        return jsonify({
            'id': user.id,
            'name': user.name,
            'avatar_id': user.avatar_id,
            'avatar_info': user.get_avatar_info(),
            'statistics': {
                'high_score': user.statistics.high_score,
                'games_played': user.statistics.games_played,
                'total_score': user.statistics.total_score,
                'total_lines_cleared': user.statistics.total_lines_cleared,
                'best_combo': user.statistics.best_combo,
                'total_play_time': user.statistics.total_play_time,
                'blocks_placed_by_type': user.statistics.blocks_placed_by_type
            },
            'has_saved_game': user.saved_game is not None
        })
    else:
        return jsonify({'error': 'User not found'}), 404


@bp.route('/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user details."""
    data = request.get_json() or {}
    um = get_user_manager()
    user = um.get_user(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if 'name' in data:
        um.update_user_name(user_id, data['name'])
    
    if 'avatar_id' in data:
        um.update_user_avatar(user_id, data['avatar_id'])
    
    # Reload user
    user = um.get_user(user_id)
    return jsonify({
        'success': True,
        'user': {
            'id': user.id,
            'name': user.name,
            'avatar_id': user.avatar_id
        }
    })


@bp.route('/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user."""
    um = get_user_manager()
    success = um.delete_user(user_id)
    
    return jsonify({'success': success})


@bp.route('/users/<user_id>/select', methods=['POST'])
def select_user(user_id):
    """Select a user as current."""
    um = get_user_manager()
    success = um.select_user(user_id)
    
    return jsonify({'success': success})


# ==============================================================================
# GAME ENDPOINTS
# ==============================================================================

@bp.route('/game/state', methods=['GET'])
def get_game_state():
    """Get current game state."""
    game = get_current_game()
    
    if game is None:
        return jsonify({'active': False})
    
    return jsonify({
        'active': True,
        **game.to_dict()
    })


@bp.route('/game/new', methods=['POST'])
def new_game():
    """Start a new game."""
    game = Game()
    set_current_game(game)
    
    return jsonify({
        'success': True,
        **game.to_dict()
    })


@bp.route('/game/move', methods=['POST'])
def make_move():
    """Place a block on the board."""
    game = get_current_game()
    
    if game is None:
        return jsonify({'error': 'No active game'}), 400
    
    data = request.get_json() or {}
    block_index = data.get('block_index')
    row = data.get('row')
    col = data.get('col')
    
    if block_index is None or row is None or col is None:
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Validate block index
    if block_index < 0 or block_index >= len(game.current_blocks):
        return jsonify({'error': 'Invalid block index'}), 400
    
    block = game.current_blocks[block_index]
    if block is None:
        return jsonify({'error': 'Block already used'}), 400
    
    # Check if placement is valid
    if not game.board.can_place(block, row, col):
        return jsonify({'error': 'Invalid placement', 'valid': False})
    
    # Place the block
    success, result = game.place_block(block_index, row, col)
    
    if success:
        return jsonify({
            'success': True,
            'score': game.score,
            'lines_cleared': result.get('lines_cleared', 0),
            'combo': result.get('combo', 0),
            'points_earned': result.get('points_earned', 0),
            'game_over': game.is_game_over,
            'state': game.to_dict()
        })
    else:
        return jsonify({'success': False, 'error': 'Failed to place block'})


@bp.route('/game/save', methods=['POST'])
def save_game():
    """Save current game state."""
    game = get_current_game()
    um = get_user_manager()
    
    if game is None:
        return jsonify({'error': 'No active game'}), 400
    
    if um.current_user is None:
        return jsonify({'error': 'No user selected'}), 400
    
    um.save_game_state(um.current_user.id, game.to_dict())
    
    return jsonify({'success': True})


@bp.route('/game/load', methods=['POST'])
def load_game():
    """Load saved game state."""
    um = get_user_manager()
    
    if um.current_user is None:
        return jsonify({'error': 'No user selected'}), 400
    
    saved = um.get_saved_game(um.current_user.id)
    
    if saved is None:
        return jsonify({'error': 'No saved game'}), 404
    
    game = Game.from_dict(saved)
    set_current_game(game)
    
    return jsonify({
        'success': True,
        **game.to_dict()
    })


@bp.route('/game/end', methods=['POST'])
def end_game():
    """End the current game and save stats."""
    game = get_current_game()
    um = get_user_manager()
    
    if game is None:
        return jsonify({'error': 'No active game'}), 400
    
    if um.current_user:
        # Update user statistics
        user = um.current_user
        stats = user.statistics
        
        stats.games_played += 1
        stats.total_score += game.score
        if game.score > stats.high_score:
            stats.high_score = game.score
        stats.total_lines_cleared += game.total_lines_cleared
        if game.best_combo_this_game > stats.best_combo:
            stats.best_combo = game.best_combo_this_game
        
        # Update block type stats
        for block_type, count in game.blocks_placed_by_type.items():
            current = stats.blocks_placed_by_type.get(block_type, 0)
            stats.blocks_placed_by_type[block_type] = current + count
        
        # Clear saved game
        um.clear_saved_game(user.id)
        um.save()
    
    set_current_game(None)
    
    return jsonify({'success': True})


# ==============================================================================
# SETTINGS ENDPOINTS
# ==============================================================================

@bp.route('/settings', methods=['GET'])
def get_settings_endpoint():
    """Get current settings."""
    settings = get_settings()
    
    return jsonify({
        'theme_mode': settings.theme_mode.value,
        'custom_hue': settings.theme.custom_hue,
        'sound_enabled': settings.sound_enabled,
        'sound_volume': settings.sound_volume,
        'particle_effects': settings.particle_effects
    })


@bp.route('/settings', methods=['PUT'])
def update_settings():
    """Update settings."""
    data = request.get_json() or {}
    settings = get_settings()
    um = get_user_manager()
    
    if 'sound_enabled' in data:
        settings.sound_enabled = data['sound_enabled']
    
    if 'sound_volume' in data:
        settings.sound_volume = max(0.0, min(1.0, float(data['sound_volume'])))
    
    if 'particle_effects' in data:
        settings.particle_effects = data['particle_effects']
    
    if 'theme_mode' in data:
        from ...data.settings import ThemeMode
        try:
            mode = ThemeMode(data['theme_mode'])
            hue = data.get('custom_hue', settings.theme.custom_hue)
            settings.set_theme_mode(mode, hue)
        except ValueError:
            pass
    
    settings.save(um.data_dir / "settings.json")
    
    return jsonify({'success': True})


# ==============================================================================
# AVATARS ENDPOINT
# ==============================================================================

@bp.route('/avatars', methods=['GET'])
def get_avatars():
    """Get available avatars."""
    from ...data.user_manager import PREMADE_AVATARS, DICEBEAR_STYLES
    
    return jsonify({
        'premade': PREMADE_AVATARS,
        'dicebear_styles': DICEBEAR_STYLES
    })
