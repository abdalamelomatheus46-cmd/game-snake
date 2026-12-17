import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="wide",
)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown(
    """
    **Controlos:**
    * **Setas direcionais (↑ ↓ ← →):** Movem a cobrinha pelo labirinto.
    * **Teclas `A` / `B`:** Trocam a cor da cobrinha (anterior / próxima).
    * **Tecla `R` ou botão no ecrã:** Reinicia o jogo.
    * **Objetivo:** Colete as bandeiras de países (+1 ponto cada; a velocidade sobe um pouco a cada bandeira) sem colidir consigo mesmo ou com as paredes internas do labirinto.
    """
)

dados_bandeiras = pd.DataFrame(
    [
        {"Bandeira": "🇧🇷", "País": "Brasil", "Pontos": 1},
        {"Bandeira": "🇯🇵", "País": "Japão", "Pontos": 1},
        {"Bandeira": "🇦🇷", "País": "Argentina", "Pontos": 1},
        {"Bandeira": "🇫🇷", "País": "França", "Pontos": 1},
        {"Bandeira": "🇩🇪", "País": "Alemanha", "Pontos": 1},
        {"Bandeira": "🇨🇦", "País": "Canadá", "Pontos": 1},
    ]
)

col_jogo, col_info = st.columns([3, 1])

