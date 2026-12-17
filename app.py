import streamlit as st

st.set_page_config(
    page_title="Pac-Man",
    page_icon="🟡",
    layout="wide",
)

st.title("🟡 Pac-Man")
st.markdown(
    """
    **Controles:**
    * **Setas direcionais (↑ ↓ ← →) ou `W A S D`:** Movem o Pac-Man.
    * **Tecla `R` ou botão na tela:** Reinicia o jogo.
    * **Pastilha grande:** Deixa os fantasmas azuis para você comê-los (+200 pontos).
    """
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
    width: 532px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1a1f2c;
    border: 1px solid #2e3648;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 10px;
    font-size: 16px;
    font-weight: 700;
  }
  .game-wrapper {
    position: relative;
    width: 532px;
    height: 588px;
    max-width: 100%;
  }
  canvas {
    background: #020617;
    border: 3px solid #1d4ed8;
    border-radius: 8px;
    display: block;
    width: 100%;
    height: 100%;
    outline: none;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(2, 6, 23, 0.86);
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
    letter-spacing: 1px;
  }
  .overlay p {
    margin: 0;
    font-size: 20px;
    color: #e2e8f0;
  }
  .btn {
    background: #facc15;
    color: #0b1016;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
  }
  .btn:hover { background: #fde047; }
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
    <div>🏆 Placar: <span id="score">0</span></div>
    <div>❤️ Vidas: <span id="lives">3</span></div>
    <div>🟡 Restantes: <span id="dotsLeft">0</span></div>
  </div>

  <div class="game-wrapper">
    <canvas id="gameCanvas" width="532" height="588" tabindex="0"></canvas>
    <div class="overlay" id="overlay">
      <h2 id="overlayTitle" style="color:#ff4b4b;">Fim de Jogo</h2>
      <p>Placar final: <strong id="finalScore">0</strong></p>
      <button class="btn" id="restartOverlayBtn">🔄 Jogar Novamente</button>
    </div>
  </div>

  <div class="controls-bar">
    <button class="btn-secondary" id="restartBtn">Reiniciar (R)</button>
  </div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const TILE = 28;
  // 19 colunas x 21 linhas (19*28 = 532, 21*28 = 588)
  // 1 = parede, 0 = pastilha, 2 = vazio, 3 = power pellet
  const BASE_MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,3,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,3,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,1,1,1,0,1,1,1,2,1,2,1,1,1,0,1,1,1,1],
    [2,2,2,1,0,1,2,2,2,2,2,2,2,1,0,1
