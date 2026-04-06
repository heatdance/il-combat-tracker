/**
 * UI Utilities for non-blocking feedback (toasts, modals, disconnect overlay)
 */

function showToast(message, type = "info") {
    const container = document.getElementById('toast-container');
    if (!container) {
        const div = document.createElement('div');
        div.id = 'toast-container';
        document.body.appendChild(div);
    }
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${message}</span>
        <span class="toast-close">&times;</span>
    `;
    
    document.getElementById('toast-container').appendChild(toast);
    
    const closeBtn = toast.querySelector('.toast-close');
    closeBtn.onclick = () => toast.remove();
    
    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            toast.style.transition = 'all 0.3s ease-in';
            setTimeout(() => toast.remove(), 300);
        }
    }, 5000);
}

function showConfirm(message, onConfirm) {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal-content">
            <p>${message}</p>
            <div class="modal-buttons">
                <button class="modal-btn modal-btn-cancel" id="modal-cancel">Cancel</button>
                <button class="modal-btn modal-btn-confirm" id="modal-confirm">Confirm</button>
            </div>
        </div>
    `;
    document.body.appendChild(overlay);
    
    document.getElementById('modal-cancel').onclick = () => overlay.remove();
    document.getElementById('modal-confirm').onclick = () => {
        overlay.remove();
        onConfirm();
    };
}

function showDisconnectOverlay() {
    const overlay = document.createElement('div');
    overlay.id = 'disconnect-overlay';
    overlay.style = 'position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.95); color: #ffb4ab; display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 10001; font-family: sans-serif;';
    overlay.innerHTML = '<h1 style="color: #ffb4ab;">Server Stopped</h1><p style="color: #e5e2e1;">The connection to the server was lost.</p><button onclick="window.location.href=\'/login\'" style="padding: 10px 20px; background: #f5d41e; color: #131313; border: none; border-radius: 0px; cursor: pointer; font-size: 16px; font-weight: bold;">Return to Login</button>';
    document.body.appendChild(overlay);
}
