"""
Sound effects module for Block Blast.

Generates and plays sound effects using pygame.mixer with improved audio synthesis.
"""

import pygame
import numpy as np
from typing import Optional
from pathlib import Path


class SoundManager:
    """
    Manages sound effects for Block Blast.
    
    Generates improved synthesized sounds with better audio quality.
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
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._initialized = True
            self._generate_sounds()
        except pygame.error:
            self._initialized = False
    
    def _generate_sounds(self):
        """Generate improved synthesized sound effects."""
        if not self._initialized:
            return
        
        # Block place sound - satisfying "pop" with harmonics
        self._sounds["place"] = self._make_pop_sound(
            base_freq=200, duration=0.12
        )
        
        # Line clear sound - rising sweep with sparkle
        self._sounds["clear"] = self._make_clear_sound(
            duration=0.25
        )
        
        # Combo sound - triumphant ascending arpeggio
        self._sounds["combo"] = self._make_combo_sound(
            duration=0.35
        )
        
        # Game over sound - descending sad tone
        self._sounds["game_over"] = self._make_game_over_sound(
            duration=0.6
        )
        
        # Button click - soft tap
        self._sounds["click"] = self._make_click_sound()
        
        # Invalid placement - error buzz
        self._sounds["invalid"] = self._make_invalid_sound()
        
        # New turn sound
        self._sounds["new_turn"] = self._make_whoosh_sound()
    
    def _make_pop_sound(self, base_freq: float, duration: float) -> Optional[pygame.mixer.Sound]:
        """Create a satisfying pop sound with harmonics."""
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Frequency that drops quickly for "pop" effect
            freq = base_freq * np.exp(-t * 15)
            
            # Fundamental with harmonics
            phase = np.cumsum(freq / sample_rate) * 2 * np.pi
            samples = np.sin(phase) * 0.6
            samples += np.sin(phase * 2) * 0.25  # Octave
            samples += np.sin(phase * 3) * 0.1   # Fifth
            
            # Quick attack, medium decay envelope
            envelope = np.exp(-t * 20) * (1 - np.exp(-t * 500))
            samples *= envelope
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_clear_sound(self, duration: float) -> Optional[pygame.mixer.Sound]:
        """Create a satisfying line clear sound with sparkle."""
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Rising frequency sweep
            freq = 400 + (800 * t / duration)
            phase = np.cumsum(freq / sample_rate) * 2 * np.pi
            
            # Main tone with harmonics
            samples = np.sin(phase) * 0.4
            samples += np.sin(phase * 1.5) * 0.2  # Perfect fifth
            samples += np.sin(phase * 2) * 0.15   # Octave
            
            # Add sparkle - high frequency shimmer
            sparkle_freq = 2000 + np.random.rand(n_samples) * 500
            sparkle = np.sin(np.cumsum(sparkle_freq / sample_rate) * 2 * np.pi) * 0.1
            sparkle *= np.random.rand(n_samples) > 0.7  # Intermittent
            samples += sparkle
            
            # Envelope: quick attack, sustained, fade
            envelope = (1 - np.exp(-t * 100)) * np.exp(-t * 3)
            samples *= envelope
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_combo_sound(self, duration: float) -> Optional[pygame.mixer.Sound]:
        """Create an exciting combo sound - ascending arpeggio."""
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Major chord arpeggio: C5-E5-G5-C6
            notes = [523.25, 659.25, 783.99, 1046.50]
            note_duration = duration / len(notes)
            
            samples = np.zeros(n_samples, dtype=np.float32)
            
            for i, freq in enumerate(notes):
                start = int(i * note_duration * sample_rate)
                end = min(n_samples, int((i + 1.5) * note_duration * sample_rate))
                length = end - start
                
                note_t = np.linspace(0, (end - start) / sample_rate, length)
                phase = note_t * freq * 2 * np.pi
                
                note_samples = np.sin(phase) * 0.4
                note_samples += np.sin(phase * 2) * 0.15
                
                # Note envelope
                env = (1 - np.exp(-note_t * 50)) * np.exp(-note_t * 4)
                note_samples *= env
                
                samples[start:end] += note_samples[:end-start]
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_game_over_sound(self, duration: float) -> Optional[pygame.mixer.Sound]:
        """Create a sad descending game over sound."""
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Descending minor third
            freq = 400 * np.exp(-t * 1.5)
            phase = np.cumsum(freq / sample_rate) * 2 * np.pi
            
            # Minor key - sad feeling
            samples = np.sin(phase) * 0.35
            samples += np.sin(phase * 1.2) * 0.25  # Minor third
            samples += np.sin(phase * 1.5) * 0.15  # Fifth
            
            # Slow envelope
            envelope = (1 - np.exp(-t * 20)) * np.exp(-t * 2.5)
            samples *= envelope
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_click_sound(self) -> Optional[pygame.mixer.Sound]:
        """Create a soft UI click sound."""
        try:
            sample_rate = 44100
            duration = 0.04
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Quick high frequency click
            freq = 1200 * np.exp(-t * 60)
            samples = np.sin(np.cumsum(freq / sample_rate) * 2 * np.pi)
            
            # Very quick envelope
            envelope = np.exp(-t * 100)
            samples *= envelope * 0.3
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_invalid_sound(self) -> Optional[pygame.mixer.Sound]:
        """Create an error/invalid action sound."""
        try:
            sample_rate = 44100
            duration = 0.15
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # Low buzz with dissonance
            freq1 = 150
            freq2 = 160  # Slightly detuned for dissonance
            
            samples = np.sin(t * freq1 * 2 * np.pi) * 0.3
            samples += np.sin(t * freq2 * 2 * np.pi) * 0.3
            samples += np.sin(t * freq1 * 3 * 2 * np.pi) * 0.1
            
            # Pulsing envelope
            envelope = np.exp(-t * 15) * (1 + 0.3 * np.sin(t * 50 * 2 * np.pi))
            samples *= envelope
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _make_whoosh_sound(self) -> Optional[pygame.mixer.Sound]:
        """Create a whoosh sound for new turn."""
        try:
            sample_rate = 44100
            duration = 0.2
            n_samples = int(sample_rate * duration)
            t = np.linspace(0, duration, n_samples, dtype=np.float32)
            
            # White noise with bandpass filter effect
            noise = np.random.randn(n_samples) * 0.3
            
            # Modulate with sweeping filter (simulated)
            sweep = np.sin(t * 8 * 2 * np.pi) * 0.5 + 0.5
            samples = noise * sweep
            
            # Envelope
            envelope = np.sin(t / duration * np.pi)  # Smooth bell curve
            samples *= envelope * 0.4
            
            return self._finalize_sound(samples)
        except Exception:
            return None
    
    def _finalize_sound(self, samples: np.ndarray) -> pygame.mixer.Sound:
        """Normalize, convert to stereo, and create pygame Sound."""
        # Normalize to prevent clipping
        max_val = np.max(np.abs(samples))
        if max_val > 0:
            samples = samples / max_val * 0.8
        
        # Convert to int16
        samples = (samples * 32767).astype(np.int16)
        
        # Create stereo
        stereo = np.column_stack((samples, samples))
        
        return pygame.mixer.Sound(stereo)
    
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
