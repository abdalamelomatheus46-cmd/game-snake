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
    **Controles:**
    * **Setas direcionais (↑ ↓ ← →):** Movem a cobrinha pelo labirinto.
    * **Teclas `A` / `B`:** Trocam a cor da cobrinha (anterior / próxima).
    * **Tecla `R` ou botão na tela:** Reinicia o jogo.
    * **Objetivo:** Coma as frutas variadas (+1 ponto cada; a velocidade sobe um pouco a cada fruta) sem colidir consigo mesmo ou com as paredes internas do labirinto.
    """
)

dados_frutas = pd.DataFrame(
    [
        {"Fruta": "🍎 Maçã", "Pontos": 1, "Cor": "Vermelha"},
        {"Fruta": "🍌 Banana", "Pontos": 1, "Cor": "Amarela"},
        {"Fruta": "🍇 Uva", "Pontos": 1, "Cor": "Roxa"},
        {"Fruta": "🍊 Laranja", "Pontos": 1, "Cor": "Laranja"},
        {"Fruta": "🍉 Melancia", "Pontos": 1, "Cor": "Verde/Rosa"},
    ]
)

col_jogo, col_info = st.columns([3, 1])

with col_info:
    st.subheader("📋 Tabela de Frutas")
    st.dataframe(dados_frutas, hide_index=True, width="stretch")
    st.info(
        "💡 Clique dentro da área do jogo para garantir que o teclado "
        "esteja focado antes de usar as setas."
    )
    st.caption(
        "Nota técnica: Pygame e Panda3D não rodam em navegadores/Streamlit Cloud. "
        "Este arquivo único usa HTML5 Canvas embarcado no Streamlit para funcionar "
        "diretamente ao ser hospedado."
    )

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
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
    background: #141923;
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
</style>
</head>
<body>
  <div class="hud">
    <div class="hud-item">🏆 Placar: <span id="score">0</span></div>
    <div class="hud-item">⚡ Vel.: <span id="speedBadge">1.0x</span></div>
    <div class="hud-item">🍉 Fruta: <span id="fruitName">🍎 Maçã</span></div>
    <div class="hud-item">
      🎨 Cor: <span id="colorName">Verde Oliva</span>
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

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const GRID = 20;
  const COLS = canvas.width / GRID;
  const ROWS = canvas.height / GRID;

  const BASE_TICK_MS = 180;
  const MIN_TICK_MS = 95;
  const SPEED_STEP_MS = 5;

  const COLORS = [
    {
      name: "Verde Oliva",
      light: "#65a30d",
      base: "#3f6212",
      shadow: "#1a2e05",
      pattern: "#a3e635",
      belly: "#bef264"
    },
    {
      name: "Azul Cobalto",
      light: "#38bdf8",
      base: "#0369a1",
      shadow: "#082f49",
      pattern: "#bae6fd",
      belly: "#e0f2fe"
    },
    {
      name: "Roxo Real",
      light: "#c084fc",
      base: "#7e22ce",
      shadow: "#3b0764",
      pattern: "#f3e8ff",
      belly: "#fae8ff"
    },
    {
      name: "Ouro / Âmbar",
      light: "#fbbf24",
      base: "#b45309",
      shadow: "#451a03",
      pattern: "#fef08a",
      belly: "#fef9c3"
    },
    {
      name: "Coral / Carmim",
      light: "#fb7185",
      base: "#be123c",
      shadow: "#4c0519",
      pattern: "#fecdd3",
      belly: "#ffe4e6"
    }
  ];

  const FRUITS = [
    { name: "🍎 Maçã", emoji: "🍎" },
    { name: "🍌 Banana", emoji: "🍌" },
    { name: "🍇 Uva", emoji: "🍇" },
    { name: "🍊 Laranja", emoji: "🍊" },
    { name: "🍉 Melancia", emoji: "🍉" }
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
  let fruit = { x: 10, y: 10, data: FRUITS[0] };
  let score = 0;
  let colorIndex = 0;
  let gameOver = false;
  let lastStepTime = 0;
  let animId = null;

  const scoreEl = document.getElementById("score");
  const speedBadgeEl = document.getElementById("speedBadge");
  const finalScoreEl = document.getElementById("finalScore");
  const fruitNameEl = document.getElementById("fruitName");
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

  function spawnFruit() {
    let fx, fy;
    do {
      fx = Math.floor(Math.random() * COLS);
      fy = Math.floor(Math.random() * ROWS);
    } while (isWall(fx, fy) || isOnSnake(fx, fy));
    const data = FRUITS[Math.floor(Math.random() * FRUITS.length)];
    fruit = { x: fx, y: fy, data };
    fruitNameEl.textContent = data.name;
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
    spawnFruit();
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

    if (head.x === fruit.x && head.y === fruit.y) {
      score += 1;
      scoreEl.textContent = score;
      updateSpeedUI();
      spawnFruit();
      prevSnake.push({ ...prevSnake[prevSnake.length - 1] });
    } else {
      snake.pop();
    }
  }

  function lerpCoord(a, b, t) {
    if (Math.abs(b - a) > 2) return b;
    return a + (b - a) * t;
  }

  function getInterpolatedPoints(t, now) {
    const pts = [];
    const total = snake.length;
    for (let i = 0; i < total; i++) {
      const curr = snake[i];
      const prev = prevSnake[Math.min(i, prevSnake.length - 1)] || curr;
      const gx = lerpCoord(prev.x, curr.x, t);
      const gy = lerpCoord(prev.y, curr.y, t);

      // Ondulação lateral sutil no corpo e na cauda
      const waveAmp = i === 0 ? 0.4 : Math.min(2.6, i * 0.22);
      const wave = Math.sin(now * 0.011 - i * 0.75) * waveAmp;
      const perpX = -dir.y;
      const perpY = dir.x;

      pts.push({
        x: gx * GRID + GRID / 2 + perpX * wave,
        y: gy * GRID + GRID / 2 + perpY * wave
      });
    }
    return pts;
  }

  function drawRealisticSnake(c, t, now) {
    if (snake.length === 0) return;
    const pts = getInterpolatedPoints(t, now);
    const total = pts.length;

    // 1. Sombra suave no chão
    ctx.save();
    for (let i = total - 1; i >= 0; i--) {
      const ratio = i / Math.max(total - 1, 1);
      const r = Math.max(3.2, (GRID * 0.45) * (1 - ratio * 0.56));
      ctx.fillStyle = "rgba(0, 0, 0, 0.38)";
      ctx.beginPath();
      ctx.arc(pts[i].x + 2, pts[i].y + 4.5, r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    // 2. Língua bifurcada animada
    if (!gameOver) {
      const headPt = pts[0];
      const angle = Math.atan2(dir.y, dir.x);
      const flick = Math.sin(now * 0.013);
      if (flick > -0.2) {
        const ext = 5 + Math.max(0, flick) * 7.5;
        const fork = 3.4;
        ctx.save();
        ctx.translate(headPt.x, headPt.y);
        ctx.rotate(angle);

        ctx.strokeStyle = "#e11d48";
        ctx.lineWidth = 1.8;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(GRID * 0.48, 0);
        ctx.lineTo(GRID * 0.48 + ext, 0);
        ctx.lineTo(GRID * 0.48 + ext + 3.6, -fork);
        ctx.moveTo(GRID * 0.48 + ext, 0);
        ctx.lineTo(GRID * 0.48 + ext + 3.6, fork);
        ctx.stroke();
        ctx.restore();
      }
    }

    // 3. Corpo com gradiente volumétrico, manchas dorsais e escamas
    for (let i = total - 1; i >= 1; i--) {
      const pCurr = pts[i];
      const pPrev = pts[i - 1];
      const dist = Math.hypot(pCurr.x - pPrev.x, pCurr.y - pPrev.y);
      if (dist > GRID * 2) continue;

      const ratio = i / Math.max(total - 1, 1);
      const neckBulge = i === 1 ? 1.07 : 1.0;
      const radius = Math.max(3.0, (GRID * 0.46) * neckBulge * (1 - ratio * 0.6));

      const grad = ctx.createRadialGradient(
        pCurr.x - radius * 0.35,
        pCurr.y - radius * 0.35,
        radius * 0.1,
        pCurr.x,
        pCurr.y,
        radius
      );
      grad.addColorStop(0, c.light);
      grad.addColorStop(0.62, c.base);
      grad.addColorStop(1, c.shadow);

      // Conector cilíndrico entre segmentos
      ctx.strokeStyle = c.base;
      ctx.lineWidth = radius * 1.92;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(pPrev.x, pPrev.y);
      ctx.lineTo(pCurr.x, pCurr.y);
      ctx.stroke();

      // Segmento arredondado com sombreamento
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(pCurr.x, pCurr.y, radius, 0, Math.PI * 2);
      ctx.fill();

      // Desenho dorsal + escamas sobrepostas
      if (i < total - 1 && radius > 3.8) {
        const segAngle = Math.atan2(pPrev.y - pCurr.y, pPrev.x - pCurr.x);
        ctx.save();
        ctx.translate(pCurr.x, pCurr.y);
        ctx.rotate(segAngle);

        // Mancha dorsal
        ctx.fillStyle = c.pattern;
        ctx.globalAlpha = 0.38;
        ctx.beginPath();
        ctx.ellipse(0, 0, radius * 0.56, radius * 0.34, 0, 0, Math.PI * 2);
        ctx.fill();

        // Contorno de escama
        ctx.globalAlpha = 0.55;
        ctx.strokeStyle = c.shadow;
        ctx.lineWidth = 1.0;
        ctx.beginPath();
        ctx.arc(radius * 0.15, 0, radius * 0.55, -0.85, 0.85);
        ctx.stroke();

        ctx.restore();
      }
    }

    // 4. Cabeça de réptil detalhada
    const headPt = pts[0];
    const angle = Math.atan2(dir.y, dir.x);

    ctx.save();
    ctx.translate(headPt.x, headPt.y);
    ctx.rotate(angle);

    const headGrad = ctx.createLinearGradient(-9, -9, 11, 9);
    headGrad.addColorStop(0, c.light);
    headGrad.addColorStop(0.58, c.base);
    headGrad.addColorStop(1, c.shadow);

    ctx.fillStyle = headGrad;
    ctx.strokeStyle = c.shadow;
    ctx.lineWidth = 1.6;

    ctx.beginPath();
    ctx.moveTo(GRID * 0.6, 0);
    ctx.bezierCurveTo(GRID * 0.36, -GRID * 0.35, -GRID * 0.16, -GRID * 0.58, -GRID * 0.46, -GRID * 0.36);
    ctx.quadraticCurveTo(-GRID * 0.53, 0, -GRID * 0.46, GRID * 0.36);
    ctx.bezierCurveTo(-GRID * 0.16, GRID * 0.58, GRID * 0.36, GRID * 0.35, GRID * 0.6, 0);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Escamas cefálicas sutis
    ctx.strokeStyle = "rgba(255, 255, 255, 0.16)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(-2, -4.5);
    ctx.lineTo(3.5, -2.2);
    ctx.moveTo(-2, 4.5);
    ctx.lineTo(3.5, 2.2);
    ctx.stroke();

    // Brilho no alto do cranio
// Brilho no alto do cranio
    ctx.fillStyle = "rgba(255, 255, 255, 0.18)";
    ctx.beginPath();
    ctx.ellipse(0.5, -2.4, 5.2, 2.2, -0.1, 0, Math.PI * 2);
    ctx.fill();

    // Narinas
    ctx.fillStyle = c.shadow;
    ctx.beginPath();
    ctx.arc(GRID * 0.4, -2.5, 1.05, 0, Math.PI * 2);
    ctx.arc(GRID * 0.4, 2.5, 1.05, 0, Math.PI * 2);
    ctx.fill();

    // Olhos com escama supraocular, íris e pupila vertical
    [-1, 1].forEach(side => {
      const ex = GRID * 0.06;
      const ey = side * (GRID * 0.28);

      ctx.fillStyle = c.light;
      ctx.beginPath();
      ctx.ellipse(ex - 0.6, ey, 4.0, 2.5, side * 0.22, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#facc15";
      ctx.beginPath();
      ctx.arc(ex + 0.5, ey, 2.7, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#090d16";
      ctx.beginPath();
      ctx.ellipse(ex + 0.8, ey, 0.85, 2.15, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(ex + 1.35, ey - 1.05, 0.75, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.restore();
  }

  function drawScene(t, now) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = "#1c2433";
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
      ctx.fillStyle = "#334155";
      ctx.fillRect(wx + 1, wy + 1, GRID - 2, GRID - 2);
      ctx.fillStyle = "#475569";
      ctx.fillRect(wx + 2, wy + 2, GRID - 4, 5);
      ctx.strokeStyle = "#1e293b";
      ctx.lineWidth = 1;
      ctx.strokeRect(wx + 1.5, wy + 1.5, GRID - 3, GRID - 3);
    }

    const pulse = 1 + Math.sin(now * 0.006) * 0.08;
    ctx.save();
    ctx.translate(fruit.x * GRID + GRID / 2, fruit.y * GRID + GRID / 2);
    ctx.scale(pulse, pulse);
    ctx.font = "16px serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.data.emoji, 0, 1);
    ctx.restore();

    drawRealisticSnake(COLORS[colorIndex], t, now);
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
