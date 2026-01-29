"""
Particle effects module for Block Blast.

Creates visual particle effects for line clears, combos, etc.
"""

import pygame
import random
import math
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class Particle:
    """A single particle."""
    x: float
    y: float
    vx: float
    vy: float
    color: Tuple[int, int, int]
    size: float
    life: float
    max_life: float
    gravity: float = 0.3
    fade: bool = True
    
    def update(self, dt: float) -> bool:
        """
        Update particle position and state.
        
        Returns:
            True if particle is still alive, False if expired
        """
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.vy += self.gravity * dt * 60
        self.life -= dt
        
        return self.life > 0
    
    @property
    def alpha(self) -> int:
        """Get current alpha based on life remaining."""
        if not self.fade:
            return 255
        ratio = self.life / self.max_life
        return int(255 * ratio)
    
    @property
    def current_size(self) -> float:
        """Get current size (shrinks over time)."""
        ratio = self.life / self.max_life
        return self.size * (0.3 + 0.7 * ratio)


class ParticleSystem:
    """
    Manages particle effects for the game.
    """
    
    def __init__(self, enabled: bool = True):
        """
        Initialize the particle system.
        
        Args:
            enabled: Whether particles are enabled
        """
        self.enabled = enabled
        self.particles: List[Particle] = []
    
    def update(self, dt: float):
        """Update all particles."""
        if not self.enabled:
            return
        
        # Update particles and remove dead ones
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def draw(self, screen: pygame.Surface):
        """Draw all particles."""
        if not self.enabled:
            return
        
        for p in self.particles:
            size = int(p.current_size)
            if size < 1:
                continue
            
            # Create a surface with alpha
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            color_with_alpha = (*p.color, p.alpha)
            pygame.draw.circle(surf, color_with_alpha, (size, size), size)
            
            screen.blit(surf, (int(p.x - size), int(p.y - size)))
    
    def clear(self):
        """Remove all particles."""
        self.particles.clear()
    
    def spawn_line_clear(self, x: int, y: int, width: int, height: int, 
                        color: Tuple[int, int, int] = (255, 230, 100)):
        """
        Spawn particles for a line clear.
        
        Args:
            x: X position of line
            y: Y position of line
            width: Width of line
            height: Height of line
            color: Base particle color
        """
        if not self.enabled:
            return
        
        num_particles = int((width * height) / 200)
        num_particles = max(20, min(50, num_particles))
        
        for _ in range(num_particles):
            px = x + random.random() * width
            py = y + random.random() * height
            
            # Vary color slightly
            r = max(0, min(255, color[0] + random.randint(-30, 30)))
            g = max(0, min(255, color[1] + random.randint(-30, 30)))
            b = max(0, min(255, color[2] + random.randint(-30, 30)))
            
            particle = Particle(
                x=px,
                y=py,
                vx=random.uniform(-3, 3),
                vy=random.uniform(-5, -1),
                color=(r, g, b),
                size=random.uniform(4, 8),
                life=random.uniform(0.4, 0.8),
                max_life=0.8,
                gravity=0.2,
            )
            self.particles.append(particle)
    
    def spawn_combo(self, x: int, y: int, combo: int):
        """
        Spawn particles for a combo celebration.
        
        Args:
            x: Center X position
            y: Center Y position
            combo: Combo count (affects intensity)
        """
        if not self.enabled:
            return
        
        num_particles = min(100, 20 + combo * 10)
        
        colors = [
            (255, 107, 107),   # Red
            (255, 159, 67),    # Orange
            (254, 202, 87),    # Yellow
            (29, 209, 161),    # Green
            (84, 160, 255),    # Blue
            (200, 130, 255),   # Purple
        ]
        
        for _ in range(num_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6 + combo)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 2,
                color=random.choice(colors),
                size=random.uniform(5, 10),
                life=random.uniform(0.6, 1.2),
                max_life=1.2,
                gravity=0.15,
            )
            self.particles.append(particle)
    
    def spawn_place(self, x: int, y: int, color: Tuple[int, int, int]):
        """
        Spawn subtle particles when placing a block.
        
        Args:
            x: Center X position
            y: Center Y position
            color: Block color
        """
        if not self.enabled:
            return
        
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 2)
            
            particle = Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=color,
                size=random.uniform(2, 4),
                life=random.uniform(0.2, 0.4),
                max_life=0.4,
                gravity=0,
            )
            self.particles.append(particle)
    
    def spawn_game_over(self, screen_width: int, screen_height: int):
        """
        Spawn particles for game over effect.
        """
        if not self.enabled:
            return
        
        # Rain down gray particles
        for _ in range(50):
            particle = Particle(
                x=random.uniform(0, screen_width),
                y=random.uniform(-50, 0),
                vx=random.uniform(-1, 1),
                vy=random.uniform(2, 5),
                color=(150, 150, 170),
                size=random.uniform(3, 6),
                life=random.uniform(1.5, 2.5),
                max_life=2.5,
                gravity=0.1,
            )
            self.particles.append(particle)


# Global particle system instance
_particle_system: ParticleSystem = None


def get_particle_system() -> ParticleSystem:
    """Get the global particle system instance."""
    global _particle_system
    if _particle_system is None:
        _particle_system = ParticleSystem()
    return _particle_system
