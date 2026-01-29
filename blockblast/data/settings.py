"""
Settings module for Block Blast.

Handles theme settings, user preferences, and persistence.
"""

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Tuple, Optional


class ThemeMode(Enum):
    """Available theme modes."""
    DARK = "dark"
    LIGHT = "light"
    CUSTOM = "custom"


@dataclass
class Theme:
    """
    Theme configuration for Block Blast UI.
    
    All colors are RGB tuples.
    """
    mode: ThemeMode = ThemeMode.DARK
    
    # Background colors
    background: Tuple[int, int, int] = (20, 20, 35)
    board_bg: Tuple[int, int, int] = (35, 35, 55)
    
    # Grid colors
    grid_line: Tuple[int, int, int] = (50, 50, 75)
    empty_cell: Tuple[int, int, int] = (45, 45, 65)
    cell_border: Tuple[int, int, int] = (60, 60, 85)
    
    # Text colors
    text_primary: Tuple[int, int, int] = (255, 255, 255)
    text_secondary: Tuple[int, int, int] = (150, 150, 170)
    text_accent: Tuple[int, int, int] = (255, 220, 80)
    
    # UI element colors
    button_bg: Tuple[int, int, int] = (60, 60, 90)
    button_hover: Tuple[int, int, int] = (80, 80, 120)
    button_text: Tuple[int, int, int] = (255, 255, 255)
    
    # Highlight colors
    highlight_valid: Tuple[int, int, int, int] = (100, 255, 150, 100)
    highlight_invalid: Tuple[int, int, int, int] = (255, 100, 100, 100)
    highlight_clear: Tuple[int, int, int] = (255, 230, 100)  # Pulsing yellow
    
    # Overlay
    overlay: Tuple[int, int, int, int] = (0, 0, 0, 180)
    
    # Custom accent (for custom theme mode)
    custom_hue: int = 220  # 0-360 hue value
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "mode": self.mode.value,
            "background": list(self.background),
            "board_bg": list(self.board_bg),
            "grid_line": list(self.grid_line),
            "empty_cell": list(self.empty_cell),
            "cell_border": list(self.cell_border),
            "text_primary": list(self.text_primary),
            "text_secondary": list(self.text_secondary),
            "text_accent": list(self.text_accent),
            "button_bg": list(self.button_bg),
            "button_hover": list(self.button_hover),
            "button_text": list(self.button_text),
            "highlight_valid": list(self.highlight_valid),
            "highlight_invalid": list(self.highlight_invalid),
            "highlight_clear": list(self.highlight_clear),
            "overlay": list(self.overlay),
            "custom_hue": self.custom_hue,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Theme':
        """Create from dictionary."""
        theme = cls()
        theme.mode = ThemeMode(data.get("mode", "dark"))
        
        if "background" in data:
            theme.background = tuple(data["background"])
        if "board_bg" in data:
            theme.board_bg = tuple(data["board_bg"])
        if "grid_line" in data:
            theme.grid_line = tuple(data["grid_line"])
        if "empty_cell" in data:
            theme.empty_cell = tuple(data["empty_cell"])
        if "cell_border" in data:
            theme.cell_border = tuple(data["cell_border"])
        if "text_primary" in data:
            theme.text_primary = tuple(data["text_primary"])
        if "text_secondary" in data:
            theme.text_secondary = tuple(data["text_secondary"])
        if "text_accent" in data:
            theme.text_accent = tuple(data["text_accent"])
        if "button_bg" in data:
            theme.button_bg = tuple(data["button_bg"])
        if "button_hover" in data:
            theme.button_hover = tuple(data["button_hover"])
        if "button_text" in data:
            theme.button_text = tuple(data["button_text"])
        if "highlight_valid" in data:
            theme.highlight_valid = tuple(data["highlight_valid"])
        if "highlight_invalid" in data:
            theme.highlight_invalid = tuple(data["highlight_invalid"])
        if "highlight_clear" in data:
            theme.highlight_clear = tuple(data["highlight_clear"])
        if "overlay" in data:
            theme.overlay = tuple(data["overlay"])
        if "custom_hue" in data:
            theme.custom_hue = data["custom_hue"]
        
        return theme


def hsl_to_rgb(h: int, s: float, l: float) -> Tuple[int, int, int]:
    """
    Convert HSL to RGB.
    
    Args:
        h: Hue (0-360)
        s: Saturation (0-1)
        l: Lightness (0-1)
    
    Returns:
        RGB tuple (0-255 each)
    """
    h = h % 360
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    
    if 0 <= h < 60:
        r, g, b = c, x, 0
    elif 60 <= h < 120:
        r, g, b = x, c, 0
    elif 120 <= h < 180:
        r, g, b = 0, c, x
    elif 180 <= h < 240:
        r, g, b = 0, x, c
    elif 240 <= h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    
    return (
        int((r + m) * 255),
        int((g + m) * 255),
        int((b + m) * 255),
    )


