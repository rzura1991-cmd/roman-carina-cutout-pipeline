const canvas = document.getElementById("cutoutCanvas");
const ctx = canvas.getContext("2d");
const statusEl = document.getElementById("status");
const detailsEl = document.getElementById("details");
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

const COLORS = {
  embedded_protostar: "#ff00ff",
  candidate_galaxy: "#00e676",
  point_star: "#00e5ff",
};

let catalog = [];
let scale = 2;
let loadedImg = null;
let selectedId = null;

async function playSonification(mag213) {
  if (audioCtx.state === "suspended") await audioCtx.resume();
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  const mag = Number.isFinite(mag213) ? Math.min(Math.max(mag213, 15), 26) : 24;
  osc.frequency.value = 880 - ((mag - 15) / 11) * 660;
  osc.type = "triangle";
  gain.gain.setValueAtTime(0.25, audioCtx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.35);
  osc.connect(gain).connect(audioCtx.destination);
  osc.start();
  osc.stop(audioCtx.currentTime + 0.35);
}

function drawOverlay() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (loadedImg) ctx.drawImage(loadedImg, 0, 0, canvas.width, canvas.height);

  catalog.forEach((src) => {
    const cx = src.x_px * scale;
    const cy = canvas.height - src.y_px * scale;
    const r = Math.max((src.kron_radius_px || 4) * scale, 7);
    const isSelected = src.id === selectedId;

    ctx.strokeStyle = isSelected ? "#facc15" : (COLORS[src.classification] || "#ffffff");
    ctx.lineWidth = isSelected ? 3 : 1.75;
    ctx.beginPath();
    ctx.arc(cx, cy, isSelected ? r + 4 : r, 0, Math.PI * 2);
    ctx.stroke();

    if (isSelected) {
      // Draw subtle reticle ticks + #ID tag so the selected star stands out immediately
      ctx.beginPath();
      ctx.moveTo(cx - r - 9, cy); ctx.lineTo(cx - r - 3, cy);
      ctx.moveTo(cx + r + 3, cy); ctx.lineTo(cx + r + 9, cy);
      ctx.moveTo(cx, cy - r - 9); ctx.lineTo(cx, cy - r - 3);
      ctx.moveTo(cx, cy + r + 3); ctx.lineTo(cx, cy + r + 9);
      ctx.stroke();

      ctx.fillStyle = "#facc15";
      ctx.font = "bold 12px system-ui, sans-serif";
      ctx.fillText(`#${src.id}`, Math.min(cx + r + 8, canvas.width - 32), Math.max(cy - r - 4, 14));
    }
  });
}

async function init() {
  const res = await fetch("sources.json");
  const data = await res.json();
  catalog = data.sources;
  scale = canvas.width / (data.cutout_size_px || 200);
  statusEl.textContent = `Loaded ${catalog.length} sources (click any circle)`;
  drawOverlay();

  const img = new Image();
  img.src = "cutout_f213.png";
  img.onload = () => {
    loadedImg = img;
    statusEl.textContent = `Loaded ${catalog.length} sources • Background: Roman WFI F213`;
    drawOverlay();
  };

}

canvas.addEventListener("click", (e) => {
  const hit = catalog.find((src) => {
    const dx = e.offsetX - src.x_px * scale;
    const dy = e.offsetY - (canvas.height - src.y_px * scale);
    return Math.hypot(dx, dy) <= Math.max((src.kron_radius_px || 4) * scale, 10);
  });
  if (!hit) return;
  selectedId = hit.id;
  drawOverlay();
  playSonification(hit.f213_ab_mag);
  detailsEl.textContent = JSON.stringify(hit, null, 2);
});

init();
