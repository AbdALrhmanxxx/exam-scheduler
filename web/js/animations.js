/**
 * Employee Scheduler - Animation Controllers
 * Handles complex animations and visual effects
 */

/**
 * Create floating particles in background
 */
function createParticles() {
    const container = document.getElementById('particles');
    if (!container) return;
    
    const particleCount = 50;
    
    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        particle.style.cssText = `
            left: ${Math.random() * 100}%;
            top: ${Math.random() * 100}%;
            animation-delay: ${Math.random() * 3}s;
            animation-duration: ${2 + Math.random() * 3}s;
        `;
        container.appendChild(particle);
    }
}

/**
 * Update tab indicator position
 * @param {number} tabIndex 
 */
function updateTabIndicator(tabIndex) {
    const tabs = document.querySelectorAll('.tab-btn');
    const indicator = document.getElementById('tabIndicator');
    
    if (!tabs.length || !indicator) return;
    
    const activeTab = tabs[tabIndex];
    if (!activeTab) return;
    
    const tabRect = activeTab.getBoundingClientRect();
    const containerRect = activeTab.parentElement.getBoundingClientRect();
    
    indicator.style.width = `${tabRect.width}px`;
    indicator.style.left = `${tabRect.left - containerRect.left}px`;
}

/**
 * Show loading overlay
 * @param {string} text 
 */
function showLoading(text = 'جاري التحميل...') {
    const overlay = document.getElementById('loadingOverlay');
    const loadingText = document.getElementById('loadingText');
    
    if (loadingText) loadingText.textContent = text;
    if (overlay) overlay.classList.add('active');
}

/**
 * Hide loading overlay
 */
function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) overlay.classList.remove('active');
}

/**
 * Show toast notification
 * @param {Object} options
 * @param {string} options.type - 'success', 'error', 'warning', 'info'
 * @param {string} options.title
 * @param {string} options.message
 * @param {number} options.duration - in ms, default 4000
 */
function showToast({ type = 'info', title = '', message = '', duration = 4000 }) {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    
    const icons = {
        success: '✓',
        error: '✕',
        warning: '⚠',
        info: 'ℹ'
    };
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div class="toast-icon">${icons[type]}</div>
        <div class="toast-content">
            <div class="toast-title">${escapeHtml(title)}</div>
            <div class="toast-message">${escapeHtml(message)}</div>
        </div>
        <button class="toast-close" onclick="this.parentElement.remove()">✕</button>
        <div class="toast-progress"></div>
    `;
    
    container.appendChild(toast);
    
    // Auto remove after duration
    setTimeout(() => {
        toast.classList.add('removing');
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

/**
 * Create confetti burst effect
 * @param {number} x - center X position
 * @param {number} y - center Y position
 */
function createConfetti(x, y) {
    const colors = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#ec4899'];
    const confettiCount = 30;
    
    for (let i = 0; i < confettiCount; i++) {
        const confetti = document.createElement('div');
        confetti.className = 'confetti';
        confetti.style.cssText = `
            background: ${colors[Math.floor(Math.random() * colors.length)]};
            left: ${x}px;
            top: ${y}px;
            transform: rotate(${Math.random() * 360}deg);
            animation-duration: ${2 + Math.random() * 2}s;
            animation-delay: ${Math.random() * 0.3}s;
        `;
        
        // Random direction
        const angle = Math.random() * Math.PI * 2;
        const velocity = 100 + Math.random() * 200;
        confetti.style.setProperty('--vx', `${Math.cos(angle) * velocity}px`);
        confetti.style.setProperty('--vy', `${Math.sin(angle) * velocity}px`);
        
        document.body.appendChild(confetti);
        
        // Remove after animation
        setTimeout(() => confetti.remove(), 3000);
    }
}

/**
 * Animate number counter
 * @param {HTMLElement} element 
 * @param {number} start 
 * @param {number} end 
 * @param {number} duration - in ms
 */
function animateCounter(element, start, end, duration = 1000) {
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.floor(start + (end - start) * eased);
        
        element.textContent = current;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

/**
 * Shake element (error animation)
 * @param {HTMLElement} element 
 */
function shakeElement(element) {
    element.classList.add('shake');
    element.addEventListener('animationend', () => {
        element.classList.remove('shake');
    }, { once: true });
}

/**
 * Pulse glow effect
 * @param {HTMLElement} element 
 */
function pulseGlow(element) {
    element.classList.add('pulse-glow');
    setTimeout(() => {
        element.classList.remove('pulse-glow');
    }, 2000);
}

/**
 * Success pulse effect
 * @param {HTMLElement} element 
 */
function successPulse(element) {
    element.classList.add('success-pulse');
    setTimeout(() => {
        element.classList.remove('success-pulse');
    }, 2000);
}

/**
 * Animate card flip
 * @param {HTMLElement} element 
 */
function flipCard(element) {
    element.classList.add('card-flip');
    element.addEventListener('animationend', () => {
        element.classList.remove('card-flip');
    }, { once: true });
}

/**
 * Scale pop animation
 * @param {HTMLElement} element 
 */
function scalePop(element) {
    element.classList.add('scale-pop');
    element.addEventListener('animationend', () => {
        element.classList.remove('scale-pop');
    }, { once: true });
}

/**
 * Slide in from bottom
 * @param {HTMLElement} element 
 * @param {number} delay - in ms
 */
function slideInBottom(element, delay = 0) {
    element.style.animationDelay = `${delay}ms`;
    element.classList.add('slide-in-bottom');
}

/**
 * Staggered animation for list items
 * @param {NodeList} elements 
 * @param {string} animationClass 
 * @param {number} staggerDelay - delay between each item in ms
 */
function staggerAnimation(elements, animationClass = 'fade-in', staggerDelay = 100) {
    elements.forEach((el, index) => {
        el.style.animationDelay = `${index * staggerDelay}ms`;
        el.classList.add(animationClass);
    });
}

/**
 * Typing animation for text
 * @param {HTMLElement} element 
 * @param {string} text 
 * @param {number} speed - ms per character
 */
async function typeText(element, text, speed = 50) {
    element.textContent = '';
    element.classList.add('typing-text');
    
    for (let i = 0; i < text.length; i++) {
        element.textContent += text[i];
        await sleep(speed);
    }
    
    element.classList.remove('typing-text');
}

/**
 * Initialize all animations on page load
 */
function initAnimations() {
    // Create background particles
    createParticles();
    
    // Set initial tab indicator
    updateTabIndicator(0);
    
    // Add resize handler for tab indicator
    window.addEventListener('resize', debounce(() => {
        const activeTab = document.querySelector('.tab-btn.active');
        if (activeTab) {
            const index = Array.from(activeTab.parentElement.children).indexOf(activeTab);
            updateTabIndicator(index);
        }
    }, 100));
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initAnimations);
