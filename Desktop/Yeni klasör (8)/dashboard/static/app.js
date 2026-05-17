// GhostRecon — Dashboard WebSocket Client
(function() {
    'use strict';

    const WS_URL = `ws://${window.location.host}/ws`;
    let ws = null;
    let stepCount = 0;

    // DOM Elements
    const wsStatus = document.getElementById('ws-status');
    const wsLabel = document.getElementById('ws-label');
    const statSteps = document.getElementById('stat-steps');
    const statVulns = document.getElementById('stat-vulns');
    const statCreds = document.getElementById('stat-creds');
    const statServices = document.getElementById('stat-services');
    const currentPhase = document.getElementById('current-phase');
    const thoughtStream = document.getElementById('thought-stream');
    const findingsList = document.getElementById('findings-list');

    function connect() {
        ws = new WebSocket(WS_URL);

        ws.onopen = () => {
            wsStatus.className = 'status-dot online';
            wsLabel.textContent = 'Canlı bağlantı';
            clearEmptyStates();
        };

        ws.onclose = () => {
            wsStatus.className = 'status-dot offline';
            wsLabel.textContent = 'Bağlantı kəsildi — yenidən qoşulur...';
            setTimeout(connect, 3000);
        };

        ws.onerror = () => {
            wsStatus.className = 'status-dot offline';
            wsLabel.textContent = 'Xəta';
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                handleEvent(data);
            } catch (e) {
                console.error('Parse error:', e);
            }
        };
    }

    function handleEvent(event) {
        switch (event.event_type) {
            case 'step':
                handleStep(event.data);
                break;
            case 'phase_change':
                handlePhaseChange(event.data);
                break;
            case 'finding':
                handleFinding(event.data);
                break;
            case 'complete':
                handleComplete(event.data);
                break;
        }
    }

    function handleStep(data) {
        stepCount++;
        statSteps.textContent = stepCount;

        const entry = document.createElement('div');
        entry.className = 'thought-entry';
        entry.innerHTML = `
            <div class="step-num">Addım #${data.step || stepCount} — ${(data.phase || '').toUpperCase()} (${Math.round((data.confidence || 0) * 100)}% inam)</div>
            <div class="thought-text">${escapeHtml(data.thought || '')}</div>
            <span class="tool-badge">${escapeHtml(data.tool || '?')} → ${escapeHtml(data.target || '?')}</span>
        `;
        thoughtStream.prepend(entry);

        // Max 50 entry saxla
        while (thoughtStream.children.length > 50) {
            thoughtStream.removeChild(thoughtStream.lastChild);
        }
    }

    function handlePhaseChange(data) {
        currentPhase.textContent = (data.phase || 'unknown').toUpperCase();
    }

    function handleFinding(data) {
        const severity = data.severity || 'low';
        statVulns.textContent = parseInt(statVulns.textContent) + 1;

        const entry = document.createElement('div');
        entry.className = `finding-entry ${severity}`;
        entry.innerHTML = `
            <div class="finding-title">[${severity.toUpperCase()}] ${escapeHtml(data.title || 'Unknown')}</div>
            <div class="finding-detail">${escapeHtml(data.detail || '')}</div>
        `;
        findingsList.prepend(entry);
    }

    function handleComplete(data) {
        statSteps.textContent = data.total_steps || stepCount;
        statVulns.textContent = data.total_vulnerabilities || 0;
        statCreds.textContent = data.credentials_found || 0;
        statServices.textContent = data.total_services || 0;
        currentPhase.textContent = 'TAMAMLANDI ✓';
        currentPhase.style.background = 'rgba(34,197,94,0.15)';
        currentPhase.style.color = '#22c55e';
    }

    function clearEmptyStates() {
        document.querySelectorAll('.empty-state').forEach(el => el.style.display = 'none');
    }

    function escapeHtml(str) {
        const div = document.createElement('div');
        div.appendChild(document.createTextNode(str));
        return div.innerHTML;
    }

    // Başlat
    connect();

    // İlkin status yüklə
    fetch('/api/status')
        .then(r => r.json())
        .then(data => {
            if (data.total_services) statServices.textContent = data.total_services;
            if (data.total_vulnerabilities) statVulns.textContent = data.total_vulnerabilities;
            if (data.credentials_found) statCreds.textContent = data.credentials_found;
            if (data.total_steps) { statSteps.textContent = data.total_steps; stepCount = data.total_steps; }
        })
        .catch(() => {});
})();
