// --- Tab switching (upload vs paste) ---
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    tab.classList.add('active');
    document.querySelector(`.tab-panel[data-panel="${tab.dataset.tab}"]`).classList.add('active');
  });
});

// --- Dropzone ---
const dropzone = document.getElementById('dropzone');
const resumeFile = document.getElementById('resumeFile');
const dropzoneText = document.getElementById('dropzoneText');

['dragover', 'dragenter'].forEach(evt =>
  dropzone.addEventListener(evt, e => { e.preventDefault(); dropzone.classList.add('dragover'); })
);
['dragleave', 'drop'].forEach(evt =>
  dropzone.addEventListener(evt, e => { e.preventDefault(); dropzone.classList.remove('dragover'); })
);
dropzone.addEventListener('drop', e => {
  if (e.dataTransfer.files.length) {
    resumeFile.files = e.dataTransfer.files;
    updateDropzoneLabel();
  }
});
resumeFile.addEventListener('change', updateDropzoneLabel);

function updateDropzoneLabel() {
  if (resumeFile.files.length) {
    dropzoneText.textContent = resumeFile.files[0].name;
    dropzone.classList.add('filled');
  }
}

// --- Form submit ---
const form = document.getElementById('analyzeForm');
const scanBtn = document.getElementById('scanBtn');
const errorMsg = document.getElementById('errorMsg');
const resultsEl = document.getElementById('results');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  errorMsg.textContent = '';
  scanBtn.disabled = true;
  scanBtn.querySelector('.scan-btn__label').textContent = 'Scanning…';

  const formData = new FormData(form);

  try {
    const res = await fetch('/api/analyze', { method: 'POST', body: formData });
    const data = await res.json();

    if (!res.ok) {
      errorMsg.textContent = data.error || 'Something went wrong.';
      return;
    }
    renderResults(data);
    resultsEl.hidden = false;
    resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (err) {
    errorMsg.textContent = 'Could not reach the server. Is it still running?';
  } finally {
    scanBtn.disabled = false;
    scanBtn.querySelector('.scan-btn__label').textContent = 'Run diagnostic';
  }
});

function renderResults(data) {
  // Dial
  const circumference = 267; // matches the SVG arc path length approximation
  const pct = Math.max(0, Math.min(100, data.overall_score));
  const offset = circumference - (circumference * pct / 100);
  const dialFill = document.getElementById('dialFill');
  const dialColor = pct >= 70 ? 'var(--forest)' : pct >= 40 ? 'var(--signal)' : '#9A2B0A';
  dialFill.style.stroke = dialColor;
  requestAnimationFrame(() => { dialFill.style.strokeDashoffset = offset; });
  document.getElementById('dialScore').textContent = Math.round(pct);

  document.getElementById('legendMatch').textContent = data.match_score + '%';
  document.getElementById('legendCoverage').textContent = data.coverage_pct + '%';
  document.getElementById('legendAts').textContent = data.ats_score + '%';

  // Action plan
  const actionList = document.getElementById('actionPlan');
  actionList.innerHTML = '';
  data.action_plan.forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    actionList.appendChild(li);
  });

  // Skills markup
  const matchedEl = document.getElementById('matchedSkills');
  const missingEl = document.getElementById('missingSkills');
  matchedEl.innerHTML = '';
  missingEl.innerHTML = '';

  if (data.matched_skills.length === 0) {
    matchedEl.innerHTML = '<span class="panel__sub">No overlapping skills detected yet.</span>';
  } else {
    data.matched_skills.forEach(s => {
      const chip = document.createElement('span');
      chip.className = 'chip chip--match';
      chip.textContent = s;
      matchedEl.appendChild(chip);
    });
  }

  if (data.missing_skills.length === 0) {
    missingEl.innerHTML = '<span class="panel__sub">No obvious skill gaps — nice.</span>';
  } else {
    data.missing_skills.forEach(s => {
      const chip = document.createElement('span');
      chip.className = 'chip chip--missing';
      chip.textContent = s;
      missingEl.appendChild(chip);
    });
  }

  // ATS checklist
  const checklistEl = document.getElementById('atsChecklist');
  checklistEl.innerHTML = '';
  data.ats_checks.forEach(check => {
    const li = document.createElement('li');
    li.className = check.passed ? 'pass' : 'fail';
    const icon = check.passed
      ? '<svg class="check-icon" width="15" height="15" viewBox="0 0 15 15" fill="none"><circle cx="7.5" cy="7.5" r="7" stroke="#2F6F4E" stroke-width="1.3"/><path d="M4.5 7.5l2 2 4-4.5" stroke="#2F6F4E" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
      : '<svg class="check-icon" width="15" height="15" viewBox="0 0 15 15" fill="none"><circle cx="7.5" cy="7.5" r="7" stroke="#C1440E" stroke-width="1.3"/><path d="M5 5l5 5M10 5l-5 5" stroke="#C1440E" stroke-width="1.4" stroke-linecap="round"/></svg>';
    li.innerHTML = `${icon}<span><span class="label">${check.label}</span>${check.passed ? '' : `<span class="tip">${check.tip}</span>`}</span>`;
    checklistEl.appendChild(li);
  });
}
