/**
 * Game board and logic for Block Blast
 */

(function() {
    // Game state
    let gameState = null;
    let selectedBlock = null;
    let isDragging = false;
    let dragOffset = { x: 0, y: 0 };
    let mousePos = { x: 0, y: 0 };
    
    // Canvas and rendering
    let boardCanvas, boardCtx;
    let boardRect = { x: 0, y: 0, width: 0, height: 0 };
    let cellSize = 0;
    
    // Block colors
    const BLOCK_COLORS = {
        'I': '#ff6b6b',
        'O': '#ffd93d',
        'T': '#a855f7',
        'S': '#6bcb77',
        'Z': '#ff9f43',
        'L': '#4d96ff',
        'J': '#fd79a8',
        'dot': '#00cec9'
    };
    
    // Particle system
    let particles = null;
    
    /**
     * Initialize the game
     */
    async function init() {
        // Get canvas
        boardCanvas = document.getElementById('game-board');
        boardCtx = boardCanvas.getContext('2d');
        
        // Initialize particle system
        particles = new ParticleSystem(document.getElementById('particles'));
        
        // Setup canvas size
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        
        // Load game state
        await loadGameState();
        
        // Setup event listeners
        setupEventListeners();
        
        // Start render loop
        requestAnimationFrame(render);
    }
    
    /**
     * Resize canvas to fit screen
     */
    function resizeCanvas() {
        const container = boardCanvas.parentElement;
        const maxSize = Math.min(container.clientWidth - 32, 450);
        
        boardCanvas.width = maxSize;
        boardCanvas.height = maxSize;
        
        cellSize = maxSize / 8;
        
        const canvasRect = boardCanvas.getBoundingClientRect();
        boardRect = {
            x: canvasRect.left,
            y: canvasRect.top,
            width: canvasRect.width,
            height: canvasRect.height
        };
    }
    
    /**
     * Load game state from API
     */
    async function loadGameState() {
        try {
            const state = await API.game.getState();
            if (state.active) {
                gameState = state;
                updateUI();
                renderBlocks();
            } else {
                // Start new game
                const newState = await API.game.newGame();
                gameState = newState;
                updateUI();
                renderBlocks();
            }
        } catch (error) {
            console.error('Failed to load game state:', error);
        }
    }
    
    /**
     * Update UI elements
     */
    function updateUI() {
        if (!gameState) return;
        
        // Update score
        document.getElementById('score').textContent = gameState.score || 0;
        
        // Update combo display
        const comboDisplay = document.getElementById('combo-display');
        if (gameState.combo > 1) {
            comboDisplay.classList.add('active');
            document.getElementById('combo').textContent = gameState.combo;
        } else {
            comboDisplay.classList.remove('active');
        }
    }
    
    /**
     * Render block slots
     */
    function renderBlocks() {
        if (!gameState || !gameState.current_blocks) return;
        
        const slots = document.querySelectorAll('.block-slot');
        
        gameState.current_blocks.forEach((block, index) => {
            const slot = slots[index];
            const canvas = slot.querySelector('.block-canvas');
            const ctx = canvas.getContext('2d');
            
            // Clear canvas
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            if (!block) {
                slot.classList.add('empty');
                return;
            }
            
            slot.classList.remove('empty');
            slot.dataset.index = index;
            
            // Draw block
            const shape = block.shape;
            const color = BLOCK_COLORS[block.type] || BLOCK_COLORS['dot'];
            const blockCellSize = 20;
            
            // Center block in canvas
            const blockWidth = shape[0].length * blockCellSize;
            const blockHeight = shape.length * blockCellSize;
            const offsetX = (canvas.width - blockWidth) / 2;
            const offsetY = (canvas.height - blockHeight) / 2;
            
            shape.forEach((row, r) => {
                row.forEach((cell, c) => {
                    if (cell) {
                        const x = offsetX + c * blockCellSize;
                        const y = offsetY + r * blockCellSize;
                        drawCell(ctx, x, y, blockCellSize - 2, color);
                    }
                });
            });
        });
    }
    
    /**
     * Draw a single cell
     */
    function drawCell(ctx, x, y, size, color, highlight = false) {
        // Main cell
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.roundRect(x, y, size, size, 4);
        ctx.fill();
        
        // Highlight (top-left)
        const gradient = ctx.createLinearGradient(x, y, x + size, y + size);
        gradient.addColorStop(0, 'rgba(255, 255, 255, 0.3)');
        gradient.addColorStop(0.5, 'rgba(255, 255, 255, 0)');
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0.2)');
        ctx.fillStyle = gradient;
        ctx.fill();
        
        // Border
        ctx.strokeStyle = highlight ? '#fff' : 'rgba(0, 0, 0, 0.2)';
        ctx.lineWidth = highlight ? 2 : 1;
        ctx.stroke();
    }
    
    /**
     * Main render loop
     */
    function render() {
        // Clear canvas
        boardCtx.clearRect(0, 0, boardCanvas.width, boardCanvas.height);
        
        // Draw grid
        drawGrid();
        
        // Draw placed blocks
        if (gameState && gameState.board) {
            drawBoard();
        }
        
        // Draw ghost (preview) if dragging
        if (isDragging && selectedBlock !== null && gameState) {
            drawGhost();
        }
        
        requestAnimationFrame(render);
    }
    
    /**
     * Draw the grid
     */
    function drawGrid() {
        const gridColor = getComputedStyle(document.body).getPropertyValue('--cell-border') || 'rgba(255, 255, 255, 0.1)';
        const cellBg = getComputedStyle(document.body).getPropertyValue('--cell-bg') || 'rgba(255, 255, 255, 0.03)';
        
        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                const x = c * cellSize;
                const y = r * cellSize;
                
                // Cell background
                boardCtx.fillStyle = cellBg;
                boardCtx.beginPath();
                boardCtx.roundRect(x + 2, y + 2, cellSize - 4, cellSize - 4, 4);
                boardCtx.fill();
                
                // Cell border
                boardCtx.strokeStyle = gridColor;
                boardCtx.lineWidth = 1;
                boardCtx.stroke();
            }
        }
    }
    
    /**
     * Draw placed blocks on board
     */
    function drawBoard() {
        const board = gameState.board;
        const colors = gameState.board_colors || {};
        
        for (let r = 0; r < 8; r++) {
            for (let c = 0; c < 8; c++) {
                if (board[r][c]) {
                    const x = c * cellSize + 2;
                    const y = r * cellSize + 2;
                    const color = colors[`${r},${c}`] || '#54a0ff';
                    drawCell(boardCtx, x, y, cellSize - 4, color);
                }
            }
        }
    }
    
    /**
     * Draw ghost preview of block placement
     */
    function drawGhost() {
        const block = gameState.current_blocks[selectedBlock];
        if (!block) return;
        
        // Calculate grid position from mouse
        const canvasRect = boardCanvas.getBoundingClientRect();
        const mx = mousePos.x - canvasRect.left;
        const my = mousePos.y - canvasRect.top;
        
        // Get grid cell under mouse (accounting for block center)
        const shape = block.shape;
        const blockWidth = shape[0].length * cellSize;
        const blockHeight = shape.length * cellSize;
        
        const gridCol = Math.floor((mx - blockWidth / 2) / cellSize + 0.5);
        const gridRow = Math.floor((my - blockHeight / 2) / cellSize + 0.5);
        
        // Check if valid placement
        const valid = canPlace(block, gridRow, gridCol);
        const color = valid ? 'rgba(84, 160, 255, 0.5)' : 'rgba(252, 92, 101, 0.5)';
        
        // Draw ghost cells
        shape.forEach((row, r) => {
            row.forEach((cell, c) => {
                if (cell) {
                    const x = (gridCol + c) * cellSize + 2;
                    const y = (gridRow + r) * cellSize + 2;
                    
                    boardCtx.fillStyle = color;
                    boardCtx.beginPath();
                    boardCtx.roundRect(x, y, cellSize - 4, cellSize - 4, 4);
                    boardCtx.fill();
                }
            });
        });
    }
    
    /**
     * Check if block can be placed
     */
    function canPlace(block, row, col) {
        const shape = block.shape;
        const board = gameState.board;
        
        for (let r = 0; r < shape.length; r++) {
            for (let c = 0; c < shape[0].length; c++) {
                if (shape[r][c]) {
                    const br = row + r;
                    const bc = col + c;
                    
                    // Check bounds
                    if (br < 0 || br >= 8 || bc < 0 || bc >= 8) {
                        return false;
                    }
                    
                    // Check collision
                    if (board[br][bc]) {
                        return false;
                    }
                }
            }
        }
        
        return true;
    }
    
    /**
     * Place block on board
     */
    async function placeBlock(blockIndex, row, col) {
        try {
            const result = await API.game.makeMove(blockIndex, row, col);
            
            if (result.success) {
                playSound('place');
                
                // Update state
                gameState = result.state;
                updateUI();
                renderBlocks();
                
                // Handle line clears
                if (result.lines_cleared > 0) {
                    playSound('clear');
                    
                    // Screen shake for big clears
                    if (result.lines_cleared >= 2) {
                        document.querySelector('.game-screen').classList.add('shake');
                        setTimeout(() => {
                            document.querySelector('.game-screen').classList.remove('shake');
                        }, 300);
                    }
                }
                
                // Handle combo
                if (result.combo > 1) {
                    playSound('combo');
                    
                    // Show score popup
                    const popup = document.getElementById('score-popups');
                    const rect = boardCanvas.getBoundingClientRect();
                    particles.scorePopup(
                        rect.width / 2,
                        rect.height / 2,
                        result.points_earned,
                        popup
                    );
                }
                
                // Check game over
                if (result.game_over) {
                    showGameOver();
                }
                
                // Auto-save
                API.game.save();
            } else {
                playSound('invalid');
            }
        } catch (error) {
            console.error('Failed to place block:', error);
            playSound('invalid');
        }
    }
    
    /**
     * Show game over screen
     */
    async function showGameOver() {
        playSound('gameover');
        
        const overlay = document.getElementById('game-over');
        document.getElementById('final-score').textContent = gameState.score;
        document.getElementById('lines-cleared').textContent = gameState.total_lines_cleared || 0;
        document.getElementById('blocks-placed').textContent = gameState.blocks_placed || 0;
        document.getElementById('best-combo').textContent = gameState.best_combo_this_game || 0;
        
        // Check for new high score
        try {
            const userData = await API.users.list();
            if (userData.current_user_id) {
                const user = await API.users.get(userData.current_user_id);
                if (gameState.score > (user.statistics?.high_score || 0)) {
                    document.getElementById('new-high-score').style.display = 'block';
                    playSound('highscore');
                }
            }
        } catch (e) {
            console.error('Failed to check high score:', e);
        }
        
        // End game (saves stats)
        await API.game.end();
        
        overlay.style.display = 'flex';
    }
    
    /**
     * Setup event listeners
     */
    function setupEventListeners() {
        // Back button
        document.getElementById('back-btn').addEventListener('click', async () => {
            playSound('click');
            await API.game.save();
            window.location.href = '/home';
        });
        
        // Play again
        document.getElementById('play-again-btn').addEventListener('click', async () => {
            playSound('click');
            document.getElementById('game-over').style.display = 'none';
            document.getElementById('new-high-score').style.display = 'none';
            const newState = await API.game.newGame();
            gameState = newState;
            updateUI();
            renderBlocks();
        });
        
        // Home button
        document.getElementById('home-btn').addEventListener('click', () => {
            playSound('click');
            window.location.href = '/home';
        });
        
        // Block slot interactions
        const tray = document.getElementById('block-tray');
        
        // Mouse events
        tray.addEventListener('mousedown', onBlockMouseDown);
        document.addEventListener('mousemove', onMouseMove);
        document.addEventListener('mouseup', onMouseUp);
        
        // Touch events
        tray.addEventListener('touchstart', onBlockTouchStart, { passive: false });
        document.addEventListener('touchmove', onTouchMove, { passive: false });
        document.addEventListener('touchend', onTouchEnd);
    }
    
    /**
     * Handle block mouse down
     */
    function onBlockMouseDown(e) {
        const slot = e.target.closest('.block-slot');
        if (!slot || slot.classList.contains('empty')) return;
        
        selectedBlock = parseInt(slot.dataset.index);
        isDragging = true;
        slot.classList.add('dragging');
        
        mousePos = { x: e.clientX, y: e.clientY };
    }
    
    /**
     * Handle mouse move
     */
    function onMouseMove(e) {
        mousePos = { x: e.clientX, y: e.clientY };
    }
    
    /**
     * Handle mouse up
     */
    function onMouseUp(e) {
        if (!isDragging || selectedBlock === null) return;
        
        const slots = document.querySelectorAll('.block-slot');
        slots[selectedBlock]?.classList.remove('dragging');
        
        // Try to place block
        const canvasRect = boardCanvas.getBoundingClientRect();
        const mx = e.clientX - canvasRect.left;
        const my = e.clientY - canvasRect.top;
        
        // Check if mouse is over board
        if (mx >= 0 && mx < canvasRect.width && my >= 0 && my < canvasRect.height) {
            const block = gameState.current_blocks[selectedBlock];
            if (block) {
                const shape = block.shape;
                const blockWidth = shape[0].length * cellSize;
                const blockHeight = shape.length * cellSize;
                
                const gridCol = Math.floor((mx - blockWidth / 2) / cellSize + 0.5);
                const gridRow = Math.floor((my - blockHeight / 2) / cellSize + 0.5);
                
                if (canPlace(block, gridRow, gridCol)) {
                    placeBlock(selectedBlock, gridRow, gridCol);
                }
            }
        }
        
        isDragging = false;
        selectedBlock = null;
    }
    
    /**
     * Handle block touch start
     */
    function onBlockTouchStart(e) {
        const slot = e.target.closest('.block-slot');
        if (!slot || slot.classList.contains('empty')) return;
        
        e.preventDefault();
        
        selectedBlock = parseInt(slot.dataset.index);
        isDragging = true;
        slot.classList.add('dragging');
        
        const touch = e.touches[0];
        mousePos = { x: touch.clientX, y: touch.clientY };
    }
    
    /**
     * Handle touch move
     */
    function onTouchMove(e) {
        if (isDragging) {
            e.preventDefault();
            const touch = e.touches[0];
            mousePos = { x: touch.clientX, y: touch.clientY };
        }
    }
    
    /**
     * Handle touch end
     */
    function onTouchEnd(e) {
        if (!isDragging || selectedBlock === null) return;
        
        const slots = document.querySelectorAll('.block-slot');
        slots[selectedBlock]?.classList.remove('dragging');
        
        // Try to place block at last touch position
        const canvasRect = boardCanvas.getBoundingClientRect();
        const mx = mousePos.x - canvasRect.left;
        const my = mousePos.y - canvasRect.top;
        
        if (mx >= 0 && mx < canvasRect.width && my >= 0 && my < canvasRect.height) {
            const block = gameState.current_blocks[selectedBlock];
            if (block) {
                const shape = block.shape;
                const blockWidth = shape[0].length * cellSize;
                const blockHeight = shape.length * cellSize;
                
                const gridCol = Math.floor((mx - blockWidth / 2) / cellSize + 0.5);
                const gridRow = Math.floor((my - blockHeight / 2) / cellSize + 0.5);
                
                if (canPlace(block, gridRow, gridCol)) {
                    placeBlock(selectedBlock, gridRow, gridCol);
                }
            }
        }
        
        isDragging = false;
        selectedBlock = null;
    }
    
    // Initialize when DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
