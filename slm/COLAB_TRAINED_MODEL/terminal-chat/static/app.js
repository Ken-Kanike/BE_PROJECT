/**
 * 🚆 IRCTC-Query SLM — Enterprise Operations Console Controller
 * Real-time SSE execution telemetry & formal operation card rendering
 */

document.addEventListener('DOMContentLoaded', () => {
  const chatForm = document.getElementById('chatForm');
  const userInput = document.getElementById('userInput');
  const sendBtn = document.getElementById('sendBtn');
  const chatArea = document.getElementById('chatArea');
  const messagesList = document.getElementById('messagesList');
  const welcomeCard = document.getElementById('welcomeCard');
  const quickChips = document.getElementById('quickChips');
  const clearChatBtn = document.getElementById('clearChatBtn');
  const toggleInspectorBtn = document.getElementById('toggleInspectorBtn');
  const dashboardLayout = document.getElementById('dashboardLayout');
  const connectionBadge = document.getElementById('connectionBadge');
  const connectionText = document.getElementById('connectionText');

  // Inspector Elements
  const copyJsonBtn = document.getElementById('copyJsonBtn');
  const copyText = document.getElementById('copyText');
  const teleTool = document.getElementById('teleTool');
  const teleInfTime = document.getElementById('teleInfTime');
  const teleTotalTime = document.getElementById('teleTotalTime');
  const teleDevice = document.getElementById('teleDevice');
  const codeToolCall = document.getElementById('codeToolCall');
  const codeRailApi = document.getElementById('codeRailApi');
  const codeRawOutput = document.getElementById('codeRawOutput');
  const tabBtns = document.querySelectorAll('.tab-button');

  let currentRawJson = "";
  let isGenerating = false;
  let queryCounter = 0;

  // Toggle Inspector Pane
  toggleInspectorBtn.addEventListener('click', () => {
    dashboardLayout.classList.toggle('inspector-collapsed');
  });

  // Tab Switching
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tabBtns.forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(c => c.classList.remove('active'));
      btn.classList.add('active');
      const targetId = btn.getAttribute('data-tab');
      const targetEl = document.getElementById(targetId);
      if (targetEl) targetEl.classList.add('active');
    });
  });

  // Quick Chips
  quickChips.addEventListener('click', (e) => {
    const chip = e.target.closest('.preset-btn');
    if (!chip || isGenerating) return;
    const query = chip.getAttribute('data-query');
    if (query) {
      userInput.value = query;
      submitQuery(query);
    }
  });

  // Clear Session
  clearChatBtn.addEventListener('click', () => {
    messagesList.innerHTML = '';
    welcomeCard.style.display = 'block';
    messagesList.appendChild(welcomeCard);
    queryCounter = 0;
  });

  // Copy JSON
  copyJsonBtn.addEventListener('click', () => {
    if (!currentRawJson) return;
    navigator.clipboard.writeText(currentRawJson).then(() => {
      copyText.textContent = "Copied!";
      setTimeout(() => { copyText.textContent = "Copy Payload"; }, 2000);
    });
  });

  // Form Submit
  chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const query = userInput.value.trim();
    if (!query || isGenerating) return;
    submitQuery(query);
  });

  function setStatus(isBusy, text) {
    if (isBusy) {
      connectionBadge.className = "connection-status busy";
      connectionText.textContent = text || "Processing...";
      sendBtn.disabled = true;
      isGenerating = true;
    } else {
      connectionBadge.className = "connection-status ready";
      connectionText.textContent = "Engine Ready";
      sendBtn.disabled = false;
      isGenerating = false;
    }
  }

  function createOperationCard(queryText) {
    welcomeCard.style.display = 'none';
    queryCounter++;
    const cardId = 'op_' + Date.now();
    const now = new Date().toLocaleTimeString();

    const card = document.createElement('div');
    card.className = 'operation-card';
    card.id = cardId;

    card.innerHTML = `
      <!-- Operation Card Header -->
      <div class="op-header">
        <div class="op-meta-left">
          <span class="op-tag">OP #${String(queryCounter).padStart(2, '0')}</span>
          <span class="op-session-name">IRCTC NLU Session</span>
        </div>
        <div class="op-timestamp">${now} · <span id="${cardId}_timer">0.0s</span></div>
      </div>

      <!-- User Query Box -->
      <div class="op-query-body">
        <div class="op-query-label">Input Query</div>
        <div class="op-query-text">${escapeHtml(queryText)}</div>
      </div>

      <!-- Real-Time Pipeline Stepper Row -->
      <div class="pipeline-section">
        <div class="pipeline-section-header">
          <span>Execution Pipeline States</span>
          <span id="${cardId}_statusChip" style="color: var(--color-brand); font-weight: 700;">IN PROGRESS</span>
        </div>
        <div class="stepper-row">
          <div class="step-node running" id="${cardId}_step1">
            <div class="step-icon">1</div>
            <div class="step-info">
              <span class="step-num-title">SLM Inference</span>
              <span class="step-status-caption" id="${cardId}_step1_desc">Forward pass...</span>
            </div>
          </div>
          <div class="step-node pending" id="${cardId}_step2">
            <div class="step-icon">2</div>
            <div class="step-info">
              <span class="step-num-title">Tool Extraction</span>
              <span class="step-status-caption" id="${cardId}_step2_desc">Awaiting tokens</span>
            </div>
          </div>
          <div class="step-node pending" id="${cardId}_step3">
            <div class="step-icon">3</div>
            <div class="step-info">
              <span class="step-num-title">Railway API</span>
              <span class="step-status-caption" id="${cardId}_step3_desc">Pending tool</span>
            </div>
          </div>
          <div class="step-node pending" id="${cardId}_step4">
            <div class="step-icon">4</div>
            <div class="step-info">
              <span class="step-num-title">NLG Synthesis</span>
              <span class="step-status-caption" id="${cardId}_step4_desc">Pending result</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Structured Response Section -->
      <div class="op-result-box" id="${cardId}_resultBox" style="display: none;">
        <div class="result-badge-row">
          <span class="resolved-pill">✓ Resolution Complete</span>
        </div>
        <div class="response-content" id="${cardId}_nlpContent">
          Synthesizing response...
        </div>
      </div>
    `;

    messagesList.appendChild(card);
    scrollToBottom();
    return cardId;
  }

  function updateStepState(cardId, stepNum, status, detail) {
    const stepEl = document.getElementById(`${cardId}_step${stepNum}`);
    if (!stepEl) return;

    stepEl.className = `step-node ${status}`;
    const icon = stepEl.querySelector('.step-icon');
    const desc = document.getElementById(`${cardId}_step${stepNum}_desc`);

    if (status === 'running') {
      icon.textContent = '⏳';
    } else if (status === 'done') {
      icon.textContent = '✓';
    } else if (status === 'error') {
      icon.textContent = '✗';
    }

    if (detail && desc) {
      desc.textContent = detail;
    }
  }

  async function submitQuery(query) {
    const cardId = createOperationCard(query);
    userInput.value = '';
    setStatus(true, "Processing query...");

    const startTime = Date.now();
    const timerInterval = setInterval(() => {
      const timerEl = document.getElementById(`${cardId}_timer`);
      if (timerEl) {
        timerEl.textContent = ((Date.now() - startTime) / 1000).toFixed(1) + 's';
      }
    }, 100);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query })
      });

      if (!response.ok) {
        throw new Error(`Server returned HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.replace('data: ', '').trim();
            if (!dataStr) continue;
            try {
              const event = JSON.parse(dataStr);
              handlePipelineEvent(cardId, event);
            } catch (err) {
              console.error('Error parsing SSE event:', err);
            }
          }
        }
      }

    } catch (err) {
      console.error(err);
      updateStepState(cardId, 1, 'error', 'Error: ' + err.message);
      const resultBox = document.getElementById(`${cardId}_resultBox`);
      const nlpContent = document.getElementById(`${cardId}_nlpContent`);
      if (resultBox && nlpContent) {
        resultBox.style.display = 'block';
        nlpContent.innerHTML = `<span style="color: #dc2626; font-weight: 600;">Execution Error: ${escapeHtml(err.message)}</span>`;
      }
    } finally {
      clearInterval(timerInterval);
      setStatus(false);
      const statusChip = document.getElementById(`${cardId}_statusChip`);
      if (statusChip) {
        statusChip.textContent = "COMPLETED";
        statusChip.style.color = "var(--color-success)";
      }
      scrollToBottom();
    }
  }

  function handlePipelineEvent(cardId, event) {
    if (event.type === 'step') {
      updateStepState(cardId, event.step, event.status, event.detail);

      if (event.step === 2 && event.status === 'done') {
        if (event.tool_call) {
          currentRawJson = JSON.stringify(event.tool_call, null, 2);
          codeToolCall.textContent = currentRawJson;
          teleTool.textContent = event.tool_call.tool || "get_running_status";
        } else {
          codeToolCall.textContent = event.raw_output || "// No structured tool call emitted";
          teleTool.textContent = "Direct NLP";
        }
        if (event.raw_output) {
          codeRawOutput.textContent = event.raw_output;
        }
      }

      if (event.step === 3 && event.status === 'done' && event.tool_result) {
        codeRailApi.textContent = JSON.stringify(event.tool_result, null, 2);
      }
    }

    if (event.type === 'final') {
      if (event.telemetry) {
        teleInfTime.textContent = event.telemetry.inference_ms + ' ms';
        teleTotalTime.textContent = event.telemetry.total_ms + ' ms';
        teleDevice.textContent = event.telemetry.device;
        teleTool.textContent = event.telemetry.tool_detected;
      }

      const resultBox = document.getElementById(`${cardId}_resultBox`);
      const nlpContent = document.getElementById(`${cardId}_nlpContent`);
      if (resultBox && nlpContent) {
        resultBox.style.display = 'block';
        nlpContent.innerHTML = formatMarkdown(event.nlp_response || event.raw_slm_output);
      }
      scrollToBottom();
    }
  }

  function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function formatMarkdown(text) {
    if (!text) return '';
    let html = escapeHtml(text);
    // Bold: **text**
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Bullet lists: • text or - text
    html = html.replace(/\n•\s*(.*?)/g, '<br>• $1');
    html = html.replace(/\n-\s*(.*?)/g, '<br>• $1');
    // Links: [text](url)
    html = html.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    // Line breaks
    html = html.replace(/\n\n/g, '<br><br>');
    html = html.replace(/\n/g, '<br>');
    return html;
  }
});
