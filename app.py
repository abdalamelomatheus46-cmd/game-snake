import streamlit as st

st.set_page_config(page_title="Pac-Man Doodle", page_icon="🟡", layout="wide")
st.title("🟡 Pac-Man Doodle")
st.markdown("**Controlos:** Setas (`↑ ↓ ← →`) ou `WASD` para mover | `M` para som | `R` para reiniciar.")

HTML = """<!DOCTYPE html>
<html>
<body style="margin:0;background:#000;color:#fff;font-family:monospace;display:flex;flex-direction:column;align-items:center;padding:6px">
<canvas id="c" width="820" height="410" tabindex="0" style="background:#000;max-width:100%;height:auto;outline:none"></canvas>
<button onclick="reset()" style="margin-top:8px;background:#1e293b;color:#fff;border:1px solid #475569;padding:6px 14px;border-radius:5px;cursor:pointer;font-weight:700">Reiniciar (R)</button>
<script>
const c = document.getElementById("c"), x = c.getContext("2d");
const T = 20, COLS = 41, ROWS = 14, OX = 0, OY = 66, TICK = 150;

// # = azul | G = G azul | R = o vermelho | Y = o amarelo | B = g azul | H = porta rosa | L = l verde | E = e vermelho
const MAP = [
  "#########################################",
  "#o.....................................o#",
  "#.###..GGGGGGG..RRRRRR..YYYYYY..BBBBBBB.#",
  "#.#....G        R    R  Y    Y  B  HH B.#",
  "#.#....G  GGGG  R    R  Y    Y  B     B.#",
  "#.#....G  G  G  R    R  Y    Y  B     B.#",
  "#.#....GGGGGGG..RRRRRR..YYYYYY..BBBBBBB.#",
  "  #...................................#  ",
  "#.#..#####..#####..######..#####..#####.#",
  "#.#..#   #..#   #..#    #..#   #..#   #.#",
  "#o...#####..#####..######..#####..#####o#",
  "#.########..#######..########..########.#",
  "#.......................................#",
  "#########################################"
];

// Coluna visual das letras L (verde) e E (vermelho) desenhadas com traçado estilo Google
const COL = {
  "#": "#1d4ed8",
  "G": "#2563eb",
  "R": "#ef4444",
  "Y": "#facc15",
  "B": "#2563eb",
  "L": "#22c55e",
  "E": "#ef4444"
};

const isW = ch => Boolean(COL[ch]);
const wrap = v => (v + COLS) % COLS;

let grid, pts, lives, over, scared, muted = false, pac, ghosts, dir, ndir, lastT = 0, raf, ac = null;

function beep(f, d) {
  if (muted) return;
  if (!ac && window.AudioContext) ac = new AudioContext();
  if (!ac) return;
  const o = ac.createOscillator(), gn = ac.createGain();
  o.frequency.value = f; gn.gain.value = 0.02;
  o.connect(gn); gn.connect(ac.destination);
  o.start(); o.stop(ac.currentTime + d);
}

function canMove(cx, cy, ghost = false) {
  if (cy < 0 || cy >= ROWS) return false;
  const ch = grid[cy][wrap(cx)];
  if (isW(ch)) return false;
  if (ch === "H" && !ghost) return false;
  return true;
}

function dotsLeft() {
  let n = 0;
  for (let r = 0; r < ROWS; r++)
    for (let col = 0; col < COLS; col++)
      if (grid[r][col] === "." || grid[r][col] === "o") n++;
  return n;
}

function resetPos() {
  pac = { x: 20, y: 12, px: 20, py: 12 };
  dir = { x: -1, y: 0 };
  ndir = { x: -1, y: 0 };
  ghosts = [
    { x: 24, y: 2, px: 24, py: 2, dx: -1, dy: 0, c: "#ef4444" },
    { x: 10, y: 2, px: 10, py: 2, dx: 1, dy: 0, c: "#f9a8d4" },
    { x: 18, y: 5, px: 18, py: 5, dx: 1, dy: 0, c: "#67e8f9" },
    { x: 25, y: 4, px: 25, py: 4, dx: 0, dy: -1, c: "#fbbf24" }
  ];
  scared = 0;
}

function reset() {
  grid = MAP.map(r => r.split(""));
  pts = 10; lives = 3; over = false;
  resetPos();
  if (raf) cancelAnimationFrame(raf);
  lastT = performance.now();
  c.focus();
  raf = requestAnimationFrame(loop);
}

function step() {
  if (over) return;
  if (scared > 0) scared--;
  pac.px = pac.x; pac.py = pac.y;

  if ((ndir.x || ndir.y) && canMove(pac.x + ndir.x, pac.y + ndir.y)) dir = { ...ndir };
  if ((dir.x || dir.y) && canMove(pac.x + dir.x, pac.y + dir.y)) {
    pac.x = wrap(pac.x + dir.x);
    pac.y += dir.y;
  }

  const ch = grid[pac.y][pac.x];
  if (ch === ".") { grid[pac.y][pac.x] = " "; pts += 10; beep(460, 0.025); }
  else if (ch === "o") { grid[pac.y][pac.x] = " "; pts += 50; scared = 40; beep(260, 0.11); }

  if (dotsLeft() === 0) { over = true; return; }

  for (const gh of ghosts) {
    gh.px = gh.x; gh.py = gh.y;
    const all = [{x:1,y:0},{x:-1,y:0},{x:0,y:1},{x:0,y:-1}];
    let opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true) && !(d.x === -gh.dx && d.y === -gh.dy));
    if (!opts.length) opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true));
    if (opts.length) {
      opts.sort((a, b) =>
        Math.hypot(wrap(gh.x + a.x) - pac.x, gh.y + a.y - pac.y) -
        Math.hypot(wrap(gh.x + b.x) - pac.x, gh.y + b.y - pac.y)
      );
      const m = scared > 0 ? opts[Math.floor(Math.random() * opts.length)] : (Math.random() < 0.72 ? opts[0] : opts[Math.floor(Math.random() * opts.length)]);
      gh.dx = m.x; gh.dy = m.y;
      gh.x = wrap(gh.x + m.x); gh.y += m.y;
    }
    if (gh.x === pac.x && gh.y === pac.y) {
      if (scared > 0) { pts += 200; gh.x = 25; gh.y = 4; gh.px = 25; gh.py = 4; beep(700, 0.08); }
      else { lives--; beep(180, 0.22); if (lives <= 0) over = true; else resetPos(); return; }
    }
  }
}

const lerp = (a, b, t) => Math.abs(b - a) > 2 ? b : a + (b - a) * t;

function drawDoubleSeg(x1, y1, x2, y2, color) {
  x.strokeStyle = color;
  x.lineWidth = 2;
  const dx = x2 - x1, dy = y2 - y1;
  const len = Math.hypot(dx, dy) || 1;
  const nx = (-dy / len) * 2.5, ny = (dx / len) * 2.5;
  x.beginPath();
  x.moveTo(x1 + nx, y1 + ny); x.lineTo(x2 + nx, y2 + ny);
  x.moveTo(x1 - nx, y1 - ny); x.lineTo(x2 - nx, y2 - ny);
  x.stroke();
}

function drawWalls() {
  for (let r = 0; r < ROWS; r++) {
    for (let col = 0; col < COLS; col++) {
      const ch = grid[r][col], X = OX + col * T, Y = OY + r * T;
      if (ch === "H") {
        x.strokeStyle = "#f472b6";
        x.lineWidth = 2.5;
        x.beginPath(); x.moveTo(X, Y + 10); x.lineTo(X + 20, Y + 10); x.stroke();
      } else if (isW(ch)) {
        const colHex = COL[ch];
        const top = r > 0 && isW(grid[r - 1][col]);
        const bot = r < ROWS - 1 && isW(grid[r + 1][col]);
        const lft = col > 0 && isW(grid[r][col - 1]);
        const rgt = col < COLS - 1 && isW(grid[r][col + 1]);
        if (!top) drawDoubleSeg(X, Y + 3, X + 20, Y + 3, colHex);
        if (!bot) drawDoubleSeg(X, Y + 17, X + 20, Y + 17, colHex);
        if (!lft) drawDoubleSeg(X + 3, Y, X + 3, Y + 20, colHex);
        if (!rgt) drawDoubleSeg(X + 17, Y, X + 17, Y + 20, colHex);
      }
    }
  }
}

function draw(t, now) {
  x.fillStyle = "#000"; x.fillRect(0, 0, c.width, c.height);
  drawWalls();

  for (let r = 0; r < ROWS; r++) {
    for (let col = 0; col < COLS; col++) {
      const v = grid[r][col], cx = OX + col * T + 10, cy = OY + r * T + 10;
      if (v === ".") {
        x.fillStyle = "#f5cfa0";
        x.beginPath(); x.arc(cx, cy, 2, 0, 7); x.fill();
      } else if (v === "o") {
        x.fillStyle = "#f5cfa0";
        x.beginPath(); x.arc(cx, cy, 5 + Math.sin(now * 0.008), 0, 7); x.fill();
      }
    }
  }

  const px = OX + (lerp(pac.px, pac.x, t) + 0.5) * T, py = OY + (lerp(pac.py, pac.y, t) + 0.5) * T;
  const ang = dir.x === -1 ? Math.PI : dir.y === -1 ? -Math.PI/2 : dir.y === 1 ? Math.PI/2 : 0;
  const m = (0.05 + Math.abs(Math.sin(now * 0.015)) * 0.22) * Math.PI;
  x.save(); x.translate(px, py); x.rotate(ang); x.fillStyle = "#facc15";
  x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 8, m, Math.PI * 2 - m); x.closePath(); x.fill(); x.restore();

  for (const gh of ghosts) {
    const gx = OX + (lerp(gh.px, gh.x, t) + 0.5) * T, gy = OY + (lerp(gh.py, gh.y, t) + 0.5) * T;
    x.fillStyle = scared > 0 ? "#2563eb" : gh.c;
    x.beginPath(); x.arc(gx, gy - 1, 7.5, Math.PI, 0); x.lineTo(gx + 7.5, gy + 7.5); x.lineTo(gx - 7.5, gy + 7.5); x.closePath(); x.fill();
    x.fillStyle = "#fff";
    x.beginPath(); x.arc(gx - 2.5, gy - 2, 2, 0, 7); x.arc(gx + 2.5, gy - 2, 2, 0, 7); x.fill();
    x.fillStyle = "#0f172a";
    x.beginPath(); x.arc(gx - 2.5 + gh.dx * 0.8, gy - 2 + gh.dy * 0.8, 1, 0, 7);
    x.arc(gx + 2.5 + gh.dx * 0.8, gy - 2 + gh.dy * 0.8, 1, 0, 7); x.fill();
  }

  x.fillStyle = "#cbd5e1"; x.font = "bold 18px monospace"; x.textAlign = "left";
  x.fillText("1UP", 14, 24);
  x.fillText(String(pts), 14, 48);
  x.textAlign = "right";
  x.fillText(muted ? "🔇" : "🔊", c.width - 14, 28);

  for (let i = 0; i < lives; i++) {
    x.fillStyle = "#facc15";
    x.beginPath(); x.arc(24 + i * 28, c.height - 16, 8, 0.25, 6.03); x.lineTo(24 + i * 28, c.height - 16); x.fill();
  }
  x.fillStyle = "#ef4444";
  x.beginPath(); x.arc(c.width - 26, c.height - 15, 5.5, 0, 7); x.arc(c.width - 17, c.height - 13, 5.5, 0, 7); x.fill();
  x.strokeStyle = "#22c55e"; x.lineWidth = 1.8;
  x.beginPath(); x.moveTo(c.width - 26, c.height - 20); x.lineTo(c.width - 20, c.height - 27); x.lineTo(c.width - 17, c.height - 18); x.stroke();

  if (over) {
    x.fillStyle = "rgba(0,0,0,0.72)"; x.fillRect(0, 0, c.width, c.height);
    x.fillStyle = "#ef4444"; x.font = "bold 28px monospace"; x.textAlign = "center";
    x.fillText(dotsLeft() === 0 ? "VITÓRIA - PRESSIONE R" : "GAME OVER - PRESSIONE R", c.width / 2, c.height / 2);
  }
}

function loop(now) {
  const el = now - lastT;
  if (el >= TICK) { step(); lastT = now - (el % TICK); }
  draw(Math.min(1, (now - lastT) / TICK), now);
  raf = requestAnimationFrame(loop);
}

c.addEventListener("click", e => {
  if (e.offsetX > c.width - 50 && e.offsetY < 45) muted = !muted;
  c.focus();
});
addEventListener("keydown", e => {
  const k = e.key.toLowerCase();
  if (["arrowup","arrowdown","arrowleft","arrowright"].includes(k)) e.preventDefault();
  if (k === "arrowup" || k === "w") ndir = { x: 0, y: -1 };
  if (k === "arrowdown" || k === "s") ndir = { x: 0, y: 1 };
  if (k === "arrowleft" || k === "a") ndir = { x: -1, y: 0 };
  if (k === "arrowright" || k === "d") ndir = { x: 1, y: 0 };
  if (k === "m") muted = !muted;
  if (k === "r") reset();
});
reset();
</script>
</body>
</html>"""

st.components.v1.html(HTML, height=475)
