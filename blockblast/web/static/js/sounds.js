/**
 * Sound effects for Block Blast using Web Audio API
 */

class SoundManager {
    constructor() {
        this.enabled = true;
        this.volume = 0.5;
        this.audioContext = null;
        this.sounds = {};
        
        // Initialize audio context on first user interaction
        this.initialized = false;
        document.addEventListener('click', () => this.init(), { once: true });
        document.addEventListener('touchstart', () => this.init(), { once: true });
    }
    
    init() {
        if (this.initialized) return;
        
        try {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this.initialized = true;
            console.log('Audio initialized');
        } catch (e) {
            console.warn('Web Audio API not supported');
        }
    }
    
    /**
     * Generate a synthesized sound
     */
    synthesize(type, options = {}) {
        if (!this.audioContext || !this.enabled) return;
        
        const ctx = this.audioContext;
        const now = ctx.currentTime;
        
        const oscillator = ctx.createOscillator();
        const gainNode = ctx.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(ctx.destination);
        
        // Set wave type
        oscillator.type = options.waveType || 'sine';
        
        // Set frequency
        const baseFreq = options.frequency || 440;
        oscillator.frequency.setValueAtTime(baseFreq, now);
        
        if (options.frequencyEnd) {
            oscillator.frequency.linearRampToValueAtTime(
                options.frequencyEnd,
                now + (options.duration || 0.1)
            );
        }
        
        // Set volume envelope
        const volume = this.volume * (options.volume || 0.3);
        gainNode.gain.setValueAtTime(0, now);
        gainNode.gain.linearRampToValueAtTime(volume, now + 0.01);
        gainNode.gain.linearRampToValueAtTime(
            0,
            now + (options.duration || 0.1)
        );
        
        // Play
        oscillator.start(now);
        oscillator.stop(now + (options.duration || 0.1) + 0.05);
    }
    
    /**
     * Play a predefined sound
     */
    play(soundName) {
        if (!this.enabled) return;
        
        switch (soundName) {
            case 'click':
                this.synthesize('click', {
                    waveType: 'sine',
                    frequency: 800,
                    frequencyEnd: 600,
                    duration: 0.05,
                    volume: 0.2
                });
                break;
                
            case 'place':
                this.synthesize('place', {
                    waveType: 'sine',
                    frequency: 300,
                    frequencyEnd: 400,
                    duration: 0.1,
                    volume: 0.3
                });
                break;
                
            case 'clear':
                // Play ascending notes for line clear
                [400, 500, 600, 800].forEach((freq, i) => {
                    setTimeout(() => {
                        this.synthesize('note', {
                            waveType: 'sine',
                            frequency: freq,
                            duration: 0.15,
                            volume: 0.25
                        });
                    }, i * 50);
                });
                break;
                
            case 'combo':
                // Play chord for combo
                [523, 659, 784].forEach((freq, i) => {
                    setTimeout(() => {
                        this.synthesize('note', {
                            waveType: 'triangle',
                            frequency: freq,
                            duration: 0.3,
                            volume: 0.2
                        });
                    }, i * 30);
                });
                break;
                
            case 'gameover':
                // Descending sad tones
                [400, 350, 300, 250].forEach((freq, i) => {
                    setTimeout(() => {
                        this.synthesize('note', {
                            waveType: 'sine',
                            frequency: freq,
                            duration: 0.3,
                            volume: 0.2
                        });
                    }, i * 200);
                });
                break;
                
            case 'highscore':
                // Celebratory fanfare
                [523, 659, 784, 1047].forEach((freq, i) => {
                    setTimeout(() => {
                        this.synthesize('note', {
                            waveType: 'triangle',
                            frequency: freq,
                            duration: 0.2,
                            volume: 0.25
                        });
                    }, i * 100);
                });
                break;
                
            case 'invalid':
                this.synthesize('invalid', {
                    waveType: 'square',
                    frequency: 200,
                    frequencyEnd: 150,
                    duration: 0.15,
                    volume: 0.15
                });
                break;
        }
    }
    
    setEnabled(enabled) {
        this.enabled = enabled;
    }
    
    setVolume(volume) {
        this.volume = Math.max(0, Math.min(1, volume));
    }
}

// Create global sound manager
const soundManager = new SoundManager();
window.soundManager = soundManager;

// Helper function
function playSound(name) {
    soundManager.play(name);
}
window.playSound = playSound;
