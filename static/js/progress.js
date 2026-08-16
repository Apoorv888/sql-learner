/**
 * Topic Mastery & Diagnostics Page Controller
 */

document.addEventListener('DOMContentLoaded', async () => {
    try {
        const res = await fetch('/api/progress');
        const data = await res.json();
        renderTopicMastery(data.topics || []);
        renderMistakesDiagnostic(data.mistakes || []);
    } catch (e) {
        console.error('Failed to load progress data:', e);
    }
});

function renderTopicMastery(topics) {
    const container = document.getElementById('topic-mastery-grid');
    if (!container) return;

    if (topics.length === 0) {
        container.innerHTML = '<div style="color:var(--text-muted);">No topic data recorded yet.</div>';
        return;
    }

    container.innerHTML = topics.map(t => {
        const accPct = Math.round(t.accuracy_rate * 100);
        let badgeClass = 'badge-info';
        if (t.mastery_status === 'mastered') badgeClass = 'badge-easy';
        if (t.mastery_status === 'weak') badgeClass = 'badge-hard';

        return `
            <div class="card" style="padding: 18px;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                    <div style="font-weight:700; font-size:14px;">${t.name}</div>
                    <span class="badge ${badgeClass}">${t.mastery_status}</span>
                </div>
                <div style="font-size:12px; color:var(--text-muted); margin-bottom:12px;">
                    ${t.description}
                </div>
                <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:6px;">
                    <span>Accuracy: <strong>${accPct}%</strong> (${t.success_count}/${t.total_attempts})</span>
                    <span>Hints: ${t.hints_requested}</span>
                </div>
                <div style="background:var(--bg-app); border-radius:999px; height:6px; overflow:hidden;">
                    <div style="background:linear-gradient(90deg, var(--accent-primary), var(--status-success)); width:${accPct}%; height:100%;"></div>
                </div>
                <div style="margin-top:12px; display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-size:11px; color:var(--text-dim);">
                        ${t.next_review_at ? `SRS Review: ${t.next_review_at.substring(0, 10)}` : 'Ready for practice'}
                    </span>
                    <a href="/workbench?topic=${t.topic_id}" class="btn btn-outline btn-sm">Practice</a>
                </div>
            </div>
        `;
    }).join('');
}

function renderMistakesDiagnostic(mistakes) {
    const container = document.getElementById('mistakes-diagnostic-list');
    if (!container) return;

    if (mistakes.length === 0) {
        container.innerHTML = `
            <div style="padding: 20px; text-align:center; color:var(--text-muted);">
                <i class="fa-solid fa-shield-halved fa-2x text-success" style="margin-bottom:8px;"></i>
                <div>Zero persistent error patterns logged. Keep maintaining clean relational logic!</div>
            </div>
        `;
        return;
    }

    container.innerHTML = mistakes.map(m => `
        <div style="padding: 14px 18px; background:var(--bg-surface-elevated); border:1px solid var(--border-subtle); border-left:4px solid var(--status-error); border-radius:var(--radius-sm); margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <span class="badge badge-hard">${m.mistake_category}</span>
                <span style="font-size:12px; color:var(--text-dim);">Repeated: ${m.occurrence_count}x</span>
            </div>
            <div style="font-weight:600; font-size:13.5px; color:#fff; margin-bottom:6px;">${m.mistake_title}</div>
            ${m.query_snippet ? `<pre style="background:var(--bg-app); padding:8px 12px; border-radius:4px; font-family:var(--font-mono); font-size:11.5px; color:var(--accent-cyan); overflow-x:auto;">${m.query_snippet}</pre>` : ''}
        </div>
    `).join('');
}
