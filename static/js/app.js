/**
 * Core Application Coordinator for SQL Learner
 */

// Toast notification helper
function showToast(message, type = 'info', durationMs = 3500) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let iconClass = 'fa-info-circle text-info';
    if (type === 'success') iconClass = 'fa-check-circle text-success';
    if (type === 'error') iconClass = 'fa-triangle-exclamation text-error';

    toast.innerHTML = `
        <i class="fa-solid ${iconClass}"></i>
        <div style="flex:1;">${message}</div>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, durationMs);
}

// Fetch header learner stats (streak, XP)
async function refreshHeaderStats() {
    try {
        const res = await fetch('/api/progress');
        if (!res.ok) return;
        const data = await res.json();
        if (data && data.learner_state) {
            const streakElem = document.getElementById('header-streak-count');
            const scoreElem = document.getElementById('header-score-count');
            if (streakElem) streakElem.textContent = data.learner_state.current_streak || 0;
            if (scoreElem) scoreElem.textContent = data.learner_state.learning_score || 0;
        }
    } catch (e) {
        console.debug('Header stats fetch error (offline or initializing):', e);
    }
}

// Resume active learning session
async function resumeActiveSession() {
    try {
        const res = await fetch('/api/sessions/resume');
        if (!res.ok) {
            window.location.href = '/workbench';
            return;
        }
        const data = await res.json();
        if (data && data.active_problem_id) {
            window.location.href = `/workbench/${data.active_problem_id}`;
        } else {
            window.location.href = '/workbench';
        }
    } catch (e) {
        window.location.href = '/workbench';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    refreshHeaderStats();
});
