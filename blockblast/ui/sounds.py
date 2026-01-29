"""
Sound effects module for Block Blast.

Generates and plays sound effects using pygame.
"""

import pygame
import numpy as np
from typing import Optional


class SoundManager:
    """
    Manages sound effects for Block Blast.
    
    Generates simple synthesized sounds to avoid external dependencies.
    """
    
    def __init__(self, enabled: bool = True, volume: float = 0.7):
        """
        Initialize the sound manager.
        
        Args:
            enabled: Whether sound is enabled
            volume: Volume level (0.0 - 1.0)
        """
        self.enabled = enabled
        self.volume = volume
        self._initialized = False
        self._sounds = {}
        
        self._init_sounds()
    
    def _init_sounds(self):
        """Initialize pygame mixer and generate sounds."""
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self._initialized = True
            self._generate_sounds()
        except pygame.error:
            self._initialized = False
    
    def _generate_sounds(self):
        """Generate synthesized sound effects."""
        if not self._initialized:
            return
        
        # Block place sound - short "thud"
        self._sounds["place"] = self._make_sound(
            frequency=220, duration=0.08, fade_out=True, wave="square"
        )
        
        # Line clear sound - satisfying "whoosh"
        self._sounds["clear"] = self._make_sound(
            frequency=440, duration=0.15, fade_out=True, wave="sine",
            freq_sweep=(440, 880)
        )
        
        # Combo sound - ascending tone
        self._sounds["combo"] = self._make_sound(
            frequency=523, duration=0.2, fade_out=True, wave="sine",
            freq_sweep=(523, 1047)
        )
        
        # Game over sound - descending tone
        self._sounds["game_over"] = self._make_sound(
            frequency=440, duration=0.4, fade_out=True, wave="sine",
            freq_sweep=(440, 110)
        )
        
        # Button click
        self._sounds["click"] = self._make_sound(
            frequency=800, duration=0.05, fade_out=True, wave="square"
        )
        
        # Invalid placement
        self._sounds["invalid"] = self._make_sound(
            frequency=150, duration=0.1, fade_out=True, wave="square"
        )
    
    def _make_sound(self, frequency: float, duration: float, 
                   fade_out: bool = False, wave: str = "sine",
                   freq_sweep: Optional[tuple] = None) -> Optional[pygame.mixer.Sound]:
        """
        Generate a simple sound effect.
        
        Args:
            frequency: Base frequency in Hz
            duration: Duration in seconds
            fade_out: Whether to fade out
            wave: Wave type ("sine", "square", "saw")
            freq_sweep: Optional (start_freq, end_freq) for frequency sweep
        """
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Calculate frequency over time
            if freq_sweep:
                freqs = np.linspace(freq_sweep[0], freq_sweep[1], n_samples)
            else:
                freqs = np.full(n_samples, frequency)
            
            # Generate waveform
            phase = np.cumsum(freqs / sample_rate) * 2 * np.pi
            
            if wave == "sine":
                samples = np.sin(phase)
            elif wave == "square":
                samples = np.sign(np.sin(phase))
            elif wave == "saw":
                samples = 2 * (phase / (2 * np.pi) % 1) - 1
            else:
                samples = np.sin(phase)
            
            # Apply fade out
            if fade_out:
                fade = np.linspace(1, 0, n_samples)
                samples *= fade
            
            # Normalize and convert
            samples = (samples * 32767 * 0.3).astype(np.int16)
            
            # Create stereo
            stereo = np.column_stack((samples, samples))
            
            return pygame.mixer.Sound(stereo)
        except Exception:
            return None
    
    def play(self, sound_name: str):
        """Play a sound effect."""
        if not self.enabled or not self._initialized:
            return
        
        sound = self._sounds.get(sound_name)
        if sound:
            sound.set_volume(self.volume)
            sound.play()
    
    def set_enabled(self, enabled: bool):
        """Enable or disable sound."""
        self.enabled = enabled
    
    def set_volume(self, volume: float):
        """Set volume (0.0 - 1.0)."""
        self.volume = max(0.0, min(1.0, volume))


# Global sound manager instance
_sound_manager: Optional[SoundManager] = None


def get_sound_manager() -> SoundManager:
    """Get the global sound manager instance."""
    global _sound_manager
    if _sound_manager is None:
        _sound_manager = SoundManager()
    return _sound_manager


def play_sound(name: str):
    """Play a sound effect."""
    get_sound_manager().play(name)