def create_dark_theme() -> Theme:
    """Create the default dark theme."""
    return Theme(
        mode=ThemeMode.DARK,
        background=(20, 20, 35),
        board_bg=(35, 35, 55),
        grid_line=(50, 50, 75),
        empty_cell=(45, 45, 65),
        cell_border=(60, 60, 85),
        text_primary=(255, 255, 255),
        text_secondary=(150, 150, 170),
        text_accent=(255, 220, 80),
        button_bg=(60, 60, 90),
        button_hover=(80, 80, 120),
        button_text=(255, 255, 255),
        highlight_valid=(100, 255, 150, 100),
        highlight_invalid=(255, 100, 100, 100),
        highlight_clear=(255, 230, 100),
        overlay=(0, 0, 0, 180),
    )


def create_light_theme() -> Theme:
    """Create a light theme."""
    return Theme(
        mode=ThemeMode.LIGHT,
        background=(240, 242, 250),
        board_bg=(255, 255, 255),
        grid_line=(200, 205, 220),
        empty_cell=(235, 238, 248),
        cell_border=(180, 185, 200),
        text_primary=(30, 30, 50),
        text_secondary=(100, 105, 130),
        text_accent=(220, 150, 0),
        button_bg=(220, 225, 240),
        button_hover=(200, 205, 225),
        button_text=(30, 30, 50),
        highlight_valid=(100, 200, 100, 100),
        highlight_invalid=(200, 100, 100, 100),
        highlight_clear=(255, 200, 50),
        overlay=(255, 255, 255, 200),
    )


def create_custom_theme(hue: int) -> Theme:
    """
    Create a custom theme based on a hue value.
    
    Args:
        hue: Base hue (0-360)
    """
    # Generate colors based on hue
    bg = hsl_to_rgb(hue, 0.3, 0.12)
    board = hsl_to_rgb(hue, 0.25, 0.18)
    grid = hsl_to_rgb(hue, 0.2, 0.25)
    empty = hsl_to_rgb(hue, 0.2, 0.22)
    border = hsl_to_rgb(hue, 0.2, 0.3)
    accent = hsl_to_rgb((hue + 40) % 360, 0.9, 0.6)
    button = hsl_to_rgb(hue, 0.25, 0.28)
    button_hov = hsl_to_rgb(hue, 0.3, 0.35)
    
    return Theme(
        mode=ThemeMode.CUSTOM,
        background=bg,
        board_bg=board,
        grid_line=grid,
        empty_cell=empty,
        cell_border=border,
        text_primary=(255, 255, 255),
        text_secondary=(180, 185, 195),
        text_accent=accent,
        button_bg=button,
        button_hover=button_hov,
        button_text=(255, 255, 255),
        highlight_valid=(100, 255, 150, 100),
        highlight_invalid=(255, 100, 100, 100),
        highlight_clear=(255, 230, 100),
        overlay=(0, 0, 0, 180),
        custom_hue=hue,
    )


@dataclass
class Settings:
    """
    Application settings for Block Blast.
    """
    theme: Theme = field(default_factory=create_dark_theme)
    sound_enabled: bool = True
    sound_volume: float = 0.7  # 0.0 - 1.0
    particle_effects: bool = True
    show_ghost_piece: bool = True
    show_line_clear_preview: bool = True
    fullscreen: bool = False
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "theme": self.theme.to_dict(),
            "sound_enabled": self.sound_enabled,
            "sound_volume": self.sound_volume,
            "particle_effects": self.particle_effects,
            "show_ghost_piece": self.show_ghost_piece,
            "show_line_clear_preview": self.show_line_clear_preview,
            "fullscreen": self.fullscreen,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Settings':
        """Create from dictionary."""
        settings = cls()
        
        if "theme" in data:
            settings.theme = Theme.from_dict(data["theme"])
        
        settings.sound_enabled = data.get("sound_enabled", True)
        settings.sound_volume = data.get("sound_volume", 0.7)
        settings.particle_effects = data.get("particle_effects", True)
        settings.show_ghost_piece = data.get("show_ghost_piece", True)
        settings.show_line_clear_preview = data.get("show_line_clear_preview", True)
        settings.fullscreen = data.get("fullscreen", False)
        
        return settings
    
    def save(self, path: Path):
        """Save settings to JSON file."""
        with open(path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, path: Path) -> 'Settings':
        """Load settings from JSON file."""
        if not path.exists():
            return cls()
        
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            return cls.from_dict(data)
        except (json.JSONDecodeError, KeyError):
            return cls()
    
    def set_theme_mode(self, mode: ThemeMode, custom_hue: int = 220):
        """
        Set the theme mode.
        
        Args:
            mode: Theme mode to set
            custom_hue: Hue for custom theme (0-360)
        """
        if mode == ThemeMode.DARK:
            self.theme = create_dark_theme()
        elif mode == ThemeMode.LIGHT:
            self.theme = create_light_theme()
        elif mode == ThemeMode.CUSTOM:
            self.theme = create_custom_theme(custom_hue)
