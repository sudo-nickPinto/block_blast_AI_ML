/**
 * Splash screen logic for Block Blast
 */

(function() {
    const SPLASH_DURATION = 3500; // ms
    let canSkip = false;
    
    // Create falling blocks in background
    function createFallingBlocks() {
        const container = document.getElementById('falling-blocks');
        const colors = ['#ff6b6b', '#ffd93d', '#6bcb77', '#4d96ff', '#a855f7', '#ff9f43'];
        
        for (let i = 0; i < 15; i++) {
            const block = document.createElement('div');
            block.className = 'falling-block';
            block.style.left = `${Math.random() * 100}%`;
            block.style.background = colors[Math.floor(Math.random() * colors.length)];
            block.style.animationDuration = `${3 + Math.random() * 4}s`;
            block.style.animationDelay = `${Math.random() * 2}s`;
            container.appendChild(block);
        }
    }
    
    // Create floating particles
    function createParticles() {
        const container = document.getElementById('particles');
        
        for (let i = 0; i < 30; i++) {
            const particle = document.createElement('div');
            particle.className = 'particle';
            particle.style.left = `${Math.random() * 100}%`;
            particle.style.top = `${Math.random() * 100}%`;
            particle.style.animationDelay = `${Math.random() * 3}s`;
            particle.style.opacity = 0.1 + Math.random() * 0.4;
            container.appendChild(particle);
        }
    }
    
    // Navigate to home
    function goToHome() {
        if (!canSkip) return;
        
        const splash = document.getElementById('splash-screen');
        splash.classList.add('exiting');
        
        playSound('click');
        
        setTimeout(() => {
            // Check if user exists, go to user select if not
            API.users.list().then(data => {
                if (data.current_user_id) {
                    window.location.href = '/home';
                } else {
                    window.location.href = '/users/';
                }
            }).catch(() => {
                window.location.href = '/users/';
            });
        }, 500);
    }
    
    // Initialize
    function init() {
        createFallingBlocks();
        createParticles();
        
        // Allow skipping after animation
        setTimeout(() => {
            canSkip = true;
        }, 2000);
        
        // Auto-navigate after splash duration
        setTimeout(() => {
            goToHome();
        }, SPLASH_DURATION);
        
        // Click/tap to skip
        document.addEventListener('click', goToHome);
        document.addEventListener('touchstart', goToHome);
    }
    
    // Run when DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
