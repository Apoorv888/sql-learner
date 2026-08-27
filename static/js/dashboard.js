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
            const solvedEl = document.getElementById('dash-stat-solved');
            if (solvedEl) solvedEl.textContent = `${state.total_solved || 0} / 20`;

            const streakEl = document.getElementById('dash-stat-streak');
            if (streakEl) streakEl.textContent = `${state.current_streak || 0} Days`;

            const scoreEl = document.getElementById('dash-stat-score');
            if (scoreEl) scoreEl.textContent = `${state.learning_score || 0} XP`;
            
            const accuracy = (state.total_submissions && state.total_submissions > 0)
                ? Math.round(((state.total_solved || 0) / state.total_submissions) * 100) 
                : 0;
            const accEl = document.getElementById('dash-stat-accuracy');
            if (accEl) accEl.textContent = `${accuracy}%`;

            const mistakesCount = (data.mistakes || []).length;
            const mistakesEl = document.getElementById('dash-stat-mistakes');
            if (mistakesEl) mistakesEl.textContent = mistakesCount;

            const bannerLevel = document.getElementById('banner-level-tag');
            if (bannerLevel && state.current_level) {
                bannerLevel.textContent = `Level ${state.current_level}: Curriculum Track`;
            }

            if (state.last_active_at) {
                const bannerActive = document.getElementById('banner-last-active');
                if (bannerActive) {
                    bannerActive.textContent = `Last active: ${state.last_active_at.substring(0, 10)}`;
                }
            }
        }

        // Render curriculum topics
        if (data.topics) {
            renderCurriculumList(data.topics);
            
            const masteredCount = data.topics.filter(t => t.mastery_status === 'mastered').length;
            const compTag = document.getElementById('curriculum-completion-tag');
            if (compTag) compTag.textContent = `${masteredCount} / 8 Mastered`;
        }

        // Render recommendations
        if (data.recommendations) {
            renderRecommendationsList(data.recommendations);
        } else {
            renderRecommendationsList([]);
        }

        // Render active mistakes
        if (data.mistakes) {
            renderMistakesList(data.mistakes);
        } else {
            renderMistakesList([]);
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

    list.innerHTML = topics.map(t => {
        const desc = t.description ? (t.description.length > 75 ? t.description.substring(0, 75) + '...' : t.description) : 'Curriculum topic';
        let badgeClass = 'badge-info';
        if (t.mastery_status === 'mastered') badgeClass = 'badge-easy';
        if (t.mastery_status === 'weak') badgeClass = 'badge-hard';

        return `
            <div style="padding: 12px 16px; background: var(--bg-surface-elevated); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); display:flex; justify-content:space-between; align-items:center; gap:12px;">
                <div style="flex:1;">
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="font-weight: 700; font-size: 13px; color: var(--text-main);">${t.name}</span>
                        ${t.mastery_status && t.mastery_status !== 'not_started' ? `<span class="badge ${badgeClass}" style="font-size:10px;">${t.mastery_status}</span>` : ''}
                    </div>
                    <div style="font-size: 11px; color: var(--text-muted); margin-top:2px;">${desc}</div>
                </div>
                <a href="/workbench?topic=${t.topic_id || t.id}" class="btn btn-outline btn-sm">Practice</a>
            </div>
        `;
    }).join('');
}

function renderRecommendationsList(recs) {
    const list = document.getElementById('recommended-problems-list');
    if (!list) return;

    if (!recs || recs.length === 0) {
        list.innerHTML = `
            <div style="padding: 16px; text-align: center; color: var(--text-muted);">
                <i class="fa-solid fa-check-double text-success"></i> All current practice goals up to date! Explore all problems in the workbench.
            </div>
        `;
        return;
    }

    list.innerHTML = recs.map(r => `
        <div style="padding: 14px 18px; background: var(--bg-surface-elevated); border-left: 4px solid var(--accent-primary); border-radius: var(--radius-sm); display:flex; justify-content:space-between; align-items:center; gap:12px;">
            <div style="flex:1;">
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
    const curriculumList = document.getElementById('curriculum-topics-list');
    if (curriculumList) {
        curriculumList.innerHTML = `
            <div style="padding: 12px; color: var(--text-muted);">
                <a href="/workbench" class="btn btn-primary">Start Level 1 Fundamentals</a>
            </div>
        `;
    }
    const recsList = document.getElementById('recommended-problems-list');
    if (recsList) {
        recsList.innerHTML = `
            <div style="padding: 16px; text-align: center; color: var(--text-muted);">
                <a href="/workbench" class="btn btn-outline btn-sm">Browse Workbench</a>
            </div>
        `;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});
