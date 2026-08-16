/**
 * Session History & Summaries Controller
 */

document.addEventListener('DOMContentLoaded', async () => {
    try {
        const res = await fetch('/api/sessions/history');
        const json = await res.json();
        renderSessionHistory(json.data || []);
    } catch (e) {
        console.error('Failed to load session history:', e);
    }
});

function renderSessionHistory(sessions) {
    const container = document.getElementById('session-history-timeline');
    if (!container) return;

    if (sessions.length === 0) {
        container.innerHTML = `
            <div style="padding: 30px; text-align:center; color:var(--text-muted);">
                <i class="fa-solid fa-clock-rotate-left fa-2x" style="margin-bottom:10px;"></i>
                <div>No completed sessions logged yet. Start solving problems to build your timeline!</div>
            </div>
        `;
        return;
    }

    container.innerHTML = sessions.map((s, idx) => {
        const summary = s.summary || {};
        const topics = summary.topics_practiced || ['General SQL'];
        const mastered = summary.concepts_mastered || ['Initial Practice'];
        const traps = summary.active_traps_logged || [];

        return `
            <div class="card" style="margin-bottom: 16px; padding: 20px; border-left: 4px solid var(--accent-primary);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span style="font-weight:800; font-size:15px; color:#fff;">Session #${sessions.length - idx}</span>
                        <span class="badge ${s.status === 'active' ? 'badge-info' : 'badge-easy'}">${s.status}</span>
                    </div>
                    <span style="font-size:12px; color:var(--text-dim);">
                        Started: ${s.started_at ? s.started_at.substring(0, 16).replace('T', ' ') : 'Recently'}
                    </span>
                </div>

                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:12px; margin-bottom:12px; font-size:13px;">
                    <div>
                        <div style="color:var(--text-dim); font-size:11px; text-transform:uppercase;">Topics Covered:</div>
                        <div style="font-weight:600; color:var(--text-main); margin-top:2px;">
                            ${topics.join(', ')}
                        </div>
                    </div>
                    <div>
                        <div style="color:var(--text-dim); font-size:11px; text-transform:uppercase;">Concepts Mastered:</div>
                        <div style="font-weight:600; color:var(--status-success); margin-top:2px;">
                            ${mastered.join(', ')}
                        </div>
                    </div>
                </div>

                ${traps.length > 0 ? `
                    <div style="background:var(--bg-app); padding:10px 14px; border-radius:var(--radius-sm); font-size:12px; color:var(--status-warning);">
                        <i class="fa-solid fa-triangle-exclamation"></i> <strong>Traps to review:</strong> ${traps.join('; ')}
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
}
