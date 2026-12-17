import streamlit as st

st.set_page_config(page_title="Pac-Man Mini", page_icon="🟡")
st.title("🟡 Pac-Man Mini")

HTML = """<!DOCTYPE html><html><body style="margin:0;background:#000;display:flex;flex-direction:column;align-items:center;color:#fff;font-family:sans-serif">
<div style="padding:8px">Pontos: <span id="pts">0</span> | <button onclick="reset()">Reiniciar (R)</button></div>
<canvas id="c" width="380" height="420" tabindex="0" style="border:2px solid #2563eb;background:#000"></canvas>
<script>
const c=document.getElementById("c"),x=c.getContext("2d"),T=20;
const SRC=["###################","#.......#.......#","#.##.###.#.###.##.#","#o...............o#","#.##.#.#####.#.##.#","#....#...#...#....#","####.###.#.###.####","   #.#.......#.#   ","####.#.## ##.#.####","#......#   #......#","####.#.#####.#.####","#....#.......#....#","#.##.###.#.###.##.#","#o..#....#....#..o#","###.#.#######.#.###","#.................#","###################"];
let g,pts,over,p,e,dir,ndir,tmr;
function reset(){
  g=SRC.map(r=>r.split(""));pts=0;over=false;
  p={x:9,y:15};e={x:9,y:7,dx:1,dy:0};dir={x:0,y:0};ndir={x:0,y:0};
  document.getElementById("pts").textContent=0;
  clearInterval(tmr);tmr=setInterval(step,150);c.focus();draw();
}
const ok=(nx,ny)=>ny>=0&&ny<g.length&&g[ny][(nx+19)%19]!=="#";
function step(){
  if(over)return;
  if((ndir.x||ndir.y)&&ok(p.x+ndir.x,p.y+ndir.y))dir={...ndir};
  if((dir.x||dir.y)&&ok(p.x+dir.x,p.y+dir.y)){p.x=(p.x+dir.x+19)%19;p.y+=dir.y;}
  if(g[p.y][p.x]==="."){g[p.y][p.x]=" ";pts+=10;document.getElementById("pts").textContent=pts;}
  if(g[p.y][p.x]==="o"){g[p.y][p.x]=" ";pts+=50;document.getElementById("pts").textContent=pts;}
  let opts=[{x:1,y:0},{x:-1,y:0},{x:0,y:1},{x:0,y:-1}].filter(d=>ok(e.x+d.x,e.y+d.y)&&!(d.x===-e.dx&&d.y===-e.dy));
  if(!opts.length)opts=[{x:-e.dx,y:-e.dy}];
  opts.sort((a,b)=>Math.hypot((e.x+a.x+19)%19-p.x,e.y+a.y-p.y)-Math.hypot((e.x+b.x+19)%19-p.x,e.y+b.y-p.y));
  const m=opts[Math.random()<0.7?0:Math.floor(Math.random()*opts.length)];
  e.dx=m.x;e.dy=m.y;e.x=(e.x+m.x+19)%19;e.y+=m.y;
  if(e.x===p.x&&e.y===p.y){over=true;clearInterval(tmr);alert("Fim de jogo! Pontos: "+pts);}
  draw();
}
function draw(){
  x.clearRect(0,0,c.width,c.height);
  for(let r=0;r<g.length;r++)for(let col=0;col<19;col++){
    const v=g[r][col],X=col*T,Y=r*T;
    if(v==="#"){x.fillStyle="#1d4ed8";x.fillRect(X+1,Y+1,T-2,T-2);}
    else if(v==="."){x.fillStyle="#fde047";x.beginPath();x.arc(X+10,Y+10,2.5,0,7);x.fill();}
    else if(v==="o"){x.fillStyle="#fef08a";x.beginPath();x.arc(X+10,Y+10,6,0,7);x.fill();}
  }
  x.fillStyle="#facc15";x.beginPath();x.arc(p.x*T+10,p.y*T+10,8,0.2,6.08);x.lineTo(p.x*T+10,p.y*T+10);x.fill();
  x.fillStyle="#ef4444";x.beginPath();x.arc(e.x*T+10,e.y*T+10,8,Math.PI,0);x.lineTo(e.x*T+18,e.y*T+18);x.lineTo(e.x*T+2,e.y*T+18);x.closePath();x.fill();
}
addEventListener("keydown",e=>{
  const k=e.key.toLowerCase();
  if(["arrowup","arrowdown","arrowleft","arrowright"].includes(k))e.preventDefault();
  if(k==="arrowup"||k==="w")ndir={x:0,y:-1};
  if(k==="arrowdown"||k==="s")ndir={x:0,y:1};
  if(k==="arrowleft"||k==="a")ndir={x:-1,y:0};
  if(k==="arrowright"||k==="d")ndir={x:1,y:0};
  if(k==="r")reset();
});
reset();
</script></body></html>"""

st.components.v1.html(HTML, height=480)
