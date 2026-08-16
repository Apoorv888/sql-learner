/**
 * AI Socratic Tutor Client Controller
 */

function appendTutorMessage(sender, htmlContent, tag = 'TUTOR') {
    const timeline = document.getElementById('tutor-timeline');
    if (!timeline) return;

    const bubble = document.createElement('div');
    bubble.className = `tutor-msg-bubble tutor-msg-${sender}`;

    if (sender === 'ai') {
        bubble.innerHTML = `
            <div class="msg-header"><i class="fa-solid fa-brain"></i> ${tag}</div>
            <div class="msg-body">${htmlContent}</div>
        `;
    } else {
        bubble.innerHTML = `<div class="msg-body">${htmlContent}</div>`;
    }

    timeline.appendChild(bubble);
    timeline.scrollTop = timeline.scrollHeight;
}

function updateHintDots(level) {
    const dots = document.querySelectorAll('.hint-dot');
    dots.forEach((dot, idx) => {
        dot.classList.toggle('active', idx < level);
    });
    const label = document.getElementById('hint-level-text');
    if (label) label.textContent = `Tier ${level} of 3`;
}

// 1. Request Progressive Hint
async function requestProgressiveHint() {
    const textarea = document.getElementById('sql-editor-input');
    const query = textarea ? textarea.value.trim() : '';

    appendTutorMessage('user', `💡 *Hint Tier ${currentHintLevel} Please*`);

    try {
        const res = await fetch('/api/tutor/hint', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                problem_id: currentProblemId,
                session_id: currentSessionId,
                query: query,
                requested_level: currentHintLevel
            })
        });
        const json = await res.json();
        if (json.success && json.data) {
            const data = json.data;
            const content = `
                <div style="font-weight:700; color:var(--accent-cyan); margin-bottom:4px;">Concept: ${data.concept}</div>
                <div>${data.message}</div>
                ${data.socratic_question ? `<div class="socratic-card"><i class="fa-solid fa-circle-question"></i> ${data.socratic_question}</div>` : ''}
            `;
            appendTutorMessage('ai', content, `HINT (TIER ${data.hint_level})`);
            
            // Advance hint level
            currentHintLevel = data.next_hint_level || (currentHintLevel + 1);
            updateHintDots(currentHintLevel);
        }
    } catch (e) {
        appendTutorMessage('ai', 'Error connecting to AI Tutor. Try again.');
    }
}

// 2. Explain Error in Hinglish
async function askAIToExplainError(errorMsg) {
    const textarea = document.getElementById('sql-editor-input');
    const query = textarea ? textarea.value.trim() : '';

    appendTutorMessage('user', `🔍 *Error explain karo please*`);

    try {
        const res = await fetch('/api/tutor/explain-error', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                problem_id: currentProblemId,
                query: query,
                error_message: errorMsg
            })
        });
        const json = await res.json();
        if (json.success && json.data) {
            const data = json.data;
            const content = `
                <div style="font-weight:700; color:var(--status-error); margin-bottom:4px;">Trap: ${data.error_category}</div>
                <div>${data.root_cause_hinglish}</div>
                <div style="margin-top:6px; font-size:12px; color:var(--text-muted);">${data.why_it_happens}</div>
                <div class="socratic-card"><i class="fa-solid fa-lightbulb"></i> ${data.guiding_question}</div>
            `;
            appendTutorMessage('ai', content, 'ERROR DIAGNOSTIC');
        }
    } catch (e) {
        appendTutorMessage('ai', 'Error analyzing query mistake.');
    }
}

// 3. Review Solved Query
async function askAIToReviewQuery() {
    const textarea = document.getElementById('sql-editor-input');
    const query = textarea ? textarea.value.trim() : '';

    appendTutorMessage('user', `📝 *Query execution review karo*`);

    try {
        const res = await fetch('/api/tutor/review-query', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                problem_id: currentProblemId,
                query: query
            })
        });
        const json = await res.json();
        if (json.success && json.data) {
            const data = json.data;
            const content = `
                <div style="font-weight:700; color:var(--status-success); margin-bottom:6px;">Relational Pipeline Flow:</div>
                <ol style="padding-left:18px; margin-bottom:8px; font-size:12px; color:var(--text-muted);">
                    ${data.execution_flow.map(step => `<li>${step}</li>`).join('')}
                </ol>
                <div class="socratic-card"><i class="fa-solid fa-graduation-cap"></i> <strong>Takeaway:</strong> ${data.learning_takeaway}</div>
            `;
            appendTutorMessage('ai', content, 'EXECUTION POST-MORTEM');
        }
    } catch (e) {
        appendTutorMessage('ai', 'Error generating execution review.');
    }
}
