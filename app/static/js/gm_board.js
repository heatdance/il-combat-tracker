document.addEventListener('DOMContentLoaded', () => {
    // The curtain toggle is now handled by WebSockets in dashboard.html, 
    // so we don't need the fetch call here anymore.

    const startBattleBtn = document.getElementById('start-battle-btn');
    // REMOVED: Duplicate listener for start-battle-btn.
    // Logic consolidated in dashboard.html.

    const board = document.getElementById('gm-battle-board');
    if (!board) return;

    // Check if the curtain is dropped (we can look at the button text)
    const isCurtainDropped = () => {
        const btn = document.getElementById('toggle-curtain-btn');
        return btn && btn.innerText.toUpperCase().includes('RAISE');
    };

    // --- BACKGROUND DRAG & RESIZE ---
    const bg = document.getElementById('board-background');
    const bgResizeHandle = document.querySelector('.bg-resize-handle');
    if (bg) {
        let bgMode = null; // 'move' or 'resize'
        let bgStartX, bgStartY, bgStartLeft, bgStartTop, bgStartWidth, bgStartHeight;

        // Mouse down on the resize handle specifically
        if (bgResizeHandle) {
            bgResizeHandle.addEventListener('mousedown', (e) => {
                if (e.button !== 0) return;
                // Only allow edit if curtain is dropped or battle hasn't started
                const startBtn = document.getElementById('start-battle-btn');
                const battleNotStarted = startBtn && !startBtn.disabled;
                if (!isCurtainDropped() && !battleNotStarted) return;

                bgMode = 'resize';
                bgStartX = e.clientX;
                bgStartY = e.clientY;
                bgStartWidth = parseFloat(bg.style.width) || 100;
                bgStartHeight = parseFloat(bg.style.height) || 100;
                e.preventDefault();
                e.stopPropagation(); // Don't trigger the move event
            });
        }

        // Mouse down on the background to move it
        bg.addEventListener('mousedown', (e) => {
            if (e.button !== 0) return;
            // Only allow edit if curtain is dropped or battle hasn't started
            const startBtn = document.getElementById('start-battle-btn');
            const battleNotStarted = startBtn && !startBtn.disabled;
            if (!isCurtainDropped() && !battleNotStarted) return;

            bgMode = 'move';
            bgStartX = e.clientX;
            bgStartY = e.clientY;
            bgStartLeft = parseFloat(bg.style.left) || 0;
            bgStartTop = parseFloat(bg.style.top) || 0;
            e.preventDefault();
        });

        document.addEventListener('mousemove', (e) => {
            if (!bgMode) return;
            const boardRect = board.getBoundingClientRect();
            const deltaX = e.clientX - bgStartX;
            const deltaY = e.clientY - bgStartY;
            const deltaXPct = (deltaX / boardRect.width) * 100;
            const deltaYPct = (deltaY / boardRect.height) * 100;

            if (bgMode === 'move') {
                bg.style.left = `${bgStartLeft + deltaXPct}%`;
                bg.style.top = `${bgStartTop + deltaYPct}%`;
            } else if (bgMode === 'resize') {
                bg.style.width = `${Math.max(10, bgStartWidth + deltaXPct)}%`;
                bg.style.height = `${Math.max(10, bgStartHeight + deltaYPct)}%`;
            }
        });

        document.addEventListener('mouseup', () => {
            if (!bgMode) return;
            bgMode = null;

            fetch('/update_background_transform', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    x_pos: parseFloat(bg.style.left),
                    y_pos: parseFloat(bg.style.top),
                    width: parseFloat(bg.style.width),
                    height: parseFloat(bg.style.height)
                })
            });
        });
    }

    // --- TOKEN DRAG & RESIZE ---
    const tokens = board.querySelectorAll('.board-token');
    tokens.forEach(token => {
        const tokenId = token.dataset.tokenId;
        const resizeHandle = token.querySelector('.resize-handle');
        
        let mode = null; // 'move' or 'resize'
        let startX, startY;
        let startLeftPct, startTopPct, startWidthPct, startHeightPct;

        // Start Moving
        token.addEventListener('mousedown', (e) => {
            if (e.button !== 0 || e.target === resizeHandle) return;
            // Only allow edit if curtain is dropped or battle hasn't started
            const startBtn = document.getElementById('start-battle-btn');
            const battleNotStarted = startBtn && !startBtn.disabled;
            if (!isCurtainDropped() && !battleNotStarted) return;

            mode = 'move';
            startX = e.clientX;
            startY = e.clientY;
            startLeftPct = parseFloat(token.style.left) || 0;
            startTopPct = parseFloat(token.style.top) || 0;
            e.preventDefault(); 
        });

        // Start Resizing
        if (resizeHandle) {
            resizeHandle.addEventListener('mousedown', (e) => {
                if (e.button !== 0) return;
                // Only allow edit if curtain is dropped or battle hasn't started
                const startBtn = document.getElementById('start-battle-btn');
                const battleNotStarted = startBtn && !startBtn.disabled;
                if (!isCurtainDropped() && !battleNotStarted) return;

                mode = 'resize';
                startX = e.clientX;
                startY = e.clientY;
                startWidthPct = parseFloat(token.style.width) || 10;
                startHeightPct = parseFloat(token.style.height) || 15;
                e.preventDefault();
                e.stopPropagation(); // Don't trigger the move event
            });
        }

        // Right-click context menu
        token.addEventListener('contextmenu', (e) => {
            e.preventDefault();
            // Only allow edit if curtain is dropped or battle hasn't started
            const startBtn = document.getElementById('start-battle-btn');
            const battleNotStarted = startBtn && !startBtn.disabled;
            if (!isCurtainDropped() && !battleNotStarted) return;
            
            // Remove any existing context menus
            const existingMenu = document.getElementById('token-context-menu');
            if (existingMenu) existingMenu.remove();
            
            // Create the context menu
            const menu = document.createElement('div');
            menu.id = 'token-context-menu';
            menu.style.position = 'absolute';
            menu.style.left = `${e.pageX}px`;
            menu.style.top = `${e.pageY}px`;
            menu.style.backgroundColor = '#222';
            menu.style.border = '1px solid #555';
            menu.style.padding = '5px';
            menu.style.zIndex = 1000;
            menu.style.color = 'white';
            menu.style.boxShadow = '2px 2px 5px rgba(0,0,0,0.5)';
            
            // Option: Bring Forward
            const bringForwardBtn = document.createElement('div');
            bringForwardBtn.innerText = 'Bring Forward';
            bringForwardBtn.style.padding = '5px 10px';
            bringForwardBtn.style.cursor = 'pointer';
            bringForwardBtn.addEventListener('mouseover', () => bringForwardBtn.style.backgroundColor = '#444');
            bringForwardBtn.addEventListener('mouseout', () => bringForwardBtn.style.backgroundColor = 'transparent');
            bringForwardBtn.addEventListener('click', () => {
                fetch(`/bring_forward/${tokenId}`, { method: 'POST' })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") token.style.zIndex = data.new_z_index;
                    });
                menu.remove();
            });
            
            // Option: Remove Token
            const removeBtn = document.createElement('div');
            removeBtn.innerText = 'Remove Token';
            removeBtn.style.padding = '5px 10px';
            removeBtn.style.cursor = 'pointer';
            removeBtn.style.color = '#ff5252';
            removeBtn.addEventListener('mouseover', () => removeBtn.style.backgroundColor = '#444');
            removeBtn.addEventListener('mouseout', () => removeBtn.style.backgroundColor = 'transparent');
            removeBtn.addEventListener('click', () => {
                if (confirm('Are you sure you want to remove this token from the board?')) {
                    fetch(`/remove_token/${tokenId}`, { method: 'POST' })
                        .then(res => res.json())
                        .then(data => {
                            if (data.status === "success") {
                                token.remove(); // Remove from DOM
                                
                                // Check if board is empty to disable start battle button
                                const remainingTokens = board.querySelectorAll('.board-token');
                                const startBtn = document.getElementById('start-battle-btn');
                                if (startBtn && remainingTokens.length === 0) {
                                    startBtn.disabled = true;
                                }
                            }
                        });
                }
                menu.remove();
            });
            
            menu.appendChild(bringForwardBtn);
            menu.appendChild(removeBtn);
            document.body.appendChild(menu);
            
            // Close menu if clicked outside
            document.addEventListener('click', function closeMenu(e) {
                if (!menu.contains(e.target)) {
                    menu.remove();
                    document.removeEventListener('click', closeMenu);
                }
            });
        });

        // Toggle HP Visibility
        const hpBtn = token.querySelector('.toggle-hp-btn');
        if (hpBtn) {
            hpBtn.addEventListener('click', (e) => {
                e.stopPropagation(); // Don't trigger drag
                // Only allow edit if curtain is dropped or battle hasn't started
                const startBtn = document.getElementById('start-battle-btn');
                const battleNotStarted = startBtn && !startBtn.disabled;
                if (!isCurtainDropped() && !battleNotStarted) return;

                fetch(`/toggle_hp/${tokenId}`, { method: 'POST' })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") {
                            hpBtn.style.background = data.hp_visible ? '#f5d41e' : '#93000a';
                            hpBtn.style.color = data.hp_visible ? '#131313' : 'white';
                        }
                    });
            });
        }

        // Toggle Name Visibility
        const nameBtn = token.querySelector('.toggle-name-btn');
        if (nameBtn) {
            nameBtn.addEventListener('click', (e) => {
                e.stopPropagation(); // Don't trigger drag
                // Only allow edit if curtain is dropped or battle hasn't started
                const startBtn = document.getElementById('start-battle-btn');
                const battleNotStarted = startBtn && !startBtn.disabled;
                if (!isCurtainDropped() && !battleNotStarted) return;

                fetch(`/toggle_name/${tokenId}`, { method: 'POST' })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") {
                            nameBtn.style.background = data.name_visible ? '#f5d41e' : '#93000a';
                            nameBtn.style.color = data.name_visible ? '#131313' : 'white';
                        }
                    });
            });
        }

        document.addEventListener('mousemove', (e) => {
            if (!mode) return;
            const boardRect = board.getBoundingClientRect();
            const deltaX = e.clientX - startX;
            const deltaY = e.clientY - startY;
            const deltaXPct = (deltaX / boardRect.width) * 100;
            const deltaYPct = (deltaY / boardRect.height) * 100;

            if (mode === 'move') {
                token.style.left = `${startLeftPct + deltaXPct}%`;
                token.style.top = `${startTopPct + deltaYPct}%`;
            } else if (mode === 'resize') {
                // Ensure it doesn't get too small (min 3%)
                const newWidth = Math.max(3, startWidthPct + deltaXPct);
                const newHeight = Math.max(3, startHeightPct + deltaYPct);
                token.style.width = `${newWidth}%`;
                token.style.height = `${newHeight}%`;
            }
        });

        document.addEventListener('mouseup', () => {
            if (!mode) return;
            mode = null;

            // Send the new position AND size to the server
            fetch(`/update_token/${tokenId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    x_pos: parseFloat(token.style.left),
                    y_pos: parseFloat(token.style.top),
                    width: parseFloat(token.style.width),
                    height: parseFloat(token.style.height)
                })
            });
        });
    });
});