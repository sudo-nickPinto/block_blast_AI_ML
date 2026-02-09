/**
 * Home screen logic for Block Blast
 */

(function() {
    let currentUser = null;
    let hasSavedGame = false;
    
    // Load user info
    async function loadUserInfo() {
        try {
            const data = await API.users.list();
            
            if (data.current_user_id) {
                const userInfo = await API.users.get(data.current_user_id);
                currentUser = userInfo;
                updateUserDisplay(userInfo);
                
                // Check for saved game
                hasSavedGame = userInfo.has_saved_game;
                updateResumeButton();
            } else {
                // No user selected, redirect to user select
                window.location.href = '/users/';
            }
        } catch (error) {
            console.error('Failed to load user:', error);
            window.location.href = '/users/';
        }
    }
    
    // Update user display
    function updateUserDisplay(user) {
        const avatar = document.getElementById('user-avatar');
        const name = document.getElementById('user-name');
        const highScore = document.getElementById('high-score');
        
        // Set avatar
        if (user.avatar_info && user.avatar_info.path) {
            avatar.src = user.avatar_info.path;
        } else if (user.avatar_info && user.avatar_info.type === 'dicebear') {
            avatar.src = `https://api.dicebear.com/7.x/${user.avatar_info.style}/svg?seed=${user.avatar_info.seed}`;
        } else {
            // Use DiceBear as fallback
            avatar.src = `https://api.dicebear.com/7.x/avataaars/svg?seed=${user.id}`;
        }
        
        name.textContent = user.name;
        highScore.textContent = user.statistics?.high_score || 0;
    }
    
    // Update resume button visibility
    function updateResumeButton() {
        const resumeBtn = document.getElementById('resume-btn');
        resumeBtn.style.display = hasSavedGame ? 'flex' : 'none';
    }
    
    // Event handlers
    function setupEventListeners() {
        // Play button
        document.getElementById('play-btn').addEventListener('click', async () => {
            playSound('click');
            try {
                await API.game.newGame();
                window.location.href = '/play';
            } catch (error) {
                console.error('Failed to start game:', error);
            }
        });
        
        // Resume button
        document.getElementById('resume-btn').addEventListener('click', async () => {
            playSound('click');
            try {
                await API.game.load();
                window.location.href = '/play';
            } catch (error) {
                console.error('Failed to load game:', error);
                // Start new game instead
                await API.game.newGame();
                window.location.href = '/play';
            }
        });
        
        // Stats button
        document.getElementById('stats-btn').addEventListener('click', () => {
            playSound('click');
            window.location.href = '/stats';
        });
        
        // Settings button
        document.getElementById('settings-btn').addEventListener('click', () => {
            playSound('click');
            window.location.href = '/settings';
        });
        
        // Switch user button
        document.getElementById('switch-user-btn').addEventListener('click', () => {
            playSound('click');
            window.location.href = '/users/';
        });
    }
    
    // Initialize
    function init() {
        loadUserInfo();
        setupEventListeners();
    }
    
    // Run when DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
