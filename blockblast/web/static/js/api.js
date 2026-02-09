/**
 * API client for Block Blast
 */

const API = {
    baseUrl: '/api',
    
    /**
     * Make an API request
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };
        
        if (options.body && typeof options.body === 'object') {
            config.body = JSON.stringify(options.body);
        }
        
        try {
            const response = await fetch(url, config);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'API request failed');
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    // User methods
    users: {
        async list() {
            return API.request('/users');
        },
        
        async get(id) {
            return API.request(`/users/${id}`);
        },
        
        async create(name = 'New Player') {
            return API.request('/users', {
                method: 'POST',
                body: { name }
            });
        },
        
        async update(id, data) {
            return API.request(`/users/${id}`, {
                method: 'PUT',
                body: data
            });
        },
        
        async delete(id) {
            return API.request(`/users/${id}`, {
                method: 'DELETE'
            });
        },
        
        async select(id) {
            return API.request(`/users/${id}/select`, {
                method: 'POST'
            });
        }
    },
    
    // Game methods
    game: {
        async getState() {
            return API.request('/game/state');
        },
        
        async newGame() {
            return API.request('/game/new', { method: 'POST' });
        },
        
        async makeMove(blockIndex, row, col) {
            return API.request('/game/move', {
                method: 'POST',
                body: { block_index: blockIndex, row, col }
            });
        },
        
        async save() {
            return API.request('/game/save', { method: 'POST' });
        },
        
        async load() {
            return API.request('/game/load', { method: 'POST' });
        },
        
        async end() {
            return API.request('/game/end', { method: 'POST' });
        }
    },
    
    // Settings methods
    settings: {
        async get() {
            return API.request('/settings');
        },
        
        async update(data) {
            return API.request('/settings', {
                method: 'PUT',
                body: data
            });
        }
    },
    
    // Avatars
    avatars: {
        async list() {
            return API.request('/avatars');
        }
    }
};

// Make API globally available
window.API = API;
