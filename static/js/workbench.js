/**
 * Interactive SQL Workbench & IDE Controller
 */

let currentProblemId = null;
let currentProblemData = null;
let currentSessionId = null;
let currentHintLevel = 1;
let autoSaveTimer = null;

// Initialize Workbench on load
document.addEventListener('DOMContentLoaded', async () => {
    // 1. Check problem ID from URL path or query param
    const pathParts = window.location.pathname.split('/');
    if (pathParts.length > 2 && pathParts[2]) {
        currentProblemId = pathParts[2];
    } else {
        const urlParams = new URLSearchParams(window.location.search);
        currentProblemId = urlParams.get('problem') || 'prob_001_high_earners';
    }

    // 2. Start / Resume Session
    await initSession();

    // 3. Load Problem Details
    await loadProblem(currentProblemId);

    // 4. Setup Event Listeners & Keyboard Shortcuts
    setupEditorKeyboardShortcuts();
});

async function initSession() {
    try {
        const res = await fetch('/api/sessions/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ problem_id: currentProblemId })
        });
        const json = await res.json();
        if (json.success && json.data) {
            currentSessionId = json.data.id;
        }
    } catch (e) {
        console.error('Failed to init session:', e);
    }
}

async function loadProblem(problemId) {
    try {
        const res = await fetch(`/api/problems/${problemId}`);
        if (!res.ok) {
            showToast('Problem not found', 'error');
            return;
        }
        const json = await res.json();
        currentProblemData = json.data;
        currentProblemId = currentProblemData.id;

        // Render UI
        renderProblemDetails(currentProblemData);
        renderSchemaExplorer(currentProblemData.schema_preview || {});
        
        // Connect Next/Prev buttons in header
        const prevBtn = document.getElementById('btn-prev-problem');
        const nextBtn = document.getElementById('btn-header-next-problem');
        if (prevBtn) {
            if (currentProblemData.prev_problem) {
                prevBtn.style.display = 'inline-block';
                prevBtn.title = `Previous: ${currentProblemData.prev_problem.title}`;
                prevBtn.onclick = () => { window.location.href = `/workbench/${currentProblemData.prev_problem.id}`; };
            } else {
                prevBtn.style.display = 'none';
            }
        }
        if (nextBtn) {
            if (currentProblemData.next_problem) {
                nextBtn.style.display = 'inline-block';
                nextBtn.title = `Next: ${currentProblemData.next_problem.title}`;
                nextBtn.onclick = () => { window.location.href = `/workbench/${currentProblemData.next_problem.id}`; };
            } else {
                nextBtn.style.display = 'none';
            }
        }

        // Reset hint tracker
        currentHintLevel = 1;
        updateHintDots(1);

        // Populate Problem Select Dropdown
        await populateProblemSelector();

    } catch (e) {
        console.error('Error loading problem:', e);
        showToast('Error loading problem details', 'error');
    }
}

async function populateProblemSelector() {
    try {
        const res = await fetch('/api/problems');
        const json = await res.json();
        const selector = document.getElementById('problem-selector-dropdown');
        if (!selector || !json.data) return;

        selector.innerHTML = json.data.map(p => `
            <option value="${p.id}" ${p.id === currentProblemId ? 'selected' : ''}>
                ${p.title} (${p.difficulty})
            </option>
        `).join('');

        selector.onchange = (e) => {
            window.location.href = `/workbench/${e.target.value}`;
        };
    } catch (e) {
        console.debug('Selector populate error:', e);
    }
}

