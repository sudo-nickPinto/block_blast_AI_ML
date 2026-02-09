/**
 * User selection screen logic for Block Blast
 */

(function() {
    let users = [];
    
    // Load users
    async function loadUsers() {
        try {
            const data = await API.users.list();
            users = data.users || [];
            renderUserList();
            updateUserCount();
        } catch (error) {
            console.error('Failed to load users:', error);
        }
    }
    
    // Render user list
    function renderUserList() {
        const container = document.getElementById('user-list');
        container.innerHTML = '';
        
        if (users.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">👤</div>
                    <h3>No Players Yet</h3>
                    <p>Create a player to get started!</p>
                </div>
            `;
            return;
        }
        
        users.forEach((user, index) => {
            const card = createUserCard(user, index);
            container.appendChild(card);
        });
    }
    
    // Create user card element
    function createUserCard(user, index) {
        const card = document.createElement('div');
        card.className = 'user-card';
        card.style.animationDelay = `${index * 0.05}s`;
        
        // Get avatar URL
        let avatarUrl = `https://api.dicebear.com/7.x/avataaars/svg?seed=${user.id}`;
        if (user.avatar_info) {
            if (user.avatar_info.path) {
                avatarUrl = user.avatar_info.path;
            } else if (user.avatar_info.type === 'dicebear') {
                avatarUrl = `https://api.dicebear.com/7.x/${user.avatar_info.style}/svg?seed=${user.avatar_info.seed}`;
            } else if (user.avatar_info.color) {
                // Premade avatar - create colored circle
                avatarUrl = `data:image/svg+xml,${encodeURIComponent(`
                    <svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="50" cy="50" r="48" fill="${user.avatar_info.color}" stroke="white" stroke-width="2"/>
                        <text x="50" y="60" font-size="40" text-anchor="middle" fill="white">${user.avatar_info.icon || '😀'}</text>
                    </svg>
                `)}`;
            }
        }
        
        card.innerHTML = `
            <img class="avatar" src="${avatarUrl}" alt="${user.name}">
            <div class="user-card-info">
                <h3>${user.name}</h3>
                <p>Best: <span>${user.high_score || 0}</span> • ${user.games_played || 0} games</p>
            </div>
            <div class="user-card-actions">
                <button class="icon-btn edit" data-id="${user.id}" title="Edit">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                    </svg>
                </button>
                <button class="icon-btn delete" data-id="${user.id}" title="Delete">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <polyline points="3 6 5 6 21 6"/>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                    </svg>
                </button>
            </div>
        `;
        
        // Click to select
        card.addEventListener('click', (e) => {
            if (!e.target.closest('.icon-btn')) {
                selectUser(user.id);
            }
        });
        
        // Edit button
        card.querySelector('.edit').addEventListener('click', (e) => {
            e.stopPropagation();
            editUser(user.id);
        });
        
        // Delete button
        card.querySelector('.delete').addEventListener('click', (e) => {
            e.stopPropagation();
            deleteUser(user.id, user.name);
        });
        
        return card;
    }
    
    // Update user count
    function updateUserCount() {
        const countEl = document.getElementById('user-count');
        const count = users.length;
        countEl.textContent = count === 1 ? '1 player' : `${count} players`;
    }
    
    // Select user
    async function selectUser(id) {
        playSound('click');
        try {
            await API.users.select(id);
            window.location.href = '/home';
        } catch (error) {
            console.error('Failed to select user:', error);
        }
    }
    
    // Edit user
    function editUser(id) {
        playSound('click');
        window.location.href = `/users/profile?id=${id}`;
    }
    
    // Delete user
    async function deleteUser(id, name) {
        playSound('click');
        if (!confirm(`Delete player "${name}"? This cannot be undone.`)) {
            return;
        }
        
        try {
            await API.users.delete(id);
            loadUsers();
        } catch (error) {
            console.error('Failed to delete user:', error);
        }
    }
    
    // Add new user
    async function addUser() {
        playSound('click');
        try {
            const data = await API.users.create(`Player ${users.length + 1}`);
            if (data.success && data.user) {
                // Go to profile edit for new user
                await API.users.select(data.user.id);
                window.location.href = `/users/profile?id=${data.user.id}&new=1`;
            }
        } catch (error) {
            console.error('Failed to create user:', error);
        }
    }
    
    // Setup event listeners
    function setupEventListeners() {
        document.getElementById('add-user-btn').addEventListener('click', addUser);
    }
    
    // Initialize
    function init() {
        loadUsers();
        setupEventListeners();
    }
    
    // Run when DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
