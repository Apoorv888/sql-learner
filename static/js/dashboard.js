/**
 * Dashboard Controller
 */

async function loadDashboard() {
    try {
        const res = await fetch('/api/progress');
        if (!res.ok) {
            renderFallbackDashboard();
            return;
        }
        const data = await res.json();
        
        // Update stats
        if (data.learner_state) {
            const state = data.learner_state;
            document.getElementById('dash-stat-solved').textContent = `${state.total_solved || 0} / 20`;
            document.getElementById('dash-stat-streak').textContent = `${state.current_streak || 0} Days`;
            document.getElementById('dash-stat-score').textContent = `${state.learning_score || 0} XP`;
            
            const accuracy = state.total_submissions > 0 
                ? Math.round((state.total_solved / state.total_submissions) * 100) 
                : 0;
            document.getElementById('dash-stat-accuracy').textContent = `${accuracy}%`;
        }

        // Render curriculum topics
        if (data.topics) {
            renderCurriculumList(data.topics);
        }

        // Render recommendations
        if (data.recommendations) {
            renderRecommendationsList(data.recommendations);
        }

        // Render active mistakes
        if (data.mistakes) {
            renderMistakesList(data.mistakes);
        }
    } catch (e) {
        console.error('Error loading dashboard:', e);
        renderFallbackDashboard();
    }
}

function renderCurriculumList(topics) {
    const list = document.getElementById('curriculum-topics-list');
    if (!list) return;

    if (!topics || topics.length === 0) {
        list.innerHTML = `<div style="color:var(--text-muted); padding:10px;">No topics loaded yet.</div>`;
        return;
    }

    list.innerHTML = topics.map(t => `
        <div style="padding: 12px 16px; background: var(--bg-surface-elevated); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-weight: 700; font-size: 13px; color: var(--text-main);">${t.name}</div>
                <div style="font-size: 11px; color: var(--text-muted); margin-top:2px;">${t.description.substring(0, 75)}...</div>
            </div>
            <a href="/workbench?topic=${t.id}" class="btn btn-outline btn-sm">Practice</a>
        </div>
    `).join('');
}

function renderRecommendationsList(recs) {
    const list = document.getElementById('recommended-problems-list');
    if (!list) return;

    if (!recs || recs.length === 0) {
        list.innerHTML = `
            <div style="padding: 16px; text-align: center; color: var(--text-muted);">
                <i class="fa-solid fa-check-double text-success"></i> All current practice goals up to date! Explore new problems in the workbench.
            </div>
        `;
        return;
    }

    list.innerHTML = recs.map(r => `
        <div style="padding: 14px 18px; background: var(--bg-surface-elevated); border-left: 4px solid var(--accent-primary); border-radius: var(--radius-sm); display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-weight: 700; font-size: 14px; color: #fff;">${r.title}</div>
                <div style="font-size: 12px; color: var(--status-info); margin-top: 4px;">
                    <i class="fa-solid fa-lightbulb"></i> ${r.reason}
                </div>
            </div>
            <a href="/workbench/${r.problem_id}" class="btn btn-primary btn-sm">Solve Now</a>
        </div>
    `).join('');
}

function renderMistakesList(mistakes) {
    const list = document.getElementById('active-mistakes-list');
    if (!list) return;

    if (!mistakes || mistakes.length === 0) {
        list.innerHTML = `
            <div style="padding: 16px; text-align: center; color: var(--text-muted);">
                <i class="fa-solid fa-shield-halved text-success"></i> No active traps logged yet. Keep practicing!
            </div>
        `;
        return;
    }

    list.innerHTML = mistakes.map(m => `
        <div style="padding: 10px 14px; background: var(--bg-surface-elevated); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); display:flex; justify-content:space-between; align-items:center;">
            <div>
                <span class="badge badge-hard" style="font-size:10px;">${m.mistake_category}</span>
                <span style="font-weight: 600; font-size: 13px; margin-left: 8px; color: var(--text-main);">${m.mistake_title}</span>
            </div>
            <span style="font-size: 11px; color: var(--text-dim);">Repeated: ${m.occurrence_count}x</span>
        </div>
    `).join('');
}

function renderFallbackDashboard() {
    const list = document.getElementById('curriculum-topics-list');
    if (list) {
        list.innerHTML = `
            <div style="padding: 12px; color: var(--text-muted);">
                <a href="/workbench" class="btn btn-primary">Start Level 1 Fundamentals</a>
            </div>
        `;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});