function renderProblemDetails(prob) {
    document.getElementById('wb-problem-title').textContent = prob.title;
    
    const diffBadge = document.getElementById('wb-difficulty-badge');
    diffBadge.textContent = prob.difficulty;
    diffBadge.className = `badge badge-${prob.difficulty.toLowerCase()}`;

    const topicBadge = document.getElementById('wb-topic-badge');
    topicBadge.textContent = prob.topic_name || 'SQL';

    document.getElementById('wb-learning-objective').textContent = prob.learning_objective;
    
    // Markdown-like render for description
    const descEl = document.getElementById('wb-problem-description');
    descEl.innerHTML = prob.description.replace(/\n\n/g, '<br><br>').replace(/`([^`]+)`/g, '<code>$1</code>');
}

function renderSchemaExplorer(schema) {
    const container = document.getElementById('wb-schema-tables-container');
    if (!container) return;

    if (!schema || Object.keys(schema).length === 0) {
        container.innerHTML = '<div style="color:var(--text-dim); padding:8px;">No schema details available.</div>';
        return;
    }

    container.innerHTML = Object.entries(schema).map(([tableName, data]) => `
        <div class="schema-table-item">
            <div class="table-name-badge"><i class="fa-solid fa-table"></i> ${tableName}</div>
            <div class="columns-tag-list">
                ${data.columns.map(c => `<span class="col-tag" title="Type: ${c.type}">${c.name}</span>`).join('')}
            </div>
        </div>
    `).join('');
}

function setupEditorKeyboardShortcuts() {
    const textarea = document.getElementById('sql-editor-input');
    if (!textarea) return;

    textarea.addEventListener('keydown', (e) => {
        // Tab key indentation
        if (e.key === 'Tab') {
            e.preventDefault();
            const start = textarea.selectionStart;
            const end = textarea.selectionEnd;
            textarea.value = textarea.value.substring(0, start) + '  ' + textarea.value.substring(end);
            textarea.selectionStart = textarea.selectionEnd = start + 2;
        }

        // Ctrl + Shift + Enter -> Submit
        if (e.ctrlKey && e.shiftKey && e.key === 'Enter') {
            e.preventDefault();
            submitSQL();
        }
        // Ctrl + Enter -> Run Playground
        else if (e.ctrlKey && e.key === 'Enter') {
            e.preventDefault();
            runSQL();
        }
    });

    // Auto-save draft every 5 seconds
    textarea.addEventListener('input', () => {
        clearTimeout(autoSaveTimer);
        autoSaveTimer = setTimeout(() => {
            saveDraftSQL(textarea.value);
        }, 3000);
    });
}

async function saveDraftSQL(query) {
    if (!currentSessionId) return;
    try {
        await fetch('/api/sessions/event', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: currentSessionId,
                event_type: 'DRAFT_SAVE',
                problem_id: currentProblemId,
                payload: { query }
            })
        });
    } catch (e) {
        console.debug('Draft auto-save error:', e);
    }
}

// 1. Run Query in Playground Mode
async function runSQL() {
    const textarea = document.getElementById('sql-editor-input');
    const query = textarea ? textarea.value.trim() : '';

    if (!query) {
        showToast('Please enter a SQL query first', 'error');
        return;
    }

    const runBtn = document.getElementById('btn-run-sql');
    runBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Running...';
    runBtn.disabled = true;

    try {
        const res = await fetch('/api/sql/execute', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                problem_id: currentProblemId,
                query: query
            })
        });
        const json = await res.json();
        renderExecutionResults(json.data);

        // Switch to Output Tab
        switchResultsTab('output');
    } catch (e) {
        showToast('Execution error', 'error');
    } finally {
        runBtn.innerHTML = '<i class="fa-solid fa-play"></i> Run';
        runBtn.disabled = false;
    }
}

// 2. Submit Query for Deterministic Grading
async function submitSQL() {
    const textarea = document.getElementById('sql-editor-input');
    const query = textarea ? textarea.value.trim() : '';

    if (!query) {
        showToast('Please enter a SQL query first', 'error');
        return;
    }

    const submitBtn = document.getElementById('btn-submit-sql');
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Evaluating...';
    submitBtn.disabled = true;

    try {
        const res = await fetch('/api/sql/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                problem_id: currentProblemId,
                session_id: currentSessionId,
                query: query
            })
        });
        const json = await res.json();
        
        if (json.success && json.data) {
            renderSubmissionOutcome(json.data);
            refreshHeaderStats();
        } else {
            showToast('Evaluation failed', 'error');
        }
    } catch (e) {
        showToast('Submission request failed', 'error');
    } finally {
        submitBtn.innerHTML = '<i class="fa-solid fa-check-double"></i> Submit';
        submitBtn.disabled = false;
    }
}

function renderExecutionResults(res) {
    const container = document.getElementById('results-output-panel');
    if (!container) return;

    if (!res.success) {
        container.innerHTML = `
            <div class="status-callout failed">
                <div><i class="fa-solid fa-triangle-exclamation"></i> ${res.error_code || 'SQL Error'}</div>
            </div>
            <div class="diff-box" style="color: var(--status-error); white-space: pre-wrap;">${res.error_message}</div>
            <button class="btn btn-outline btn-sm" style="margin-top: 10px;" onclick="askAIToExplainError('${res.error_message.replace(/'/g, "\\'")}')">
                <i class="fa-solid fa-brain"></i> Ask AI Tutor to Explain Error
            </button>
        `;
        return;
    }

    if (res.rows.length === 0) {
        container.innerHTML = `
            <div style="color:var(--text-muted); padding: 12px;">
                <i class="fa-solid fa-circle-info"></i> Query executed successfully in ${res.execution_time_ms} ms. Returned 0 rows.
            </div>
        `;
        return;
    }

    // Render Table
    let tableHtml = `
        <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:12px; color:var(--text-dim);">
            <span>Returned ${res.row_count} row(s)</span>
            <span><i class="fa-solid fa-bolt"></i> ${res.execution_time_ms} ms</span>
        </div>
        <div class="data-table-container">
            <table class="data-table">
                <thead>
                    <tr>${res.columns.map(c => `<th>${c}</th>`).join('')}</tr>
                </thead>
                <tbody>
                    ${res.rows.map(row => `
                        <tr>${row.map(cell => `<td>${cell !== null ? cell : '<span style="color:var(--text-dim);">NULL</span>'}</td>`).join('')}</tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;

    container.innerHTML = tableHtml;
}

function renderSubmissionOutcome(data) {
    const evalData = data.evaluation;
    const isPassed = data.passed;

    const diffPanel = document.getElementById('results-diff-panel');
    if (!diffPanel) return;

    if (isPassed) {
        showToast('Solution Accepted! Excellent reasoning.', 'success');
        const nextProb = data.next_problem || (currentProblemData && currentProblemData.next_problem);

        diffPanel.innerHTML = `
            <div class="status-callout passed">
                <div><i class="fa-solid fa-circle-check"></i> Accepted — Deterministic Verification Passed</div>
                <span>${evalData.actual_rows_count} Rows Matched</span>
            </div>
            <p style="font-size:13px; color:var(--text-muted); margin-bottom:14px;">
                ${evalData.diff_summary}
            </p>
            <div style="display:flex; gap:10px; flex-wrap:wrap; align-items:center;">
                ${nextProb ? `
                    <a href="/workbench/${nextProb.id}" class="btn btn-primary btn-sm" id="btn-next-question" style="font-weight:700; background:linear-gradient(135deg, #10b981, #059669); border-color:#059669;">
                        <i class="fa-solid fa-arrow-right"></i> Next Question: ${nextProb.title} ➔
                    </a>
                ` : `
                    <a href="/" class="btn btn-primary btn-sm">
                        <i class="fa-solid fa-trophy"></i> All Problems Completed! View Dashboard
                    </a>
                `}
                <button class="btn btn-outline btn-sm" onclick="askAIToReviewQuery()">
                    <i class="fa-solid fa-code-compare"></i> Review Execution Pipeline with AI
                </button>
            </div>
        `;
        // Also add congratulations in tutor chat with link to next problem
        const nextActionTutor = nextProb 
            ? `<br><br>👉 <strong>Agle question ke liye taiyar hain?</strong><br><a href="/workbench/${nextProb.id}" style="display:inline-block; margin-top:8px; padding:6px 14px; background:#10b981; color:#fff; border-radius:4px; text-decoration:none; font-weight:700; font-size:12px;"><i class="fa-solid fa-circle-arrow-right"></i> Next Question: ${nextProb.title}</a>`
            : `<br><br>🏆 <strong>Badhaai ho!</strong> Aapne saare problems successfully solve kar liye!`;

        appendTutorMessage('ai', `🎉 **Shabash! Query Accepted!**<br>Aapne successfully problem solve kar liya.${nextActionTutor}`);
    } else {
        showToast('Wrong Answer. Inspect diff below.', 'error');
        diffPanel.innerHTML = `
            <div class="status-callout failed">
                <div><i class="fa-solid fa-circle-xmark"></i> Rejected — Output Mismatch</div>
                <span>${evalData.actual_rows_count} Actual / ${evalData.expected_rows_count} Expected</span>
            </div>
            <div class="diff-box">
                <div style="font-weight:700; color:#fff; margin-bottom:4px;">Diff Diagnostic:</div>
                ${evalData.diff_summary}
            </div>
            <div style="display:flex; gap:8px; margin-top:12px;">
                <button class="btn btn-outline btn-sm" onclick="requestProgressiveHint()">
                    <i class="fa-solid fa-lightbulb"></i> Request Socratic Hint
                </button>
            </div>
        `;
    }

    switchResultsTab('diff');
}

function switchResultsTab(tabName) {
    document.querySelectorAll('.result-tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    document.getElementById('results-output-panel').style.display = tabName === 'output' ? 'block' : 'none';
    document.getElementById('results-diff-panel').style.display = tabName === 'diff' ? 'block' : 'none';
}

function resetEditor() {
    const textarea = document.getElementById('sql-editor-input');
    if (textarea) textarea.value = '';
    showToast('Editor cleared', 'info');
}
