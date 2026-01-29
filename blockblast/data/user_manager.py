"""
User management module for Block Blast.

Handles multiple user profiles with persistent storage.
Each user has their own stats, high scores, and settings.
"""

import json
import os
import uuid
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

try:
    import requests
    from PIL import Image
    from io import BytesIO
    DICEBEAR_AVAILABLE = True
except ImportError:
    DICEBEAR_AVAILABLE = False


# Default data directory (in user's home folder)
def get_data_dir() -> Path:
    """Get the data directory for Block Blast."""
    if os.name == 'nt':  # Windows
        base = Path(os.environ.get('APPDATA', Path.home()))
    else:  # macOS/Linux
        base = Path.home() / '.config'
    
    data_dir = base / 'blockblast'
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


# DiceBear avatar styles
DICEBEAR_STYLES = [
    "adventurer",
    "adventurer-neutral", 
    "avataaars",
    "avataaars-neutral",
    "big-ears",
    "big-ears-neutral",
    "big-smile",
    "bottts",
    "bottts-neutral",
    "croodles",
    "croodles-neutral",
    "fun-emoji",
    "icons",
    "identicon",
    "lorelei",
    "lorelei-neutral",
    "micah",
    "miniavs",
    "notionists",
    "notionists-neutral",
    "open-peeps",
    "personas",
    "pixel-art",
    "pixel-art-neutral",
    "rings",
    "shapes",
    "thumbs",
]


def generate_dicebear_avatar(seed: str, style: str = "adventurer", size: int = 128) -> Optional[bytes]:
    """
    Generate a DiceBear avatar.
    
    Args:
        seed: Unique seed for the avatar (e.g., username or user ID)
        style: DiceBear style name
        size: Avatar size in pixels
        
    Returns:
        PNG image bytes or None if failed
    """
    if not DICEBEAR_AVAILABLE:
        return None
    
    try:
        url = f"https://api.dicebear.com/7.x/{style}/png?seed={seed}&size={size}"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.content
        return None
    except Exception:
        return None


def save_dicebear_avatar(data_dir: Path, user_id: str, seed: str, 
                         style: str = "adventurer") -> Optional[str]:
    """
    Generate and save a DiceBear avatar locally.
    
    Returns the path to the saved avatar or None if failed.
    """
    avatar_data = generate_dicebear_avatar(seed, style, 128)
    if not avatar_data:
        return None
    
    avatars_dir = data_dir / "avatars"
    avatars_dir.mkdir(exist_ok=True)
    
    avatar_path = avatars_dir / f"{user_id}.png"
    
    try:
        with open(avatar_path, 'wb') as f:
            f.write(avatar_data)
        return str(avatar_path)
    except Exception:
        return None


# Premade avatar definitions (fallback when DiceBear not available)
PREMADE_AVATARS = [
    {"id": "avatar_01", "name": "Blue Circle", "color": "#54A0FF", "shape": "circle"},
    {"id": "avatar_02", "name": "Red Circle", "color": "#FF6B6B", "shape": "circle"},
    {"id": "avatar_03", "name": "Green Circle", "color": "#1DD1A1", "shape": "circle"},
    {"id": "avatar_04", "name": "Orange Circle", "color": "#FF9F43", "shape": "circle"},
    {"id": "avatar_05", "name": "Purple Circle", "color": "#5F27CD", "shape": "circle"},
    {"id": "avatar_06", "name": "Yellow Circle", "color": "#FECA57", "shape": "circle"},
    {"id": "avatar_07", "name": "Pink Circle", "color": "#FF79C6", "shape": "circle"},
    {"id": "avatar_08", "name": "Cyan Circle", "color": "#00D2D3", "shape": "circle"},
    {"id": "avatar_09", "name": "Blue Square", "color": "#54A0FF", "shape": "square"},
    {"id": "avatar_10", "name": "Red Square", "color": "#FF6B6B", "shape": "square"},
    {"id": "avatar_11", "name": "Green Square", "color": "#1DD1A1", "shape": "square"},
    {"id": "avatar_12", "name": "Orange Square", "color": "#FF9F43", "shape": "square"},
    {"id": "avatar_13", "name": "Purple Diamond", "color": "#5F27CD", "shape": "diamond"},
    {"id": "avatar_14", "name": "Yellow Diamond", "color": "#FECA57", "shape": "diamond"},
    {"id": "avatar_15", "name": "Pink Diamond", "color": "#FF79C6", "shape": "diamond"},
]