with col_info:
    st.subheader("📋 Tabela de Bandeiras")
    st.dataframe(dados_bandeiras, hide_index=True, width="stretch")
    st.info(
        "💡 Clique dentro da área do jogo para garantir que o teclado "
        "esteja focado antes de usar as setas."
    )
    st.caption(
        "Nota técnica: Pygame e Panda3D não correm em navegadores/Streamlit Cloud. "
        "Este ficheiro único usa HTML5 Canvas embebido no Streamlit para funcionar "
        "diretamente ao ser hospedado."
    )

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, sans-serif; }
  body {
    margin: 0;
    background: #0e1117;
    color: #fafafa;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px;
  }
  .hud {
    width: 600px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    background: #1a1f2c;
    border: 1px solid #2e3648;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 10px;
  }
  .hud-item {
    font-size: 15px;
    font-weight: 600;
  }
  .hud-badge {
    display: inline-block;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    vertical-align: middle;
    margin-left: 6px;
    border: 1px solid #fff;
  }
  .game-wrapper {
    position: relative;
    width: 600px;
    height: 440px;
    max-width: 100%;
  }
  canvas {
    background: #111622;
    border: 3px solid #3a455d;
    border-radius: 8px;
    display: block;
    width: 100%;
    height: 100%;
    outline: none;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(10, 14, 22, 0.85);
    border-radius: 8px;
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 14px;
  }
  .overlay.show { display: flex; }
  .overlay h2 {
    margin: 0;
    font-size: 36px;
    color: #ff4b4b;
    letter-spacing: 1px;
  }
  .overlay p {
    margin: 0;
    font-size: 20px;
    color: #e2e8f0;
  }
  .btn {
    background: #00c853;
    color: #0b1016;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.1s, background 0.2s;
  }
  .btn:hover { background: #26e074; transform: scale(1.03); }
  .controls-bar {
    margin-top: 8px;
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
    justify-content: center;
  }
  .btn-secondary {
    background: #2b3446;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 14px;
    cursor: pointer;
  }
  .btn-secondary:hover { background: #3b4760; }
  .js-error {
    color: #fca5a5;
    background: #450a0a;
    border: 1px solid #dc2626;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
    margin-top: 6px;
    max-width: 600px;
    display: none;
  }
</style>
</head>
<body>
  <div class="hud">
    <div class="hud-item">🏆 Placar: <span id="score">0</span></div>
    <div class="hud-item">⚡ Vel.: <span id="speedBadge">1.0x</span></div>
    <div class="hud-item">🏳️ Bandeira: <span id="flagName">🇧🇷 Brasil</span></div>
    <div class="hud-item">
      🎨 Cor: <span id="colorName">Esmeralda</span>
      <span class="hud-badge" id="colorSwatch"></span>
    </div>
  </div>

  <div class="game-wrapper">
    <canvas id="gameCanvas" width="600" height="440" tabindex="0"></canvas>
    <div class="overlay" id="gameOverOverlay">
      <h2>Fim de Jogo</h2>
      <p>Placar final: <strong id="finalScore">0</strong></p>
      <button class="btn" id="restartOverlayBtn">🔄 Reiniciar</button>
    </div>
  </div>

  <div class="controls-bar">
    <button class="btn-secondary" id="prevColorBtn">Cor Anterior (A)</button>
    <button class="btn-secondary" id="nextColorBtn">Próxima Cor (B)</button>
    <button class="btn-secondary" id="restartBtn">Reiniciar (R)</button>
  </div>
  <div class="js-error" id="jsErrorBox"></div>

<script>
  const jsErrorBox = document.getElementById("jsErrorBox");
  window.addEventListener("error", (ev) => {
    jsErrorBox.style.display = "block";
    jsErrorBox.textContent = "Erro JS: " + ev.message + " (linha " + ev.lineno + ")";
  });

  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const GRID = 20;
  const COLS = canvas.width / GRID;
  const ROWS = canvas.height / GRID;

  const BASE_TICK_MS = 180;
  const MIN_TICK_MS = 95;
  const SPEED_STEP_MS = 5;

  const COLORS = [
    { name: "Esmeralda", light: "#4ade80", base: "#15803d", shadow: "#052e16", stripe: "#bbf7d0" },
    { name: "Safira", light: "#38bdf8", base: "#0369a1", shadow: "#082f49", stripe: "#bae6fd" },
    { name: "Ametista", light: "#c084fc", base: "#7e22ce", shadow: "#3b0764", stripe: "#f3e8ff" },
    { name: "Âmbar", light: "#fbbf24", base: "#b45309", shadow: "#451a03", stripe: "#fef08a" },
    { name: "Rubi", light: "#fb7185", base: "#be123c", shadow: "#4c0519", stripe: "#fecdd3" }
  ];

  const FLAGS = [
    { code: "BR", label: "🇧🇷 Brasil" },
    { code: "JP", label: "🇯🇵 Japão" },
    { code: "AR", label: "🇦🇷 Argentina" },
    { code: "FR", label: "🇫🇷 França" },
    { code: "DE", label: "🇩🇪 Alemanha" },
    { code: "CA", label: "🇨🇦 Canadá" }
  ];

  const WALLS = [];
  for (let x = 5; x <= 11; x++) WALLS.push({ x, y: 5 });
  for (let x = 18; x <= 24; x++) WALLS.push({ x, y: 5 });
  for (let x = 5; x <= 11; x++) WALLS.push({ x, y: 16 });
  for (let x = 18; x <= 24; x++) WALLS.push({ x, y: 16 });
  for (let y = 8; y <= 13; y++) WALLS.push({ x: 14, y });
  for (let y = 8; y <= 13; y++) WALLS.push({ x: 15, y });

  let snake = [];
  let prevSnake = [];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let targetItem = { x: 10, y: 10, data: FLAGS[0] };
  let score = 0;
  let colorIndex = 0;
  let gameOver = false;
  let lastStepTime = 0;
  let animId = null;

  const scoreEl = document.getElementById("score");
  const speedBadgeEl = document.getElementById("speedBadge");
  const finalScoreEl = document.getElementById("finalScore");
  const flagNameEl = document.getElementById("flagName");
  const colorNameEl = document.getElementById("colorName");
  const colorSwatchEl = document.getElementById("colorSwatch");
  const overlayEl = document.getElementById("gameOverOverlay");

  function getCurrentTickMs() {
    return Math.max(MIN_TICK_MS, BASE_TICK_MS - score * SPEED_STEP_MS);
  }

  function updateSpeedUI() {
    const tick = getCurrentTickMs();
    const mult = (BASE_TICK_MS / tick).toFixed(1);
    speedBadgeEl.textContent = `${mult}x`;
  }

  function isWall(x, y) {
    return WALLS.some(w => w.x === x && w.y === y);
  }

  function isOnSnake(x, y) {
    return snake.some(s => s.x === x && s.y === y);
  }

  function spawnFlag() {
    let fx, fy;
    do {
      fx = Math.floor(Math.random() * COLS);
      fy = Math.floor(Math.random() * ROWS);
    } while (isWall(fx, fy) || isOnSnake(fx, fy));
    const data = FLAGS[Math.floor(Math.random() * FLAGS.length)];
    targetItem = { x: fx, y: fy, data };
    flagNameEl.textContent = data.label;
  }

  function updateColorUI() {
    const c = COLORS[colorIndex];
    colorNameEl.textContent = c.name;
    colorSwatchEl.style.background = `linear-gradient(135deg, ${c.light}, ${c.base})`;
  }

  function cloneSnake(arr) {
    return arr.map(p => ({ x: p.x, y: p.y }));
  }

  function resetGame() {
    snake = [
      { x: 6, y: 10 },
      { x: 5, y: 10 },
      { x: 4, y: 10 },
      { x: 3, y: 10 },
      { x: 2, y: 10 }
    ];
    prevSnake = cloneSnake(snake);
    dir = { x: 1, y: 0 };
    nextDir = { x: 1, y: 0 };
    score = 0;
    gameOver = false;
    lastStepTime = performance.now();
    scoreEl.textContent = score;
    updateSpeedUI();
    overlayEl.classList.remove("show");
    spawnFlag();
    updateColorUI();
    if (animId) cancelAnimationFrame(animId);
    canvas.focus();
    animId = requestAnimationFrame(loop);
  }

  function triggerGameOver() {
    gameOver = true;
    finalScoreEl.textContent = score;
    overlayEl.classList.add("show");
  }

  function step() {
    prevSnake = cloneSnake(snake);
    dir = { ...nextDir };
    const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

    if (head.x < 0) head.x = COLS - 1;
    if (head.x >= COLS) head.x = 0;
    if (head.y < 0) head.y = ROWS - 1;
    if (head.y >= ROWS) head.y = 0;

    if (isWall(head.x, head.y) || isOnSnake(head.x, head.y)) {
      triggerGameOver();
      return;
    }

    snake.unshift(head);

    if (head.x === targetItem.x && head.y === targetItem.y) {
      score += 1;
      scoreEl.textContent = score;
      updateSpeedUI();
      spawnFlag();
      prevSnake.push({ ...prevSnake[prevSnake.length - 1] });
    } else {
      snake.pop();
    }
  }

  function lerpCoord(a, b, t) {
    if (Math.abs(b - a) > 2) return b;
    return a + (b - a) * t;
  }

  function sampleSpine(t, now) {
    const raw = [];
    for (let i = 0; i < snake.length; i++) {
      const curr = snake[i];
      const prev = prevSnake[Math.min(i, prevSnake.length - 1)] || curr;
      const gx = lerpCoord(prev.x, curr.x, t);
      const gy = lerpCoord(prev.y, curr.y, t);
      raw.push({
        x: gx * GRID + GRID / 2,
        y: gy * GRID + GRID / 2
      });
    }

    const spine = [];
    for (let i = 0; i < raw.length - 1; i++) {
      const a = raw[i];
      const b = raw[i + 1];
      if (Math.hypot(b.x - a.x, b.y - a.y) > GRID * 2) break;
      const steps = 4;
      for (let s = 0; s < steps; s++) {
        const u = s / steps;
        spine.push({
          x: a.x + (b.x - a.x) * u,
          y: a.y + (b.y - a.y) * u
        });
      }
    }
    if (raw.length > 0) {
      const last = raw[raw.length - 1];
      const prevLast = spine[spine.length - 1];
      if (!prevLast || Math.hypot(last.x - prevLast.x, last.y - prevLast.y) <= GRID * 2) {
        spine.push(last);
      }
    }

    const n = spine.length;
    for (let i = 0; i < n; i++) {
      const p = spine[i];
      const next = spine[Math.min(n - 1, i + 1)];
      const prev = spine[Math.max(0, i - 1)];
      const tx = next.x - prev.x;
      const ty = next.y - prev.y;
      const len = Math.hypot(tx, ty) || 1;
      const nx = -ty / len;
      const ny = tx / len;

      const prog = i / Math.max(n - 1, 1);
      const amp = Math.sin(Math.min(1, prog * 1.25) * Math.PI) * 1.6;
      const wave = Math.sin(now * 0.01 - i * 0.28) * amp;
      p.x += nx * wave;
      p.y += ny * wave;
    }

    return spine;
  }

  function drawSleekSnake(c, t, now) {
    const spine = sampleSpine(t, now);
    if (spine.length < 2) return;

    const n = spine.length;
    const leftPts = [];
    const rightPts = [];
    const halfWidths = [];

    for (let i = 0; i < n; i++) {
      const curr = spine[i];
      const prev = spine[Math.max(0, i - 1)];
      const next = spine[Math.min(n - 1, i + 1)];
      const dx = next.x - prev.x;
      const dy = next.y - prev.y;
      const len = Math.hypot(dx, dy) || 1;
      const nx = -dy / len;
      const ny = dx / len;

      const prog = i / Math.max(n - 1, 1);
      const hw = Math.max(1.8, 8.2 * Math.pow(1 - prog, 0.72));
      halfWidths.push(hw);

      leftPts.push({ x: curr.x + nx * hw, y: curr.y + ny * hw });
      rightPts.push({ x: curr.x - nx * hw, y: curr.y - ny * hw });
    }

    if (!gameOver) {
      const head = spine[0];
      const angle = Math.atan2(dir.y, dir.x);
      const cycle = Math.sin(now * 0.011);
      if (cycle > 0.15) {
        const ext = 4 + (cycle - 0.15) * 6;
        ctx.save();
        ctx.translate(head.x, head.y);
        ctx.rotate(angle);
        ctx.strokeStyle = "#f43f5e";
        ctx.lineWidth = 1.5;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(9, 0);
        ctx.lineTo(9 + ext, 0);
        ctx.lineTo(9 + ext + 3, -2.5);
        ctx.moveTo(9 + ext, 0);
        ctx.lineTo(9 + ext + 3, 2.5);
        ctx.stroke();
        ctx.restore();
      }
    }

    const bodyGrad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
    bodyGrad.addColorStop(0, c.light);
    bodyGrad.addColorStop(0.5, c.base);
    bodyGrad.addColorStop(1, c.shadow);

    ctx.save();
    ctx.beginPath();
    ctx.moveTo(leftPts[0].x, leftPts[0].y);
    for (let i = 1; i < n; i++) {
      ctx.lineTo(leftPts[i].x, leftPts[i].y);
    }
    const tail = spine[n - 1];
    const beforeTail = spine[n - 2];
    const tailAngle = Math.atan2(tail.y - beforeTail.y, tail.x - beforeTail.x);
    ctx.lineTo(tail.x + Math.cos(tailAngle) * 4, tail.y + Math.sin(tailAngle) * 4);

    for (let i = n - 1; i >= 0; i--) {
      ctx.lineTo(rightPts[i].x, rightPts[i].y);
    }
    ctx.closePath();

    ctx.fillStyle = bodyGrad;
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = c.shadow;
    ctx.stroke();

    ctx.clip();
    for (let i = 3; i < n - 3; i += 4) {
      const p = spine[i];
      const next = spine[Math.min(n - 1, i + 1)];
      const ang = Math.atan2(next.y - p.y, next.x - p.x);
      const w = halfWidths[i] * 0.52;
      if (w < 1.5) continue;

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(ang);
      ctx.fillStyle = c.stripe;
      ctx.globalAlpha = 0.35;
      ctx.beginPath();
      ctx.moveTo(w * 1.3, 0);
      ctx.lineTo(0, -w);
      ctx.lineTo(-w * 1.3, 0);
      ctx.lineTo(0, w);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }
    ctx.restore();

    const head = spine[0];
    const angle = Math.atan2(dir.y, dir.x);

    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(angle);

    const headGrad = ctx.createLinearGradient(-8, -8, 11, 8);
    headGrad.addColorStop(0, c.light);
    headGrad.addColorStop(0.65, c.base);
    headGrad.addColorStop(1, c.shadow);

    ctx.fillStyle = headGrad;
    ctx.strokeStyle = c.shadow;
    ctx.lineWidth = 1.6;

    ctx.beginPath();
    ctx.moveTo(11.5, 0);
    ctx.bezierCurveTo(8, -6.5, -2, -9.8, -8.5, -7.2);
    ctx.quadraticCurveTo(-10, 0, -8.5, 7.2);
    ctx.bezierCurveTo(-2, 9.8, 8, 6.5, 11.5, 0);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = c.shadow;
    ctx.beginPath();
    ctx.arc(7.5, -2.3, 1.0, 0, Math.PI * 2);
    ctx.arc(7.5, 2.3, 1.0, 0, Math.PI * 2);
    ctx.fill();

    [-1, 1].forEach(side => {
      const ex = 1.2;
      const ey = side * 5.2;

      ctx.fillStyle = "#fef08a";
      ctx.beginPath();
      ctx.arc(ex, ey, 2.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#090d16";
      ctx.beginPath();
      ctx.ellipse(ex + 0.3, ey, 0.85, 2.0, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(ex + 0.8, ey - 0.9, 0.65, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.restore();
  }

  function drawFlag(code, cx, cy, w, h) {
    const x = cx - w / 2;
    const y = cy - h / 2;

    ctx.save();
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, 2);
    ctx.clip();

    if (code === "BR") {
      ctx.fillStyle = "#16a34a";
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = "#facc15";
      ctx.beginPath();
      ctx.moveTo(cx, y + 2);
      ctx.lineTo(x + w - 2, cy);
      ctx.lineTo(cx, y + h - 2);
      ctx.lineTo(x + 2, cy);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "#1d4ed8";
      ctx.beginPath();
      ctx.arc(cx, cy, h * 0.23, 0, Math.PI * 2);
      ctx.fill();
    } else if (code === "JP") {
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = "#dc2626";
      ctx.beginPath();
      ctx.arc(cx, cy, h * 0.28, 0, Math.PI * 2);
      ctx.fill();
    } else if (code === "AR") {
      ctx.fillStyle = "#38bdf8";
      ctx.fillRect(x, y, w, h / 3);
      ctx.fillRect(x, y + (h * 2) / 3, w, h / 3);
      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(x, y + h / 3, w, h / 3);
      ctx.fillStyle = "#eab308";
      ctx.beginPath();
      ctx.arc(cx, cy, h * 0.13, 0, Math.PI * 2);
      ctx.fill();
    } else if (code === "FR") {
      ctx.fillStyle = "#1d4ed8";
      ctx.fillRect(x, y, w / 3, h);
      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(x + w / 3, y, w / 3, h);
      ctx.fillStyle = "#dc2626";
      ctx.fillRect(x + (w * 2) / 3, y, w / 3, h);
    } else if (code === "DE") {
      ctx.fillStyle = "#0f172a";
      ctx.fillRect(x, y, w, h / 3);
      ctx.fillStyle = "#dc2626";
      ctx.fillRect(x, y + h / 3, w, h / 3);
      ctx.fillStyle = "#eab308";
      ctx.fillRect(x, y + (h * 2) / 3, w, h / 3);
    } else if (code === "CA") {
      ctx.fillStyle = "#dc2626";
      ctx.fillRect(x, y, w * 0.25, h);
      ctx.fillRect(x + w * 0.75, y, w * 0.25, h);
      ctx.fillStyle = "#f8fafc";
      ctx.fillRect(x + w * 0.25, y, w * 0.5, h);
      ctx.fillStyle = "#dc2626";
      ctx.beginPath();
      ctx.arc(cx, cy, h * 0.22, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore();
    ctx.strokeStyle = "#cbd5e1";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, 2);
    ctx.stroke();
  }

  function drawScene(t, now) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = "#182030";
    ctx.lineWidth = 1;
    for (let x = 0; x <= canvas.width; x += GRID) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, canvas.height);
      ctx.stroke();
    }
    for (let y = 0; y <= canvas.height; y += GRID) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(canvas.width, y);
      ctx.stroke();
    }

    for (const w of WALLS) {
      const wx = w.x * GRID;
      const wy = w.y * GRID;
      ctx.fillStyle = "#2b374b";
      ctx.fillRect(wx + 1, wy + 1, GRID - 2, GRID - 2);
      ctx.fillStyle = "#3f4f6b";
      ctx.fillRect(wx + 2, wy + 2, GRID - 4, 4);
      ctx.strokeStyle = "#172030";
      ctx.lineWidth = 1;
      ctx.strokeRect(wx + 1.5, wy + 1.5, GRID - 3, GRID - 3);
    }

    const pulse = 1 + Math.sin(now * 0.006) * 0.08;
    const fx = targetItem.x * GRID + GRID / 2;
    const fy = targetItem.y * GRID + GRID / 2;
    ctx.save();
    ctx.translate(fx, fy);
    ctx.scale(pulse, pulse);
    drawFlag(targetItem.data.code, 0, 0, 17, 12);
    ctx.restore();

    drawSleekSnake(COLORS[colorIndex], t, now);
  }

  function loop(now) {
    const tickMs = getCurrentTickMs();
    if (!gameOver) {
      const elapsed = now - lastStepTime;
      if (elapsed >= tickMs) {
        step();
        lastStepTime = now - (elapsed % tickMs);
      }
      const t = Math.min(1, (now - lastStepTime) / tickMs);
      drawScene(t, now);
    } else {
      drawScene(1, now);
    }
    animId = requestAnimationFrame(loop);
  }

  function changeColor(delta) {
    colorIndex = (colorIndex + delta + COLORS.length) % COLORS.length;
    updateColorUI();
  }

  window.addEventListener("keydown", (e) => {
    const key = e.key.toLowerCase();
    if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
      e.preventDefault();
    }
    if (key === "arrowup" && dir.y === 0) nextDir = { x: 0, y: -1 };
    else if (key === "arrowdown" && dir.y === 0) nextDir = { x: 0, y: 1 };
    else if (key === "arrowleft" && dir.x === 0) nextDir = { x: -1, y: 0 };
    else if (key === "arrowright" && dir.x === 0) nextDir = { x: 1, y: 0 };
    else if (key === "a") changeColor(-1);
    else if (key === "b") changeColor(1);
    else if (key === "r") resetGame();
  });

  document.getElementById("prevColorBtn").addEventListener("click", () => changeColor(-1));
  document.getElementById("nextColorBtn").addEventListener("click", () => changeColor(1));
  document.getElementById("restartBtn").addEventListener("click", resetGame);
  document.getElementById("restartOverlayBtn").addEventListener("click", resetGame);

  resetGame();
</script>
</body>
</html>
"""

with col_jogo:
    st.iframe(GAME_HTML, height=560)
