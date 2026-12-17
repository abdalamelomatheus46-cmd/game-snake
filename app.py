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
      name: "Esmeralda",
      light: "#4ade80",
      base: "#15803d",
      shadow: "#052e16",
      stripe: "#bbf7d0"
    },
    {
      name: "Safira",
      light: "#38bdf8",
      base: "#0369a1",
      shadow: "#082f49",
      stripe: "#bae6fd"
    },
    {
      name: "Ametista",
      light: "#c084fc",
      base: "#7e22ce",
      shadow: "#3b0764",
      stripe: "#f3e8ff"
    },
    {
      name: "Âmbar",
      light: "#fbbf24",
      base: "#b45309",
      shadow: "#451a03",
      stripe: "#fef08a"
    },
    {
      name: "Rubi",
      light: "#fb7185",
      base: "#be123c",
      shadow: "#4c0519",
      stripe: "#fecdd3"
    }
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
