"""
Statistics module for Block Blast.

Provides detailed statistics tracking and analysis.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class GameSession:
    """Record of a single game session."""
    score: int
    lines_cleared: int
    blocks_placed: int
    best_combo: int
    longest_streak: int
    duration_seconds: int
    timestamp: str
    block_types_used: Dict[str, int]
    
    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "lines_cleared": self.lines_cleared,
            "blocks_placed": self.blocks_placed,
            "best_combo": self.best_combo,
            "longest_streak": self.longest_streak,
            "duration_seconds": self.duration_seconds,
            "timestamp": self.timestamp,
            "block_types_used": self.block_types_used,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'GameSession':
        return cls(
            score=data.get("score", 0),
            lines_cleared=data.get("lines_cleared", 0),
            blocks_placed=data.get("blocks_placed", 0),
            best_combo=data.get("best_combo", 0),
            longest_streak=data.get("longest_streak", 0),
            duration_seconds=data.get("duration_seconds", 0),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
            block_types_used=data.get("block_types_used", {}),
        )


class Statistics:
    """
    Comprehensive statistics tracking for Block Blast.
    
    Tracks both aggregate stats and per-game history.
    """
    
    def __init__(self):
        self._games: List[GameSession] = []
    
    def record_game(self, session: GameSession):
        """Record a completed game session."""
        self._games.append(session)
    
    @property
    def total_games(self) -> int:
        return len(self._games)
    
    @property
    def total_score(self) -> int:
        return sum(g.score for g in self._games)
    
    @property
    def high_score(self) -> int:
        if not self._games:
            return 0
        return max(g.score for g in self._games)
    
    @property
    def average_score(self) -> float:
        if not self._games:
            return 0.0
        return self.total_score / self.total_games
    
    @property
    def total_lines_cleared(self) -> int:
        return sum(g.lines_cleared for g in self._games)
    
    @property
    def average_lines_per_game(self) -> float:
        if not self._games:
            return 0.0
        return self.total_lines_cleared / self.total_games
    
    @property
    def best_combo(self) -> int:
        if not self._games:
            return 0
        return max(g.best_combo for g in self._games)
    
    @property
    def longest_streak(self) -> int:
        if not self._games:
            return 0
        return max(g.longest_streak for g in self._games)
    
    @property
    def total_blocks_placed(self) -> int:
        return sum(g.blocks_placed for g in self._games)
    
    @property
    def total_time_played_seconds(self) -> int:
        return sum(g.duration_seconds for g in self._games)
    
    @property
    def average_game_duration_seconds(self) -> float:
        if not self._games:
            return 0.0
        return self.total_time_played_seconds / self.total_games
    
    def get_block_type_stats(self) -> Dict[str, int]:
        """Get total count of each block type placed."""
        totals: Dict[str, int] = {}
        for game in self._games:
            for block_type, count in game.block_types_used.items():
                totals[block_type] = totals.get(block_type, 0) + count
        return totals
    
    def get_favorite_block(self) -> Optional[str]:
        """Get the most frequently placed block type."""
        stats = self.get_block_type_stats()
        if not stats:
            return None
        return max(stats, key=stats.get)
    
    def get_recent_games(self, count: int = 10) -> List[GameSession]:
        """Get the most recent games."""
        return self._games[-count:][::-1]
    
    def get_top_scores(self, count: int = 10) -> List[GameSession]:
        """Get the highest scoring games."""
        sorted_games = sorted(self._games, key=lambda g: g.score, reverse=True)
        return sorted_games[:count]
    
    def format_time(self, seconds: int) -> str:
        """Format seconds as readable time string."""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"
    
    def get_summary(self) -> Dict[str, any]:
        """Get a summary of all statistics."""
        return {
            "total_games": self.total_games,
            "high_score": self.high_score,
            "average_score": round(self.average_score, 1),
            "total_score": self.total_score,
            "total_lines_cleared": self.total_lines_cleared,
            "average_lines_per_game": round(self.average_lines_per_game, 1),
            "best_combo": self.best_combo,
            "longest_streak": self.longest_streak,
            "total_blocks_placed": self.total_blocks_placed,
            "total_time_played": self.format_time(self.total_time_played_seconds),
            "average_game_duration": self.format_time(int(self.average_game_duration_seconds)),
            "favorite_block": self.get_favorite_block(),
            "block_type_stats": self.get_block_type_stats(),
        }
    
    def to_dict(self) -> dict:
        return {
            "games": [g.to_dict() for g in self._games],
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Statistics':
        stats = cls()
        stats._games = [GameSession.from_dict(g) for g in data.get("games", [])]
        return stats