# DiceBear style avatars (generated dynamically)
DICEBEAR_AVATAR_OPTIONS = [
    {"id": "dicebear_adventurer", "name": "Adventurer", "style": "adventurer"},
    {"id": "dicebear_avataaars", "name": "Avataaars", "style": "avataaars"},
    {"id": "dicebear_bottts", "name": "Robots", "style": "bottts"},
    {"id": "dicebear_fun_emoji", "name": "Fun Emoji", "style": "fun-emoji"},
    {"id": "dicebear_lorelei", "name": "Lorelei", "style": "lorelei"},
    {"id": "dicebear_micah", "name": "Micah", "style": "micah"},
    {"id": "dicebear_pixel_art", "name": "Pixel Art", "style": "pixel-art"},
    {"id": "dicebear_thumbs", "name": "Thumbs", "style": "thumbs"},
]


@dataclass
class UserStatistics:
    """User gameplay statistics."""
    games_played: int = 0
    total_score: int = 0
    high_score: int = 0
    total_lines_cleared: int = 0
    best_combo: int = 0
    longest_streak: int = 0  # Consecutive turns with clears
    total_blocks_placed: int = 0
    total_time_played_seconds: int = 0
    
    # Block type statistics
    blocks_placed_by_type: Dict[str, int] = field(default_factory=dict)
    
    # Derived stats
    @property
    def average_score(self) -> float:
        """Average score per game."""
        if self.games_played == 0:
            return 0.0
        return self.total_score / self.games_played
    
    @property
    def average_lines_per_game(self) -> float:
        """Average lines cleared per game."""
        if self.games_played == 0:
            return 0.0
        return self.total_lines_cleared / self.games_played
    
    @property
    def time_played_formatted(self) -> str:
        """Format time played as HH:MM:SS."""
        hours = self.total_time_played_seconds // 3600
        minutes = (self.total_time_played_seconds % 3600) // 60
        seconds = self.total_time_played_seconds % 60
        return f"{hours}h {minutes}m {seconds}s"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "games_played": self.games_played,
            "total_score": self.total_score,
            "high_score": self.high_score,
            "total_lines_cleared": self.total_lines_cleared,
            "best_combo": self.best_combo,
            "longest_streak": self.longest_streak,
            "total_blocks_placed": self.total_blocks_placed,
            "total_time_played_seconds": self.total_time_played_seconds,
            "blocks_placed_by_type": self.blocks_placed_by_type,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'UserStatistics':
        """Create from dictionary."""
        return cls(
            games_played=data.get("games_played", 0),
            total_score=data.get("total_score", 0),
            high_score=data.get("high_score", 0),
            total_lines_cleared=data.get("total_lines_cleared", 0),
            best_combo=data.get("best_combo", 0),
            longest_streak=data.get("longest_streak", 0),
            total_blocks_placed=data.get("total_blocks_placed", 0),
            total_time_played_seconds=data.get("total_time_played_seconds", 0),
            blocks_placed_by_type=data.get("blocks_placed_by_type", {}),
        )


@dataclass
class UserProfile:
    """User profile with name, avatar, and statistics."""
    id: str
    name: str
    avatar_id: str  # ID of premade avatar, 'dicebear_<style>', or 'custom'
    avatar_custom_path: Optional[str] = None  # Path to custom avatar image
    avatar_dicebear_style: Optional[str] = None  # DiceBear style if using DiceBear
    statistics: UserStatistics = field(default_factory=UserStatistics)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_played: str = field(default_factory=lambda: datetime.now().isoformat())
    saved_game: Optional[dict] = None  # Saved game state for resume
    
    def get_avatar_info(self) -> dict:
        """Get avatar display information."""
        if self.avatar_id == 'custom' and self.avatar_custom_path:
            return {
                "type": "custom",
                "path": self.avatar_custom_path,
            }
        
        # Check if it's a DiceBear avatar
        if self.avatar_id.startswith('dicebear_'):
            style = self.avatar_dicebear_style or self.avatar_id.replace('dicebear_', '').replace('_', '-')
            return {
                "type": "dicebear",
                "style": style,
                "seed": self.id,  # Use user ID as seed for consistent avatar
                "path": self.avatar_custom_path,  # May have cached path
            }
        
        # Find premade avatar
        for avatar in PREMADE_AVATARS:
            if avatar["id"] == self.avatar_id:
                return {
                    "type": "premade",
                    **avatar,
                }
        
        # Default fallback
        return {**PREMADE_AVATARS[0], "type": "premade"}
    
    def update_last_played(self):
        """Update last played timestamp."""
        self.last_played = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "avatar_id": self.avatar_id,
            "avatar_custom_path": self.avatar_custom_path,
            "avatar_dicebear_style": self.avatar_dicebear_style,
            "statistics": self.statistics.to_dict(),
            "created_at": self.created_at,
            "last_played": self.last_played,
            "saved_game": self.saved_game,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'UserProfile':
        """Create from dictionary."""
        stats = UserStatistics.from_dict(data.get("statistics", {}))
        return cls(
            id=data["id"],
            name=data["name"],
            avatar_id=data.get("avatar_id", "avatar_01"),
            avatar_custom_path=data.get("avatar_custom_path"),
            avatar_dicebear_style=data.get("avatar_dicebear_style"),
            statistics=stats,
            created_at=data.get("created_at", datetime.now().isoformat()),
            last_played=data.get("last_played", datetime.now().isoformat()),
            saved_game=data.get("saved_game"),
        )


