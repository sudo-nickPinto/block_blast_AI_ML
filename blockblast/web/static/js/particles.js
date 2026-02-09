/**
 * Particle system for Block Blast
 */

class ParticleSystem {
    constructor(container) {
        this.container = container;
        this.enabled = true;
    }
    
    /**
     * Create explosion particles at a point
     */
    explode(x, y, color, count = 8) {
        if (!this.enabled) return;
        
        for (let i = 0; i < count; i++) {
            const angle = (i / count) * Math.PI * 2;
            const velocity = 50 + Math.random() * 50;
            const dx = Math.cos(angle) * velocity;
            const dy = Math.sin(angle) * velocity;
            
            this.createParticle(x, y, dx, dy, color);
        }
    }
    
    /**
     * Create a line clear effect
     */
    lineClear(row, cellSize, boardX, boardY, color) {
        if (!this.enabled) return;
        
        const y = boardY + row * cellSize + cellSize / 2;
        
        for (let i = 0; i < 8; i++) {
            const x = boardX + i * cellSize + cellSize / 2;
            this.explode(x, y, color, 4);
        }
    }
    
    /**
     * Create a single particle
     */
    createParticle(x, y, dx, dy, color) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.left = `${x}px`;
        particle.style.top = `${y}px`;
        particle.style.background = color;
        particle.style.setProperty('--dx', `${dx}px`);
        particle.style.setProperty('--dy', `${dy}px`);
        
        this.container.appendChild(particle);
        
        // Remove after animation
        setTimeout(() => {
            particle.remove();
        }, 800);
    }
    
    /**
     * Create a score popup
     */
    scorePopup(x, y, points, container) {
        const popup = document.createElement('div');
        popup.className = 'score-popup';
        popup.textContent = `+${points}`;
        popup.style.left = `${x}px`;
        popup.style.top = `${y}px`;
        
        container.appendChild(popup);
        
        // Remove after animation
        setTimeout(() => {
            popup.remove();
        }, 1000);
    }
    
    setEnabled(enabled) {
        this.enabled = enabled;
    }
}

// Make available globally
window.ParticleSystem = ParticleSystem;
