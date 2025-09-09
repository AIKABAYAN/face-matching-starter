const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const btnStart = document.getElementById('btnStart');
const btnCapture = document.getElementById('btnCapture');
const grid = document.getElementById('grid');
const progress = document.getElementById('progress');

let currentQueryId = null;
let pollHandle = null;

btnStart.onclick = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = stream;
  } catch (e) {
    alert('Camera access failed: ' + e.message);
  }
};

btnCapture.onclick = async () => {
  const threshold = parseFloat(document.getElementById('threshold').value || '0.6');
  const maxMatches = parseInt(document.getElementById('maxMatches').value || '10', 10);

  canvas.width = video.videoWidth; canvas.height = video.videoHeight;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0);
  const dataUrl = canvas.toDataURL('image/jpeg', 0.92);

  const res = await fetch('/match', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image: dataUrl, confidence_threshold: threshold, max_matches: maxMatches })
  });
  const json = await res.json();
  if (!res.ok || json.success === false) {
    alert(json.error || ('Match failed (status ' + res.status + ')'));
    return;
  }
  currentQueryId = json.query_id;
  renderMatches(json.matches);
  startPolling();
};

function renderMatches(matches) {
  grid.innerHTML = matches.map(m => `
    <div class="card">
      <img src="/thumbnails/${m.match_id}.jpg" alt="thumb" />
      <div class="meta">
        <div><strong>${(m.confidence * 100).toFixed(1)}%</strong></div>
        <div>${m.filename}</div>
        <button onclick="viewDetails('${m.match_id}')">View</button>
      </div>
    </div>`).join('');
}

window.viewDetails = async (matchId) => {
  const r = await fetch(`/results/${currentQueryId}`);
  if (!r.ok) return;
  const j = await r.json();
  const found = j.matches.find(x => x.thumbnail_url.includes(matchId));
  if (found) {
    window.open(found.full_image_url, '_blank');
  }
};

function startPolling() {
  if (pollHandle) clearInterval(pollHandle);
  pollHandle = setInterval(async () => {
    if (!currentQueryId) return;
    const r = await fetch(`/progress/${currentQueryId}`);
    if (!r.ok) return;
    const j = await r.json();
    progress.textContent = `Processed ${j.progress.current_file}/${j.progress.total_files} • ${j.progress.percentage}% • ${j.progress.processing_rate} • ETA ${j.progress.estimated_remaining}`;
    if (j.status === 'completed') clearInterval(pollHandle);
  }, 1000);
}