class UserManager:
    """
    Manages multiple user profiles with persistent storage.
    
    No limit on number of users.
    """
    
    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize the user manager.
        
        Args:
            data_dir: Custom data directory (default: system app data)
        """
        self.data_dir = data_dir or get_data_dir()
        self.users_file = self.data_dir / "users.json"
        self._users: Dict[str, UserProfile] = {}
        self._current_user_id: Optional[str] = None
        
        # Load existing users
        self._load_users()
    
    def _load_users(self):
        """Load users from JSON file."""
        if self.users_file.exists():
            try:
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                
                self._users = {
                    uid: UserProfile.from_dict(udata)
                    for uid, udata in data.get("users", {}).items()
                }
                self._current_user_id = data.get("current_user_id")
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading users: {e}")
                self._users = {}
                self._current_user_id = None
    
    def _save_users(self):
        """Save users to JSON file."""
        data = {
            "users": {uid: user.to_dict() for uid, user in self._users.items()},
            "current_user_id": self._current_user_id,
        }
        
        with open(self.users_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    @property
    def user_count(self) -> int:
        """Number of registered users."""
        return len(self._users)
    
    @property
    def can_create_user(self) -> bool:
        """Check if a new user can be created (always True - no limit)."""
        return True
    
    @property
    def current_user(self) -> Optional[UserProfile]:
        """Get the current active user."""
        if self._current_user_id and self._current_user_id in self._users:
            return self._users[self._current_user_id]
        return None
    
    def get_all_users(self) -> List[UserProfile]:
        """Get all registered users, sorted by last played."""
        users = list(self._users.values())
        users.sort(key=lambda u: u.last_played, reverse=True)
        return users
    
    def get_user(self, user_id: str) -> Optional[UserProfile]:
        """Get a specific user by ID."""
        return self._users.get(user_id)
    
    def create_user(self, name: str, avatar_id: str = "avatar_01") -> Optional[UserProfile]:
        """
        Create a new user profile.
        
        Args:
            name: Display name for the user
            avatar_id: ID of premade avatar or 'custom'
            
        Returns:
            New UserProfile or None if max users reached
        """
        if not self.can_create_user:
            return None
        
        user_id = str(uuid.uuid4())[:8]
        user = UserProfile(
            id=user_id,
            name=name,
            avatar_id=avatar_id,
        )
        
        self._users[user_id] = user
        
        # Auto-select as current if first user
        if self.user_count == 1:
            self._current_user_id = user_id
        
        self._save_users()
        return user
    
    def delete_user(self, user_id: str) -> bool:
        """
        Delete a user profile.
        
        Args:
            user_id: ID of user to delete
            
        Returns:
            True if deleted, False if not found
        """
        if user_id not in self._users:
            return False
        
        del self._users[user_id]
        
        # Clear current user if deleted
        if self._current_user_id == user_id:
            users = self.get_all_users()
            self._current_user_id = users[0].id if users else None
        
        self._save_users()
        return True
    
    def select_user(self, user_id: str) -> bool:
        """
        Select a user as the current active user.
        
        Args:
            user_id: ID of user to select
            
        Returns:
            True if selected, False if not found
        """
        if user_id not in self._users:
            return False
        
        self._current_user_id = user_id
        self._users[user_id].update_last_played()
        self._save_users()
        return True
    
    def update_user_name(self, user_id: str, new_name: str) -> bool:
        """Update a user's display name."""
        if user_id not in self._users:
            return False
        
        self._users[user_id].name = new_name
        self._save_users()
        return True
    
    def update_user_avatar(self, user_id: str, avatar_id: str, 
                          custom_path: Optional[str] = None) -> bool:
        """
        Update a user's avatar.
        
        Args:
            user_id: ID of user to update
            avatar_id: ID of premade avatar or 'custom'
            custom_path: Path to custom avatar image (if avatar_id is 'custom')
        """
        if user_id not in self._users:
            return False
        
        user = self._users[user_id]
        user.avatar_id = avatar_id
        user.avatar_custom_path = custom_path if avatar_id == 'custom' else None
        
        self._save_users()
        return True
    
    def update_statistics(self, user_id: str, 
                         score: int = 0,
                         lines_cleared: int = 0,
                         combo: int = 0,
                         streak: int = 0,
                         blocks_placed: int = 0,
                         block_types: Optional[Dict[str, int]] = None,
                         game_ended: bool = False,
                         time_seconds: int = 0) -> bool:
        """
        Update a user's statistics after gameplay.
        
        Args:
            user_id: ID of user to update
            score: Score to add
            lines_cleared: Lines cleared to add
            combo: Combo achieved (updates best if higher)
            streak: Streak achieved (updates longest if higher)
            blocks_placed: Blocks placed to add
            block_types: Dict of block type counts to add
            game_ended: Whether the game has ended
            time_seconds: Time played in this session
        """
        if user_id not in self._users:
            return False
        
        stats = self._users[user_id].statistics
        
        stats.total_score += score
        stats.total_lines_cleared += lines_cleared
        stats.total_blocks_placed += blocks_placed
        stats.total_time_played_seconds += time_seconds
        
        if score > stats.high_score:
            stats.high_score = score
        
        if combo > stats.best_combo:
            stats.best_combo = combo
        
        if streak > stats.longest_streak:
            stats.longest_streak = streak
        
        # Update block type counts
        if block_types:
            for block_type, count in block_types.items():
                current = stats.blocks_placed_by_type.get(block_type, 0)
                stats.blocks_placed_by_type[block_type] = current + count
        
        if game_ended:
            stats.games_played += 1
        
        self._save_users()
        return True
    
    def get_premade_avatars(self) -> List[dict]:
        """Get list of all premade avatars."""
        return PREMADE_AVATARS.copy()
    
    def get_dicebear_options(self) -> List[dict]:
        """Get list of DiceBear avatar style options."""
        return DICEBEAR_AVATAR_OPTIONS.copy()
    
    def set_dicebear_avatar(self, user_id: str, style: str) -> bool:
        """
        Set a DiceBear avatar for a user.
        
        Args:
            user_id: ID of user
            style: DiceBear style name (e.g., 'adventurer', 'bottts')
        """
        if user_id not in self._users:
            return False
        
        user = self._users[user_id]
        user.avatar_id = f"dicebear_{style.replace('-', '_')}"
        user.avatar_dicebear_style = style
        
        # Try to cache the avatar locally
        avatar_path = save_dicebear_avatar(self.data_dir, user_id, user_id, style)
        if avatar_path:
            user.avatar_custom_path = avatar_path
        
        self._save_users()
        return True
    
    def refresh_dicebear_avatar(self, user_id: str) -> bool:
        """Regenerate the DiceBear avatar with a new seed."""
        if user_id not in self._users:
            return False
        
        user = self._users[user_id]
        if not user.avatar_id.startswith('dicebear_'):
            return False
        
        style = user.avatar_dicebear_style or 'adventurer'
        new_seed = f"{user_id}_{datetime.now().timestamp()}"
        
        avatar_path = save_dicebear_avatar(self.data_dir, user_id, new_seed, style)
        if avatar_path:
            user.avatar_custom_path = avatar_path
            self._save_users()
            return True
        
        return False
    
    def save_game_state(self, user_id: str, game_state: dict) -> bool:
        """
        Save game state for a user.
        
        Args:
            user_id: ID of user to save game for
            game_state: Game state dictionary from Game.to_dict()
        """
        if user_id not in self._users:
            return False
        
        self._users[user_id].saved_game = game_state
        self._save_users()
        return True
    
    def get_saved_game(self, user_id: str) -> Optional[dict]:
        """
        Get saved game state for a user.
        
        Args:
            user_id: ID of user
            
        Returns:
            Game state dict or None if no saved game
        """
        if user_id not in self._users:
            return None
        return self._users[user_id].saved_game
    
    def clear_saved_game(self, user_id: str) -> bool:
        """
        Clear saved game state for a user.
        
        Args:
            user_id: ID of user
        """
        if user_id not in self._users:
            return False
        
        self._users[user_id].saved_game = None
        self._save_users()
        return True
    
    def has_saved_game(self, user_id: str) -> bool:
        """Check if user has a saved game."""
        if user_id not in self._users:
            return False
        return self._users[user_id].saved_game is not None
