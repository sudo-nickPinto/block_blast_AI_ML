"""
Main application window for Block Blast game.

Pygame-based UI with multiple screens:
- User selection screen
- Home/menu screen
- Game screen
- Statistics screen
- Settings screen
"""

import pygame
import sys
import math
import time
from pathlib import Path
from typing import Optional, Tuple, List, Callable
from enum import Enum

from blockblast.core.game import Game, GameState
from blockblast.core.blocks import Block, BLOCK_COLORS_PALETTE
from blockblast.data.user_manager import UserManager, UserProfile, PREMADE_AVATARS
from blockblast.data.settings import (
    Settings, Theme, ThemeMode, 
    create_dark_theme, create_light_theme, create_custom_theme
)
from blockblast.ui.sounds import SoundManager, get_sound_manager, play_sound
from blockblast.ui.particles import ParticleSystem, get_particle_system


# ============================================================================
# SCREEN STATES
# ============================================================================

class Screen(Enum):
    """Application screens."""
    USER_SELECT = "user_select"
    HOME = "home"
    GAME = "game"
    STATISTICS = "statistics"
    SETTINGS = "settings"
    PROFILE_EDIT = "profile_edit"


# ============================================================================
# UI HELPERS
# ============================================================================

class Button:
    """A clickable button."""
    
    def __init__(self, rect: pygame.Rect, text: str, 
                 font: pygame.font.Font,
                 bg_color: Tuple[int, int, int],
                 hover_color: Tuple[int, int, int],
                 text_color: Tuple[int, int, int],
                 border_radius: int = 10,
                 icon: Optional[str] = None):
        self.rect = rect
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_radius = border_radius
        self.icon = icon
        self.hovered = False
    
    def update(self, mouse_pos: Tuple[int, int]):
        """Update hover state."""
        self.hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, screen: pygame.Surface):
        """Draw the button."""
        color = self.hover_color if self.hovered else self.bg_color
        pygame.draw.rect(screen, color, self.rect, border_radius=self.border_radius)
        
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def is_clicked(self, pos: Tuple[int, int]) -> bool:
        """Check if button was clicked."""
        return self.rect.collidepoint(pos)


class Slider:
    """A horizontal slider control."""
    
    def __init__(self, rect: pygame.Rect, min_val: float, max_val: float,
                 value: float, theme: Theme):
        self.rect = rect
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.theme = theme
        self.dragging = False
    
    @property
    def handle_x(self) -> int:
        """Get handle X position."""
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        return int(self.rect.x + ratio * self.rect.width)
    
    def update(self, mouse_pos: Tuple[int, int], mouse_down: bool):
        """Update slider state."""
        if mouse_down:
            # Check if clicking on track or handle
            expanded_rect = self.rect.inflate(0, 20)
            if expanded_rect.collidepoint(mouse_pos) or self.dragging:
                self.dragging = True
                # Calculate new value
                ratio = (mouse_pos[0] - self.rect.x) / self.rect.width
                ratio = max(0, min(1, ratio))
                self.value = self.min_val + ratio * (self.max_val - self.min_val)
        else:
            self.dragging = False
    
    def draw(self, screen: pygame.Surface):
        """Draw the slider."""
        # Track
        track_rect = pygame.Rect(
            self.rect.x, self.rect.centery - 3,
            self.rect.width, 6
        )
        pygame.draw.rect(screen, self.theme.cell_border, track_rect, border_radius=3)
        
        # Filled portion
        filled_width = self.handle_x - self.rect.x
        if filled_width > 0:
            filled_rect = pygame.Rect(
                self.rect.x, self.rect.centery - 3,
                filled_width, 6
            )
            pygame.draw.rect(screen, self.theme.text_accent, filled_rect, border_radius=3)
        
        # Handle
        handle_rect = pygame.Rect(
            self.handle_x - 10, self.rect.centery - 10,
            20, 20
        )
        pygame.draw.circle(screen, self.theme.text_primary, handle_rect.center, 10)


