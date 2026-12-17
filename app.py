import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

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
    * **Objetivo:** Coma as frutas variadas (+1 ponto cada) sem colidir consigo mesmo ou com as paredes internas do labirinto.
    """
)

# Usando Pandas para exibir a tabela de referência das frutas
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
    st.dataframe(dados_frutas, hide_index=True, use_container_width=True)
    st.info(
        "💡 Clique dentro da área do jogo para garantir que o teclado "
        "esteja focado antes de usar as setas."
    )
    st.caption(
        "Nota técnica: Pygame e Panda3D não rodam em navegadores/Streamlit Cloud. "
        "Este arquivo único usa HTML5 Canvas embarcado no Streamlit para funcionar "
        "diretamente ao ser hospedado."
    )

# Jogo em HTML5/JS embutido no Streamlit (arquivo único)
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
    background: #1a1f2c;
    border: 1px solid #2e3648;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 10px;
  }
  .hud-item {
    font-size: 16px;
    font-weight: 600;
  }
  .hud-badge {
    display: inline-block;
    width: 14px;
    height: 14px;
    border-radius: 3px;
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
    <div class="hud-item">🍉 Fruta: <span id="fruitName">🍎 Maçã</span></div>
    <div class="hud-item">
      🎨 Cor: <span id="colorName">Verde</span>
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
  const COLS = canvas.width / GRID;   // 30
  const ROWS = canvas.height / GRID;  // 22

  const COLORS = [
    { name: "Verde", head: "#22c55e", body: "#16a34a" },
    { name: "Azul", head: "#38bdf8", body: "#0284c7" },
    { name: "Roxo", head: "#c084fc", body: "#9333ea" },
    { name: "Amarelo", head: "#facc15", body: "#ca8a04" },
    { name: "Rosa", head: "#f472b6", body: "#db2777" }
  ];

  const FRUITS = [
    { name: "🍎 Maçã", emoji: "🍎" },
    { name: "🍌 Banana", emoji: "🍌" },
    { name: "🍇 Uva", emoji: "🍇" },
    { name: "🍊 Laranja", emoji: "🍊" },
    { name: "🍉 Melancia", emoji: "🍉" }
  ];

  // Paredes internas do labirinto (coordenadas em grid)
  const WALLS = [];
  for (let x = 5; x <= 11; x++) WALLS.push({ x, y: 5 });
  for (let x = 18; x <= 24; x++) WALLS.push({ x, y: 5 });
  for (let x = 5; x <= 11; x++) WALLS.push({ x, y: 16 });
  for (let x = 18; x <= 24; x++) WALLS.push({ x, y: 16 });
  for (let y = 8; y <= 13; y++) WALLS.push({ x: 14, y });
  for (let y = 8; y <= 13; y++) WALLS.push({ x: 15, y });

  let snake = [];
  let dir = { x: 1, y: 0 };
  let nextDir = { x: 1, y: 0 };
  let fruit = { x: 10, y: 10, data: FRUITS[0] };
  let score = 0;
  let colorIndex = 0;
  let gameOver = false;
  let loopId = null;

  const scoreEl = document.getElementById("score");
  const finalScoreEl = document.getElementById("finalScore");
  const fruitNameEl = document.getElementById("fruitName");
  const colorNameEl = document.getElementById("colorName");
  const colorSwatchEl = document.getElementById("colorSwatch");
  const overlayEl = document.getElementById("gameOverOverlay");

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
    colorSwatchEl.style.background = c.head;
  }

  function resetGame() {
    snake = [
      { x: 4, y: 10 },
      { x: 3, y: 10 },
      { x: 2, y: 10 }
    ];
    dir = { x: 1, y: 0 };
    nextDir = { x: 1, y: 0 };
    score = 0;
    gameOver = false;
    scoreEl.textContent = score;
    overlayEl.classList.remove("show");
    spawnFruit();
    updateColorUI();
    if (loopId) clearInterval(loopId);
    loopId = setInterval(step, 120);
    canvas.focus();
    draw();
  }

  function triggerGameOver() {
    gameOver = true;
    clearInterval(loopId);
    finalScoreEl.textContent = score;
    overlayEl.classList.add("show");
  }

  function step() {
    if (gameOver) return;

    dir = { ...nextDir };
    const head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

    // Atravessa as bordas externas (wrap-around)
    if (head.x < 0) head.x = COLS - 1;
    if (head.x >= COLS) head.x = 0;
    if (head.y < 0) head.y = ROWS - 1;
    if (head.y >= ROWS) head.y = 0;

    // Colisão com paredes do labirinto ou consigo mesma
    if (isWall(head.x, head.y) || isOnSnake(head.x, head.y)) {
      triggerGameOver();
      return;
    }

    snake.unshift(head);

    if (head.x === fruit.x && head.y === fruit.y) {
      score += 1;
      scoreEl.textContent = score;
      spawnFruit();
    } else {
      snake.pop();
    }

    draw();
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Grade sutil
    ctx.strokeStyle = "#1e2636";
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

    // Paredes do labirinto
    for (const w of WALLS) {
      ctx.fillStyle = "#475569";
      ctx.fillRect(w.x * GRID + 1, w.y * GRID + 1, GRID - 2, GRID - 2);
      ctx.fillStyle = "#64748b";
      ctx.fillRect(w.x * GRID + 3, w.y * GRID + 3, GRID - 6, 4);
    }

    // Fruta (emoji centralizado)
    ctx.font = "16px serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fruit.data.emoji, fruit.x * GRID + GRID / 2, fruit.y * GRID + GRID / 2 + 1);

    // Cobrinha
    const c = COLORS[colorIndex];
    snake.forEach((seg, idx) => {
      ctx.fillStyle = idx === 0 ? c.head : c.body;
      ctx.beginPath();
      ctx.roundRect(seg.x * GRID + 1, seg.y * GRID + 1, GRID - 2, GRID - 2, 4);
      ctx.fill();
    });
  }

  function changeColor(delta) {
    colorIndex = (colorIndex + delta + COLORS.length) % COLORS.length;
    updateColorUI();
    draw();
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
    components.html(GAME_HTML, height=560)
  ,a
a
