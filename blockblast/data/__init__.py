"""
Data management module for Block Blast.

Handles user profiles, statistics, settings, and persistence.
"""

from blockblast.data.user_manager import UserManager, UserProfile
from blockblast.data.statistics import Statistics
from blockblast.data.settings import Settings, Theme

__all__ = [
    "UserManager",
    "UserProfile", 
    "Statistics",
    "Settings",
    "Theme",
]