def draw_avatar(screen: pygame.Surface, avatar_info: dict, 
                x: int, y: int, size: int):
    """Draw an avatar."""
    # Try to load custom or DiceBear image
    if avatar_info.get("type") in ("custom", "dicebear") and avatar_info.get("path"):
        try:
            img = pygame.image.load(avatar_info["path"])
            img = pygame.transform.smoothscale(img, (size, size))
            screen.blit(img, (x, y))
            return
        except:
            pass
    
    # Draw premade avatar (fallback)
    color_str = avatar_info.get("color", "#54A0FF")
    # Parse hex color
    color = tuple(int(color_str[i:i+2], 16) for i in (1, 3, 5))
    shape = avatar_info.get("shape", "circle")
    
    center = (x + size // 2, y + size // 2)
    
    if shape == "circle":
        pygame.draw.circle(screen, color, center, size // 2)
        pygame.draw.circle(screen, (255, 255, 255), center, size // 2, 2)
    elif shape == "square":
        rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(screen, color, rect, border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=8)
    elif shape == "diamond":
        points = [
            (center[0], y),
            (x + size, center[1]),
            (center[0], y + size),
            (x, center[1]),
        ]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, (255, 255, 255), points, 2)


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class BlockBlastApp:
    """
    Main Block Blast game application.
    
    Manages all screens and game state.
    """
    
    def __init__(self, ai_assist: bool = False):
        """Initialize the application."""
        pygame.init()
        
        # Get display info for fullscreen sizing
        display_info = pygame.display.Info()
        self.display_width = display_info.current_w
        self.display_height = display_info.current_h
        
        # Window sizing - aim for 16:9 or fit to screen
        self.window_width = min(1200, self.display_width - 100)
        self.window_height = min(900, self.display_height - 100)
        
        # Initialize display
        self.screen = pygame.display.set_mode(
            (self.window_width, self.window_height),
            pygame.RESIZABLE
        )
        pygame.display.set_caption("Block Blast")
        
        self.clock = pygame.time.Clock()
        
        # Initialize data managers
        self.user_manager = UserManager()
        self.settings = Settings.load(self.user_manager.data_dir / "settings.json")
        
        # Apply theme
        self.theme = self.settings.theme
        
        # Initialize sounds and particles
        self.sound_manager = get_sound_manager()
        self.sound_manager.set_enabled(self.settings.sound_enabled)
        self.sound_manager.set_volume(self.settings.sound_volume)
        
        self.particle_system = get_particle_system()
        self.particle_system.enabled = self.settings.particle_effects
        
        # Fonts
        self._init_fonts()
        
        # Game state
        self.game: Optional[Game] = None
        self.ai_assist = ai_assist
        
        # Screen state
        self.current_screen = Screen.USER_SELECT
        if self.user_manager.current_user:
            self.current_screen = Screen.HOME
        
        # Drag state for game
        self.dragging_block: Optional[int] = None
        self.drag_offset: Tuple[int, int] = (0, 0)
        self.mouse_pos: Tuple[int, int] = (0, 0)
        self.mouse_down = False
        
        # Animation timers
        self.pulse_timer = 0.0
        self.game_start_time = 0.0
        
        # UI elements cache
        self.buttons: List[Button] = []
        
        # Settings UI state
        self.selected_avatar_id: Optional[str] = None
        self.editing_name = False
        self.name_input = ""
        self.hue_slider: Optional[Slider] = None
        self.profile_edit_source: Screen = Screen.SETTINGS  # Track where we came from
        self.has_unsaved_changes = False
        
        # Layout calculations
        self._calculate_layout()
        
        self.running = True
    
    def _init_fonts(self):
        """Initialize fonts."""
        try:
            # Try to use a nice font if available
            self.font_title = pygame.font.Font(None, 72)
            self.font_large = pygame.font.Font(None, 56)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_small = pygame.font.Font(None, 28)
            self.font_tiny = pygame.font.Font(None, 22)
        except:
            self.font_title = pygame.font.SysFont(None, 72)
            self.font_large = pygame.font.SysFont(None, 56)
            self.font_medium = pygame.font.SysFont(None, 36)
            self.font_small = pygame.font.SysFont(None, 28)
            self.font_tiny = pygame.font.SysFont(None, 22)
    
    def _calculate_layout(self):
        """Calculate layout based on window size."""
        w, h = self.window_width, self.window_height
        
        # Board sizing - make it large but leave room for blocks
        self.board_size = 8
        max_board_height = int(h * 0.55)
        self.cell_size = min(60, max_board_height // self.board_size)
        
        self.board_width = self.board_size * self.cell_size
        self.board_height = self.board_size * self.cell_size
        self.board_x = (w - self.board_width) // 2
        self.board_y = int(h * 0.15)
        
        # Block selection area
        self.blocks_y = self.board_y + self.board_height + 30
        self.block_display_size = min(40, self.cell_size - 5)
        
        # Score area
        self.score_y = 30
    
    def run(self) -> None:
        """Main application loop."""
        last_time = time.time()
        
        while self.running:
            # Calculate delta time
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time
            
            self._handle_events()
            self._update(dt)
            self._render()
            self.clock.tick(60)
        
        # Save game state and settings on exit
        self._save_current_game()
        self.settings.save(self.user_manager.data_dir / "settings.json")
        pygame.quit()
    
    def _handle_events(self) -> None:
        """Process input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.VIDEORESIZE:
                self.window_width = event.w
                self.window_height = event.h
                self.screen = pygame.display.set_mode(
                    (self.window_width, self.window_height),
                    pygame.RESIZABLE
                )
                self._calculate_layout()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_down = True
                    self._on_click(event.pos)
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.mouse_down = False
                    self._on_release(event.pos)
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.KEYDOWN:
                self._on_key(event.key, event.unicode)
    
    def _on_click(self, pos: Tuple[int, int]) -> None:
        """Handle mouse click."""
        play_sound("click")
        
        if self.current_screen == Screen.GAME:
            self._on_game_click(pos)
        elif self.current_screen == Screen.USER_SELECT:
            self._on_user_select_click(pos)
        elif self.current_screen == Screen.HOME:
            self._on_home_click(pos)
        elif self.current_screen == Screen.STATISTICS:
            self._on_stats_click(pos)
        elif self.current_screen == Screen.SETTINGS:
            self._on_settings_click(pos)
        elif self.current_screen == Screen.PROFILE_EDIT:
            self._on_profile_edit_click(pos)
    
    def _on_release(self, pos: Tuple[int, int]) -> None:
        """Handle mouse release."""
        if self.current_screen == Screen.GAME:
            self._on_game_release(pos)
    
    def _on_key(self, key: int, unicode: str) -> None:
        """Handle key press."""
        if self.editing_name:
            if key == pygame.K_RETURN:
                self.editing_name = False
                # Mark as having unsaved changes (don't auto-save here)
                if self.name_input:
                    self.has_unsaved_changes = True
            elif key == pygame.K_BACKSPACE:
                self.name_input = self.name_input[:-1]
                self.has_unsaved_changes = True
            elif key == pygame.K_ESCAPE:
                self.editing_name = False
            elif unicode and len(self.name_input) < 20:
                self.name_input += unicode
                self.has_unsaved_changes = True
            return
        
        if key == pygame.K_ESCAPE:
            if self.current_screen == Screen.GAME:
                self._save_current_game()
                self.current_screen = Screen.HOME
            elif self.current_screen in (Screen.STATISTICS, Screen.SETTINGS, Screen.PROFILE_EDIT):
                self.current_screen = Screen.HOME
        elif key == pygame.K_r and self.current_screen == Screen.GAME:
            self._start_new_game()
    
    def _update(self, dt: float) -> None:
        """Update game state."""
        self.pulse_timer += dt
        self.particle_system.update(dt)
        
        # Update buttons hover state
        for button in self.buttons:
            button.update(self.mouse_pos)
        
        # Update sliders
        if self.hue_slider and self.current_screen == Screen.SETTINGS:
            self.hue_slider.update(self.mouse_pos, self.mouse_down)
            if self.hue_slider.dragging:
                self.settings.set_theme_mode(ThemeMode.CUSTOM, int(self.hue_slider.value))
                self.theme = self.settings.theme
    
    def _render(self) -> None:
        """Render current screen."""
        self.screen.fill(self.theme.background)
        
        if self.current_screen == Screen.USER_SELECT:
            self._render_user_select()
        elif self.current_screen == Screen.HOME:
            self._render_home()
        elif self.current_screen == Screen.GAME:
            self._render_game()
        elif self.current_screen == Screen.STATISTICS:
            self._render_statistics()
        elif self.current_screen == Screen.SETTINGS:
            self._render_settings()
        elif self.current_screen == Screen.PROFILE_EDIT:
            self._render_profile_edit()
        
        # Draw particles on top
        self.particle_system.draw(self.screen)
        
        pygame.display.flip()
    
    # ========================================================================
    # USER SELECT SCREEN
    # ========================================================================
    
    def _render_user_select(self):
        """Render user selection screen."""
        w, h = self.window_width, self.window_height
        
        # Title
        title = self.font_title.render("Block Blast", True, self.theme.text_primary)
        title_rect = title.get_rect(centerx=w//2, top=50)
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("Select Player", True, self.theme.text_secondary)
        sub_rect = subtitle.get_rect(centerx=w//2, top=title_rect.bottom + 10)
        self.screen.blit(subtitle, sub_rect)
        
        # User list
        users = self.user_manager.get_all_users()
        start_y = sub_rect.bottom + 40
        
        self.buttons.clear()
        
        for i, user in enumerate(users):
            y = start_y + i * 80
            if y > h - 150:
                break
            
            # User card (clickable area for selection)
            card_rect = pygame.Rect(w//2 - 200, y, 300, 70)
            pygame.draw.rect(self.screen, self.theme.button_bg, card_rect, border_radius=10)
            
            # Avatar
            avatar_info = user.get_avatar_info()
            draw_avatar(self.screen, avatar_info, card_rect.x + 15, y + 10, 50)
            
            # Name
            name_text = self.font_medium.render(user.name, True, self.theme.text_primary)
            self.screen.blit(name_text, (card_rect.x + 80, y + 12))
            
            # High score
            score_text = self.font_small.render(
                f"High Score: {user.statistics.high_score}",
                True, self.theme.text_secondary
            )
            self.screen.blit(score_text, (card_rect.x + 80, y + 40))
            
            # Store for click detection (select user)
            btn = Button(card_rect, "", self.font_medium, 
                        self.theme.button_bg, self.theme.button_hover,
                        self.theme.text_primary)
            btn._user_id = user.id
            btn._action = "select_user"
            self.buttons.append(btn)
            
            # Edit button
            edit_rect = pygame.Rect(w//2 + 110, y + 15, 40, 40)
            pygame.draw.rect(self.screen, self.theme.text_accent, edit_rect, border_radius=8)
            edit_text = self.font_small.render("✎", True, self.theme.background)
            self.screen.blit(edit_text, edit_text.get_rect(center=edit_rect.center))
            
            edit_btn = Button(edit_rect, "Edit", self.font_small,
                            self.theme.text_accent, self.theme.text_accent,
                            self.theme.background)
            edit_btn._user_id = user.id
            edit_btn._action = "edit_user"
            self.buttons.append(edit_btn)
            
            # Delete button
            delete_rect = pygame.Rect(w//2 + 160, y + 15, 40, 40)
            delete_color = (200, 80, 80)  # Red-ish
            pygame.draw.rect(self.screen, delete_color, delete_rect, border_radius=8)
            delete_text = self.font_small.render("✕", True, (255, 255, 255))
            self.screen.blit(delete_text, delete_text.get_rect(center=delete_rect.center))
            
            delete_btn = Button(delete_rect, "Delete", self.font_small,
                              delete_color, delete_color, (255, 255, 255))
            delete_btn._user_id = user.id
            delete_btn._action = "delete_user"
            self.buttons.append(delete_btn)
        
        # Create new user button
        new_btn_rect = pygame.Rect(w//2 - 100, h - 120, 200, 50)
        pygame.draw.rect(self.screen, self.theme.text_accent, new_btn_rect, border_radius=10)
        new_text = self.font_medium.render("+ New Player", True, self.theme.background)
        new_rect = new_text.get_rect(center=new_btn_rect.center)
        self.screen.blit(new_text, new_rect)
        
        btn = Button(new_btn_rect, "", self.font_medium,
                    self.theme.text_accent, self.theme.text_accent,
                    self.theme.background)
        btn._action = "new_user"
        self.buttons.append(btn)
        
        # User count
        count_text = self.font_tiny.render(
            f"{self.user_manager.user_count} players",
            True, self.theme.text_secondary
        )
        count_rect = count_text.get_rect(centerx=w//2, bottom=h - 20)
        self.screen.blit(count_text, count_rect)
    
    def _on_user_select_click(self, pos: Tuple[int, int]):
        """Handle click on user select screen."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                action = getattr(btn, '_action', None)
                user_id = getattr(btn, '_user_id', None)
                
                if action == "select_user" and user_id:
                    self.user_manager.select_user(user_id)
                    self.current_screen = Screen.HOME
                    return
                elif action == "edit_user" and user_id:
                    # Edit this user's profile
                    user = self.user_manager.get_user(user_id)
                    if user:
                        self.user_manager.select_user(user_id)
                        self.current_screen = Screen.PROFILE_EDIT
                        self.name_input = user.name
                        self.selected_avatar_id = user.avatar_id
                        self.profile_edit_source = Screen.USER_SELECT
                        self.has_unsaved_changes = False
                    return
                elif action == "delete_user" and user_id:
                    # Delete this user
                    self.user_manager.delete_user(user_id)
                    return
                elif action == "new_user":
                    # Create a new user with default name
                    user = self.user_manager.create_user(
                        f"Player {self.user_manager.user_count + 1}"
                    )
                    if user:
                        self.user_manager.select_user(user.id)
                        self.current_screen = Screen.PROFILE_EDIT
                        self.name_input = user.name
                        self.selected_avatar_id = user.avatar_id
                        self.profile_edit_source = Screen.USER_SELECT
                        self.has_unsaved_changes = True  # New user needs saving
                    return
    
    # ========================================================================
    # HOME SCREEN
    # ========================================================================
    
    def _render_home(self):
        """Render home/menu screen."""
        w, h = self.window_width, self.window_height
        user = self.user_manager.current_user
        
        # Title
        title = self.font_title.render("Block Blast", True, self.theme.text_primary)
        title_rect = title.get_rect(centerx=w//2, top=50)
        self.screen.blit(title, title_rect)
        
        # User info bar
        if user:
            # Avatar
            avatar_info = user.get_avatar_info()
            draw_avatar(self.screen, avatar_info, 20, 20, 60)
            
            # Name
            name_text = self.font_medium.render(user.name, True, self.theme.text_primary)
            self.screen.blit(name_text, (90, 25))
            
            # High score badge
            score_text = self.font_small.render(
                f"Best: {user.statistics.high_score}",
                True, self.theme.text_accent
            )
            self.screen.blit(score_text, (90, 55))
        
        # Menu buttons
        self.buttons.clear()
        button_width = 280
        button_height = 60
        center_x = w // 2
        start_y = h // 2 - 80
        
        # Check if user has a saved game
        has_saved = user and self.user_manager.has_saved_game(user.id)
        
        menu_items = [
            ("Resume" if has_saved else "Play", "play"),
            ("Statistics", "statistics"),
            ("Settings", "settings"),
            ("Select Player", "switch_player"),
        ]
        
        for i, (text, action) in enumerate(menu_items):
            y = start_y + i * 80
            btn_rect = pygame.Rect(center_x - button_width//2, y, button_width, button_height)
            
            if action == "play":
                color = self.theme.text_accent
                hover = tuple(min(c + 30, 255) for c in color)
                text_color = self.theme.background
            else:
                color = self.theme.button_bg
                hover = self.theme.button_hover
                text_color = self.theme.text_primary
            
            pygame.draw.rect(self.screen, color, btn_rect, border_radius=15)
            btn_text = self.font_medium.render(text, True, text_color)
            text_rect = btn_text.get_rect(center=btn_rect.center)
            self.screen.blit(btn_text, text_rect)
            
            btn = Button(btn_rect, text, self.font_medium, color, hover, text_color)
            btn._action = action
            self.buttons.append(btn)
    
    def _on_home_click(self, pos: Tuple[int, int]):
        """Handle click on home screen."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                action = getattr(btn, '_action', None)
                if action == "play":
                    self._load_or_start_game()
                    self.current_screen = Screen.GAME
                elif action == "statistics":
                    self.current_screen = Screen.STATISTICS
                elif action == "settings":
                    self.current_screen = Screen.SETTINGS
                    # Initialize hue slider
                    self.hue_slider = Slider(
                        pygame.Rect(self.window_width//2 - 150, 400, 300, 30),
                        0, 360, self.theme.custom_hue, self.theme
                    )
                elif action == "switch_player":
                    self.current_screen = Screen.USER_SELECT
    
    # ========================================================================
    # GAME SCREEN
    # ========================================================================
    
    def _load_or_start_game(self):
        """Load saved game if available, otherwise start new game."""
        user = self.user_manager.current_user
        if user:
            saved_game = self.user_manager.get_saved_game(user.id)
            if saved_game:
                self.game = Game.from_dict(saved_game)
                self.game_start_time = time.time()
                self.dragging_block = None
                return
        
        self._start_new_game()
    
    def _start_new_game(self):
        """Start a new game."""
        self.game = Game()
        self.game_start_time = time.time()
        self.dragging_block = None
        
        # Clear any saved game for current user
        user = self.user_manager.current_user
        if user:
            self.user_manager.clear_saved_game(user.id)
    
    def _save_current_game(self):
        """Save the current game state for the user."""
        user = self.user_manager.current_user
        if user and self.game and not self.game.is_game_over:
            if self.game.has_active_game():
                self.user_manager.save_game_state(user.id, self.game.to_dict())
    
    def _render_game(self):
        """Render the game screen."""
        if not self.game:
            self._start_new_game()
        
        self._draw_game_header()
        self._draw_board()
        self._draw_ghost_piece()
        self._draw_line_clear_preview()
        self._draw_available_blocks()
        self._draw_game_ui()
        
        if self.game.is_game_over:
            self._draw_game_over()
    
    def _draw_game_header(self):
        """Draw score and combo."""
        w = self.window_width
        
        # Score
        score_text = self.font_large.render(str(self.game.score), True, self.theme.text_primary)
        score_rect = score_text.get_rect(centerx=w//2, top=self.score_y)
        self.screen.blit(score_text, score_rect)
        
        # Best
        user = self.user_manager.current_user
        best = user.statistics.high_score if user else 0
        best_text = self.font_tiny.render(f"Best: {max(best, self.game.score)}", True, self.theme.text_secondary)
        best_rect = best_text.get_rect(centerx=w//2, top=score_rect.bottom + 5)
        self.screen.blit(best_text, best_rect)
        
        # Combo
        if self.game.combo_streak > 0:
            # Pulsing effect
            pulse = abs(math.sin(self.pulse_timer * 4)) * 0.3 + 0.7
            size = int(36 * pulse)
            combo_font = pygame.font.Font(None, size + 20)
            combo_text = combo_font.render(f"Combo {self.game.combo_streak}x", True, self.theme.text_accent)
            combo_rect = combo_text.get_rect(centerx=w//2, top=best_rect.bottom + 10)
            self.screen.blit(combo_text, combo_rect)
    
    def _draw_board(self):
        """Draw the game board."""
        # Board background with subtle gradient effect
        board_rect = pygame.Rect(
            self.board_x - 10, self.board_y - 10,
            self.board_width + 20, self.board_height + 20
        )
        pygame.draw.rect(self.screen, self.theme.board_bg, board_rect, border_radius=15)
        
        # Draw cells
        for row in range(self.board_size):
            for col in range(self.board_size):
                x = self.board_x + col * self.cell_size
                y = self.board_y + row * self.cell_size
                
                cell_rect = pygame.Rect(
                    x + 2, y + 2,
                    self.cell_size - 4, self.cell_size - 4
                )
                
                if self.game.board.get_cell(row, col) == 1:
                    # Filled cell - use stored color or default
                    color = self._get_board_cell_color(row, col)
                    pygame.draw.rect(self.screen, color, cell_rect, border_radius=6)
                    # Highlight
                    highlight = pygame.Rect(cell_rect.x + 2, cell_rect.y + 2, cell_rect.width - 4, 4)
                    lighter = tuple(min(c + 40, 255) for c in color)
                    pygame.draw.rect(self.screen, lighter, highlight, border_radius=2)
                else:
                    # Empty cell
                    pygame.draw.rect(self.screen, self.theme.empty_cell, cell_rect, border_radius=6)
    
    def _get_board_cell_color(self, row: int, col: int) -> Tuple[int, int, int]:
        """Get color for a filled board cell."""
        # Use the stored color from the board
        color = self.game.board.get_cell_color(row, col)
        if color:
            return color
        # Fallback to a default color if no color stored (shouldn't happen)
        return BLOCK_COLORS_PALETTE[0]
    
    def _draw_ghost_piece(self):
        """Draw ghost piece showing placement preview."""
        if self.dragging_block is None:
            return
        
        block = self.game.get_block(self.dragging_block)
        if not block:
            return
        
        board_pos = self._screen_to_board_pos(self.mouse_pos)
        if board_pos is None:
            return
        
        row, col = board_pos
        can_place = self.game.can_place(self.dragging_block, board_pos)
        
        ghost_color = (*self.theme.highlight_valid[:3], 100) if can_place else (*self.theme.highlight_invalid[:3], 100)
        
        for dr, dc in block.cells:
            r, c = row + dr, col + dc
            if 0 <= r < self.board_size and 0 <= c < self.board_size:
                x = self.board_x + c * self.cell_size + 2
                y = self.board_y + r * self.cell_size + 2
                
                surf = pygame.Surface((self.cell_size - 4, self.cell_size - 4), pygame.SRCALPHA)
                surf.fill(ghost_color)
                self.screen.blit(surf, (x, y))
    
    def _draw_line_clear_preview(self):
        """Draw pulsing highlight for lines that would clear."""
        if self.dragging_block is None:
            return
        
        block = self.game.get_block(self.dragging_block)
        if not block:
            return
        
        board_pos = self._screen_to_board_pos(self.mouse_pos)
        if board_pos is None:
            return
        
        if not self.game.can_place(self.dragging_block, board_pos):
            return
        
        # Simulate placement to check what lines would clear
        row, col = board_pos
        
        # Check which rows/cols would be complete
        rows_to_clear = []
        cols_to_clear = []
        
        # Create a temporary board state
        for r in range(self.board_size):
            filled = 0
            for c in range(self.board_size):
                if self.game.board.get_cell(r, c) == 1:
                    filled += 1
                elif (r - row, c - col) in [(dr, dc) for dr, dc in block.cells]:
                    filled += 1
            if filled == self.board_size:
                rows_to_clear.append(r)
        
        for c in range(self.board_size):
            filled = 0
            for r in range(self.board_size):
                if self.game.board.get_cell(r, c) == 1:
                    filled += 1
                elif (r - row, c - col) in [(dr, dc) for dr, dc in block.cells]:
                    filled += 1
            if filled == self.board_size:
                cols_to_clear.append(c)
        
        if not rows_to_clear and not cols_to_clear:
            return
        
        # Pulsing yellow highlight
        pulse = abs(math.sin(self.pulse_timer * 6)) * 0.5 + 0.5
        alpha = int(100 + pulse * 100)
        highlight_color = (*self.theme.highlight_clear, alpha)
        
        # Highlight rows
        for r in rows_to_clear:
            for c in range(self.board_size):
                x = self.board_x + c * self.cell_size
                y = self.board_y + r * self.cell_size
                
                surf = pygame.Surface((self.cell_size - 4, self.cell_size - 4), pygame.SRCALPHA)
                surf.fill(highlight_color)
                self.screen.blit(surf, (x + 2, y + 2))
        
        # Highlight cols
        for c in cols_to_clear:
            for r in range(self.board_size):
                if r not in rows_to_clear:  # Don't double-highlight
                    x = self.board_x + c * self.cell_size
                    y = self.board_y + r * self.cell_size
                    
                    surf = pygame.Surface((self.cell_size - 4, self.cell_size - 4), pygame.SRCALPHA)
                    surf.fill(highlight_color)
                    self.screen.blit(surf, (x + 2, y + 2))
    
    def _draw_available_blocks(self):
        """Draw the three available blocks."""
        if not self.game or not self.game.available_blocks:
            return
        
        num_blocks = len(self.game.available_blocks)
        total_width = num_blocks * 150
        start_x = (self.window_width - total_width) // 2 + 75
        
        for i, block in enumerate(self.game.available_blocks):
            if i == self.dragging_block:
                # Draw at mouse position
                x = self.mouse_pos[0] - self.drag_offset[0]
                y = self.mouse_pos[1] - self.drag_offset[1]
            else:
                # Draw in selection area, centered
                block_w = block.width * self.block_display_size
                block_h = block.height * self.block_display_size
                x = start_x + i * 150 - block_w // 2
                y = self.blocks_y + 30 - block_h // 2
            
            self._draw_block(block, x, y, self.dragging_block == i)
    
    def _draw_block(self, block: Block, x: int, y: int, is_dragging: bool = False):
        """Draw a single block."""
        size = self.cell_size if is_dragging else self.block_display_size
        color = block.color
        
        for row in range(block.height):
            for col in range(block.width):
                if block.shape[row, col] == 1:
                    cell_x = x + col * size
                    cell_y = y + row * size
                    
                    cell_rect = pygame.Rect(cell_x + 2, cell_y + 2, size - 4, size - 4)
                    pygame.draw.rect(self.screen, color, cell_rect, border_radius=5)
                    
                    # Highlight
                    highlight = pygame.Rect(cell_rect.x + 2, cell_rect.y + 2, cell_rect.width - 4, 3)
                    lighter = tuple(min(c + 50, 255) for c in color)
                    pygame.draw.rect(self.screen, lighter, highlight, border_radius=2)
    
    def _draw_game_ui(self):
        """Draw game UI buttons."""
        self.buttons.clear()
        
        # Back button
        back_rect = pygame.Rect(20, self.score_y, 80, 40)
        pygame.draw.rect(self.screen, self.theme.button_bg, back_rect, border_radius=8)
        back_text = self.font_small.render("Menu", True, self.theme.text_primary)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        
        btn = Button(back_rect, "Menu", self.font_small, 
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "back"
        self.buttons.append(btn)
        
        # New game button
        new_rect = pygame.Rect(self.window_width - 100, self.score_y, 80, 40)
        pygame.draw.rect(self.screen, self.theme.button_bg, new_rect, border_radius=8)
        new_text = self.font_small.render("New", True, self.theme.text_primary)
        self.screen.blit(new_text, new_text.get_rect(center=new_rect.center))
        
        btn = Button(new_rect, "New", self.font_small,
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "new_game"
        self.buttons.append(btn)
    
    def _draw_game_over(self):
        """Draw game over overlay."""
        # Overlay
        overlay = pygame.Surface((self.window_width, self.window_height), pygame.SRCALPHA)
        overlay.fill(self.theme.overlay)
        self.screen.blit(overlay, (0, 0))
        
        # Spawn particles once
        if not hasattr(self, '_game_over_particles_spawned') or not self._game_over_particles_spawned:
            self.particle_system.spawn_game_over(self.window_width, self.window_height)
            play_sound("game_over")
            self._game_over_particles_spawned = True
            
            # Update user stats
            self._save_game_stats()
        
        # Game over text
        text = self.font_title.render("GAME OVER", True, self.theme.text_primary)
        text_rect = text.get_rect(centerx=self.window_width//2, centery=self.window_height//2 - 60)
        self.screen.blit(text, text_rect)
        
        # Score
        score_text = self.font_large.render(f"Score: {self.game.score}", True, self.theme.text_accent)
        score_rect = score_text.get_rect(centerx=self.window_width//2, top=text_rect.bottom + 20)
        self.screen.blit(score_text, score_rect)
        
        # Play again button
        btn_rect = pygame.Rect(self.window_width//2 - 100, score_rect.bottom + 40, 200, 50)
        pygame.draw.rect(self.screen, self.theme.text_accent, btn_rect, border_radius=10)
        btn_text = self.font_medium.render("Play Again", True, self.theme.background)
        self.screen.blit(btn_text, btn_text.get_rect(center=btn_rect.center))
        
        btn = Button(btn_rect, "Play Again", self.font_medium,
                    self.theme.text_accent, self.theme.text_accent, self.theme.background)
        btn._action = "play_again"
        self.buttons.append(btn)
    
    def _save_game_stats(self):
        """Save game statistics to user profile."""
        user = self.user_manager.current_user
        if not user or not self.game:
            return
        
        game_time = int(time.time() - self.game_start_time)
        
        self.user_manager.update_statistics(
            user.id,
            score=self.game.score,
            lines_cleared=self.game.total_lines_cleared,
            combo=self.game.best_combo_this_game,
            streak=self.game.best_combo_this_game,
            blocks_placed=self.game.total_blocks_placed,
            block_types=self.game.blocks_placed_by_type,
            game_ended=True,
            time_seconds=game_time
        )
        
        # Clear saved game since game is over
        self.user_manager.clear_saved_game(user.id)
    
    def _on_game_click(self, pos: Tuple[int, int]):
        """Handle click in game screen."""
        # Check UI buttons first
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                action = getattr(btn, '_action', None)
                if action == "back":
                    # Save game state before going back
                    self._save_current_game()
                    self.current_screen = Screen.HOME
                    return
                elif action == "new_game" or action == "play_again":
                    self._start_new_game()
                    self._game_over_particles_spawned = False
                    return
        
        if self.game.is_game_over:
            return
        
        # Check if clicking a block
        block_index = self._get_block_at_pos(pos)
        if block_index is not None:
            self.dragging_block = block_index
            block = self.game.get_block(block_index)
            if block:
                block_pos = self._get_block_display_pos(block_index)
                self.drag_offset = (pos[0] - block_pos[0], pos[1] - block_pos[1])
    
    def _on_game_release(self, pos: Tuple[int, int]):
        """Handle release in game screen."""
        if self.dragging_block is not None:
            board_pos = self._screen_to_board_pos(pos)
            if board_pos:
                result = self.game.place_block(self.dragging_block, board_pos)
                if result.success:
                    play_sound("place")
                    
                    # Spawn particles
                    if result.clear_result and result.clear_result.total_lines > 0:
                        play_sound("clear")
                        # Spawn particles for cleared lines
                        for r in result.clear_result.rows_cleared:
                            self.particle_system.spawn_line_clear(
                                self.board_x, 
                                self.board_y + r * self.cell_size,
                                self.board_width, 
                                self.cell_size,
                                self.theme.highlight_clear
                            )
                        for c in result.clear_result.cols_cleared:
                            self.particle_system.spawn_line_clear(
                                self.board_x + c * self.cell_size,
                                self.board_y,
                                self.cell_size,
                                self.board_height,
                                self.theme.highlight_clear
                            )
                        
                        if result.clear_result.total_lines > 1:
                            play_sound("combo")
                            self.particle_system.spawn_combo(
                                self.window_width // 2,
                                self.board_y + self.board_height // 2,
                                result.clear_result.total_lines
                            )
                else:
                    play_sound("invalid")
            
            self.dragging_block = None
    
    def _get_block_at_pos(self, pos: Tuple[int, int]) -> Optional[int]:
        """Get index of block at screen position."""
        if not self.game or not self.game.available_blocks:
            return None
        
        num_blocks = len(self.game.available_blocks)
        total_width = num_blocks * 150
        start_x = (self.window_width - total_width) // 2 + 75
        
        for i, block in enumerate(self.game.available_blocks):
            block_w = block.width * self.block_display_size
            block_h = block.height * self.block_display_size
            x = start_x + i * 150 - block_w // 2
            y = self.blocks_y + 30 - block_h // 2
            
            # Expanded hitbox
            rect = pygame.Rect(x - 20, y - 20, block_w + 40, block_h + 40)
            if rect.collidepoint(pos):
                return i
        
        return None
    
    def _get_block_display_pos(self, index: int) -> Tuple[int, int]:
        """Get display position for a block in selection area."""
        block = self.game.available_blocks[index]
        num_blocks = len(self.game.available_blocks)
        total_width = num_blocks * 150
        start_x = (self.window_width - total_width) // 2 + 75
        
        block_w = block.width * self.block_display_size
        block_h = block.height * self.block_display_size
        x = start_x + index * 150 - block_w // 2
        y = self.blocks_y + 30 - block_h // 2
        
        return (x, y)
    
    def _screen_to_board_pos(self, screen_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Convert screen position to board coordinates."""
        x, y = screen_pos
        
        if self.dragging_block is not None:
            block = self.game.get_block(self.dragging_block)
            if block:
                x = x - self.drag_offset[0] + (block.width * self.cell_size) // 2
                y = y - self.drag_offset[1] + (block.height * self.cell_size) // 2
        
        board_x = x - self.board_x
        board_y = y - self.board_y
        
        col = board_x // self.cell_size
        row = board_y // self.cell_size
        
        if self.dragging_block is not None:
            block = self.game.get_block(self.dragging_block)
            if block:
                col -= block.width // 2
                row -= block.height // 2
        
        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            return (row, col)
        return None
    
    # ========================================================================
    # STATISTICS SCREEN
    # ========================================================================
    
    def _render_statistics(self):
        """Render statistics screen."""
        w, h = self.window_width, self.window_height
        user = self.user_manager.current_user
        
        if not user:
            return
        
        stats = user.statistics
        
        # Title
        title = self.font_large.render("Statistics", True, self.theme.text_primary)
        self.screen.blit(title, title.get_rect(centerx=w//2, top=30))
        
        # Back button
        self.buttons.clear()
        back_rect = pygame.Rect(20, 30, 80, 40)
        pygame.draw.rect(self.screen, self.theme.button_bg, back_rect, border_radius=8)
        back_text = self.font_small.render("Back", True, self.theme.text_primary)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        
        btn = Button(back_rect, "Back", self.font_small,
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "back"
        self.buttons.append(btn)
        
        # Stats grid
        stats_data = [
            ("Games Played", str(stats.games_played)),
            ("High Score", str(stats.high_score)),
            ("Average Score", f"{stats.average_score:.0f}"),
            ("Total Score", f"{stats.total_score:,}"),
            ("Lines Cleared", str(stats.total_lines_cleared)),
            ("Avg Lines/Game", f"{stats.average_lines_per_game:.1f}"),
            ("Best Combo", f"{stats.best_combo}x"),
            ("Longest Streak", f"{stats.longest_streak} turns"),
            ("Blocks Placed", str(stats.total_blocks_placed)),
            ("Time Played", stats.time_played_formatted),
        ]
        
        start_y = 120
        col_width = w // 2
        
        for i, (label, value) in enumerate(stats_data):
            col = i % 2
            row = i // 2
            x = col * col_width + 50
            y = start_y + row * 60
            
            # Label
            label_text = self.font_small.render(label, True, self.theme.text_secondary)
            self.screen.blit(label_text, (x, y))
            
            # Value
            value_text = self.font_medium.render(value, True, self.theme.text_primary)
            self.screen.blit(value_text, (x, y + 22))
        
        # Block type breakdown
        block_y = start_y + (len(stats_data) // 2 + 1) * 60
        block_title = self.font_medium.render("Blocks Placed by Type", True, self.theme.text_primary)
        self.screen.blit(block_title, (50, block_y))
        
        if stats.blocks_placed_by_type:
            sorted_blocks = sorted(stats.blocks_placed_by_type.items(), 
                                  key=lambda x: x[1], reverse=True)[:10]
            
            for i, (block_type, count) in enumerate(sorted_blocks):
                x = 50 + (i % 3) * (w // 3)
                y = block_y + 40 + (i // 3) * 30
                
                text = self.font_small.render(f"{block_type}: {count}", True, self.theme.text_secondary)
                self.screen.blit(text, (x, y))
    
    def _on_stats_click(self, pos: Tuple[int, int]):
        """Handle click on statistics screen."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                if getattr(btn, '_action', None) == "back":
                    self.current_screen = Screen.HOME
    
    # ========================================================================
    # SETTINGS SCREEN
    # ========================================================================
    
    def _render_settings(self):
        """Render settings screen."""
        w, h = self.window_width, self.window_height
        
        # Title
        title = self.font_large.render("Settings", True, self.theme.text_primary)
        self.screen.blit(title, title.get_rect(centerx=w//2, top=30))
        
        # Back button
        self.buttons.clear()
        back_rect = pygame.Rect(20, 30, 80, 40)
        pygame.draw.rect(self.screen, self.theme.button_bg, back_rect, border_radius=8)
        back_text = self.font_small.render("Back", True, self.theme.text_primary)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        
        btn = Button(back_rect, "Back", self.font_small,
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "back"
        self.buttons.append(btn)
        
        y = 120
        
        # Profile section
        user = self.user_manager.current_user
        if user:
            profile_text = self.font_medium.render("Profile", True, self.theme.text_primary)
            self.screen.blit(profile_text, (50, y))
            
            # Edit profile button
            edit_rect = pygame.Rect(w - 180, y - 5, 130, 40)
            pygame.draw.rect(self.screen, self.theme.button_bg, edit_rect, border_radius=8)
            edit_text = self.font_small.render("Edit Profile", True, self.theme.text_primary)
            self.screen.blit(edit_text, edit_text.get_rect(center=edit_rect.center))
            
            btn = Button(edit_rect, "Edit Profile", self.font_small,
                        self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
            btn._action = "edit_profile"
            self.buttons.append(btn)
            
            y += 50
        
        # Theme section
        theme_text = self.font_medium.render("Theme", True, self.theme.text_primary)
        self.screen.blit(theme_text, (50, y))
        y += 40
        
        # Theme buttons
        themes = [("Dark", ThemeMode.DARK), ("Light", ThemeMode.LIGHT), ("Custom", ThemeMode.CUSTOM)]
        for i, (name, mode) in enumerate(themes):
            btn_rect = pygame.Rect(50 + i * 110, y, 100, 40)
            is_selected = self.theme.mode == mode
            color = self.theme.text_accent if is_selected else self.theme.button_bg
            
            pygame.draw.rect(self.screen, color, btn_rect, border_radius=8)
            text_color = self.theme.background if is_selected else self.theme.text_primary
            btn_text = self.font_small.render(name, True, text_color)
            self.screen.blit(btn_text, btn_text.get_rect(center=btn_rect.center))
            
            btn = Button(btn_rect, name, self.font_small, color, color, text_color)
            btn._action = f"theme_{mode.value}"
            self.buttons.append(btn)
        
        y += 60
        
        # Custom color slider (only show if custom theme)
        if self.theme.mode == ThemeMode.CUSTOM:
            color_text = self.font_small.render("Custom Color", True, self.theme.text_secondary)
            self.screen.blit(color_text, (50, y))
            y += 30
            
            if self.hue_slider:
                self.hue_slider.rect = pygame.Rect(50, y, w - 100, 30)
                self.hue_slider.theme = self.theme
                self.hue_slider.draw(self.screen)
            
            y += 50
        
        # Sound settings
        y += 20
        sound_text = self.font_medium.render("Sound", True, self.theme.text_primary)
        self.screen.blit(sound_text, (50, y))
        y += 40
        
        # Sound toggle
        sound_btn_rect = pygame.Rect(50, y, 120, 40)
        sound_on = self.settings.sound_enabled
        color = self.theme.text_accent if sound_on else self.theme.button_bg
        pygame.draw.rect(self.screen, color, sound_btn_rect, border_radius=8)
        text_color = self.theme.background if sound_on else self.theme.text_primary
        sound_label = self.font_small.render("On" if sound_on else "Off", True, text_color)
        self.screen.blit(sound_label, sound_label.get_rect(center=sound_btn_rect.center))
        
        btn = Button(sound_btn_rect, "", self.font_small, color, color, text_color)
        btn._action = "toggle_sound"
        self.buttons.append(btn)
        
        y += 60
        
        # Particles toggle
        particles_text = self.font_medium.render("Particle Effects", True, self.theme.text_primary)
        self.screen.blit(particles_text, (50, y))
        y += 40
        
        particles_btn_rect = pygame.Rect(50, y, 120, 40)
        particles_on = self.settings.particle_effects
        color = self.theme.text_accent if particles_on else self.theme.button_bg
        pygame.draw.rect(self.screen, color, particles_btn_rect, border_radius=8)
        text_color = self.theme.background if particles_on else self.theme.text_primary
        particles_label = self.font_small.render("On" if particles_on else "Off", True, text_color)
        self.screen.blit(particles_label, particles_label.get_rect(center=particles_btn_rect.center))
        
        btn = Button(particles_btn_rect, "", self.font_small, color, color, text_color)
        btn._action = "toggle_particles"
        self.buttons.append(btn)
    
    def _on_settings_click(self, pos: Tuple[int, int]):
        """Handle click on settings screen."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                action = getattr(btn, '_action', None)
                if action == "back":
                    self.settings.save(self.user_manager.data_dir / "settings.json")
                    self.current_screen = Screen.HOME
                elif action == "edit_profile":
                    user = self.user_manager.current_user
                    if user:
                        self.name_input = user.name
                        self.selected_avatar_id = user.avatar_id
                        self.profile_edit_source = Screen.SETTINGS
                        self.has_unsaved_changes = False
                    self.current_screen = Screen.PROFILE_EDIT
                elif action == "theme_dark":
                    self.settings.set_theme_mode(ThemeMode.DARK)
                    self.theme = self.settings.theme
                elif action == "theme_light":
                    self.settings.set_theme_mode(ThemeMode.LIGHT)
                    self.theme = self.settings.theme
                elif action == "theme_custom":
                    self.settings.set_theme_mode(ThemeMode.CUSTOM, self.theme.custom_hue)
                    self.theme = self.settings.theme
                elif action == "toggle_sound":
                    self.settings.sound_enabled = not self.settings.sound_enabled
                    self.sound_manager.set_enabled(self.settings.sound_enabled)
                elif action == "toggle_particles":
                    self.settings.particle_effects = not self.settings.particle_effects
                    self.particle_system.enabled = self.settings.particle_effects
    
    # ========================================================================
    # PROFILE EDIT SCREEN
    # ========================================================================
    
    def _render_profile_edit(self):
        """Render profile edit screen."""
        w, h = self.window_width, self.window_height
        user = self.user_manager.current_user
        
        if not user:
            self.current_screen = Screen.HOME
            return
        
        # Title
        title = self.font_large.render("Edit Profile", True, self.theme.text_primary)
        self.screen.blit(title, title.get_rect(centerx=w//2, top=30))
        
        # Back button
        self.buttons.clear()
        back_rect = pygame.Rect(20, 30, 80, 40)
        pygame.draw.rect(self.screen, self.theme.button_bg, back_rect, border_radius=8)
        back_text = self.font_small.render("Back", True, self.theme.text_primary)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))
        
        btn = Button(back_rect, "Back", self.font_small,
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "back"
        self.buttons.append(btn)
        
        y = 120
        
        # Name section
        name_label = self.font_medium.render("Name", True, self.theme.text_primary)
        self.screen.blit(name_label, (50, y))
        y += 35
        
        # Name input
        name_rect = pygame.Rect(50, y, 300, 45)
        border_color = self.theme.text_accent if self.editing_name else self.theme.cell_border
        pygame.draw.rect(self.screen, self.theme.button_bg, name_rect, border_radius=8)
        pygame.draw.rect(self.screen, border_color, name_rect, 2, border_radius=8)
        
        display_name = self.name_input if self.editing_name else user.name
        if self.editing_name:
            # Blinking cursor
            if int(self.pulse_timer * 2) % 2 == 0:
                display_name += "|"
        
        name_text = self.font_medium.render(display_name, True, self.theme.text_primary)
        self.screen.blit(name_text, (name_rect.x + 10, name_rect.centery - name_text.get_height()//2))
        
        btn = Button(name_rect, "", self.font_medium, self.theme.button_bg, self.theme.button_bg, self.theme.text_primary)
        btn._action = "edit_name"
        self.buttons.append(btn)
        
        y += 70
        
        # Avatar section
        avatar_label = self.font_medium.render("Avatar", True, self.theme.text_primary)
        self.screen.blit(avatar_label, (50, y))
        y += 40
        
        # Avatar grid
        avatars = PREMADE_AVATARS
        cols = 5
        avatar_size = 60
        spacing = 80
        
        for i, avatar in enumerate(avatars):
            col = i % cols
            row = i // cols
            x = 50 + col * spacing
            ay = y + row * spacing
            
            # Selection highlight
            is_selected = (self.selected_avatar_id or user.avatar_id) == avatar["id"]
            if is_selected:
                highlight_rect = pygame.Rect(x - 5, ay - 5, avatar_size + 10, avatar_size + 10)
                pygame.draw.rect(self.screen, self.theme.text_accent, highlight_rect, border_radius=10)
            
            draw_avatar(self.screen, avatar, x, ay, avatar_size)
            
            btn = Button(pygame.Rect(x, ay, avatar_size, avatar_size), "", self.font_small,
                        self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
            btn._action = f"avatar_{avatar['id']}"
            self.buttons.append(btn)
        
        # Unsaved changes indicator
        if self.has_unsaved_changes:
            unsaved_text = self.font_small.render("● Unsaved changes", True, (255, 180, 0))
            self.screen.blit(unsaved_text, unsaved_text.get_rect(centerx=w//2, bottom=h - 130))
        
        # Buttons row: Cancel and Save
        btn_width = 150
        btn_spacing = 30
        total_width = btn_width * 2 + btn_spacing
        start_x = w // 2 - total_width // 2
        
        # Cancel button
        cancel_rect = pygame.Rect(start_x, h - 85, btn_width, 50)
        pygame.draw.rect(self.screen, self.theme.button_bg, cancel_rect, border_radius=10)
        pygame.draw.rect(self.screen, self.theme.cell_border, cancel_rect, 2, border_radius=10)
        cancel_text = self.font_medium.render("Cancel", True, self.theme.text_primary)
        self.screen.blit(cancel_text, cancel_text.get_rect(center=cancel_rect.center))
        
        btn = Button(cancel_rect, "Cancel", self.font_medium,
                    self.theme.button_bg, self.theme.button_hover, self.theme.text_primary)
        btn._action = "cancel"
        self.buttons.append(btn)
        
        # Save button
        save_rect = pygame.Rect(start_x + btn_width + btn_spacing, h - 85, btn_width, 50)
        pygame.draw.rect(self.screen, self.theme.text_accent, save_rect, border_radius=10)
        save_text = self.font_medium.render("Save", True, self.theme.background)
        self.screen.blit(save_text, save_text.get_rect(center=save_rect.center))
        
        btn = Button(save_rect, "Save", self.font_medium,
                    self.theme.text_accent, self.theme.text_accent, self.theme.background)
        btn._action = "save"
        self.buttons.append(btn)
    
    def _on_profile_edit_click(self, pos: Tuple[int, int]):
        """Handle click on profile edit screen."""
        for btn in self.buttons:
            if btn.rect.collidepoint(pos):
                action = getattr(btn, '_action', None)
                if action == "back" or action == "cancel":
                    # Discard changes and go back
                    self.editing_name = False
                    self.has_unsaved_changes = False
                    self.current_screen = self.profile_edit_source
                elif action == "edit_name":
                    self.editing_name = True
                    user = self.user_manager.current_user
                    if user:
                        self.name_input = user.name
                elif action and action.startswith("avatar_"):
                    new_avatar_id = action.replace("avatar_", "")
                    if new_avatar_id != self.selected_avatar_id:
                        self.selected_avatar_id = new_avatar_id
                        self.has_unsaved_changes = True
                elif action == "save":
                    user = self.user_manager.current_user
                    if user:
                        if self.name_input:
                            self.user_manager.update_user_name(user.id, self.name_input)
                        if self.selected_avatar_id:
                            self.user_manager.update_user_avatar(user.id, self.selected_avatar_id)
                    self.editing_name = False
                    self.has_unsaved_changes = False
                    self.current_screen = self.profile_edit_source


def run_game(ai_assist: bool = False) -> None:
    """Start the Block Blast game."""
    app = BlockBlastApp(ai_assist=ai_assist)
    app.run()


if __name__ == "__main__":
    run_game()
