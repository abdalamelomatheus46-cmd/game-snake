import streamlit as st

st.set_page_config(page_title="Pac-Man Doodle", page_icon="🟡", layout="wide")
st.title("🟡 Pac-Man Doodle")
st.markdown("**Controlos:** Setas (`↑ ↓ ← →`) ou `WASD` para mover | `M` para som | `R` para reiniciar.")

HTML = """<!DOCTYPE html><html><body style="margin:0;background:#000;display:flex;flex-direction:column;align-items:center;color:#fff;font-family:monospace">
<canvas id="c" width="760" height="380" tabindex="0" style="background:#000;max-width:100%;height:auto;outline:none"></canvas>
<div style="margin-top:8px"><button onclick="reset()" style="background:#1e293b;color:#fff;border:1px solid #475569;padding:5px 12px;border-radius:4px;cursor:pointer">Reiniciar (R)</button></div>
<script>
const c=document.getElementById("c"),x=c.getContext("2d"),T=20,COLS=38,ROWS=19;
const SRC=[
"######################################",
"#o...........#..........#..........o#",
"#.#####.####.#.########.#.####.#####.#",
"#.#...#.#..#.#.#......#.#.#..#.#...#.#",
"#.#.###.#..#.#.#.####.#.#.#..#.#.###.#",
"#.......#..#...#.#..#...#.#..#.......#",
"###.###.####.###.#..###.###.####.###.#",
"  #.#........#...#..#........#.#  ",
"###.#.######.###.####.###.######.#.###",
"#.....#......#...#..#...#......#.....#",
"#.###.#.####.###.#..###.####.#.###.#",
"#.#...#.#..#.#...#..#...#.#..#.#...#.#",
"#.#.###.#..#.##########.#..#.#.###.#",
"#.......#..#............#..#.......#",
"#.#######..#.##########.#..#######.#",
"#o.........#............#..........o#",
"#.################################.#",
"#..................................#",
"######################################"
];
const LETTERS=[
  {t:"G",x:120,y:195,col:"#2563eb"},
  {t:"o",x:255,y:195,col:"#ef4444"},
  {t:"o",x:370,y:195,col:"#facc15"},
  {t:"g",x:475,y:195,col:"#2563eb"},
  {t:"l",x:555,y:195,col:"#22c55e"},
  {t:"e",x:635,y:195,col:"#ef4444"}
];
let g,pts,lives,over,scared,muted=false,p,ghosts,dir,ndir,lastT=0,raf;
let ac=null;
function beep(f,d){
  if(muted)return;
  if(!ac&&window.AudioContext)ac=new AudioContext();
  if(!ac)return;
  const o=ac.createOscillator(),gn=ac.createGain();
  o.frequency.value=f;gn.gain.value=0.03;o.connect(gn);gn.connect(ac.destination);
  o.start();o.stop(ac.currentTime+d);
}
const wrap=v=>(v+COLS)%COLS;
const isWall=(cx,cy)=>cy<0||cy>=ROWS||SRC[cy][wrap(cx)]==="#";
function resetPos(){
  p={x:19,y:15,px:19,py:15};dir={x:-1,y:0};ndir={x:-1,y:0};
  ghosts=[
    {x:19,y:7,px:19,py:7,dx:-1,dy:0,col:"#ef4444"},
    {x:18,y:9,px:18,py:9,dx:0,dy:-1,col:"#f9a8d4"},
    {x:19,y:9,px:19,py:9,dx:0,dy:-1,col:"#67e8f9"},
    {x:20,y:9,px:20,py:9,dx:0,dy:-1,col:"#fbbf24"}
  ];
  scared=0;
}
function reset(){
  g=SRC.map(r=>r.split(""));pts=0;lives=3;over=false;resetPos();
  if(raf)cancelAnimationFrame(raf);lastT=performance.now();c.focus();raf=requestAnimationFrame(loop);
}
function step(){
  if(over)return;
  if(scared>0)scared--;
  p.px=p.x;p.py=p.y;
  if((ndir.x||ndir.y)&&!isWall(p.x+ndir.x,p.y+ndir.y))dir={...ndir};
  if((dir.x||dir.y)&&!isWall(p.x+dir.x,p.y+dir.y)){p.x=wrap(p.x+dir.x);p.y+=dir.y;}
  if(g[p.y][p.x]==="."){g[p.y][p.x]=" ";pts+=10;beep(460,0.03);}
  else if(g[p.y][p.x]==="o"){g[p.y][p.x]=" ";pts+=50;scared=45;beep(260,0.12);}
  for(const gh of ghosts){
    gh.px=gh.x;gh.py=gh.y;
    let opts=[{x:1,y:0},{x:-1,y:0},{x:0,y:1},{x:0,y:-1}].filter(d=>!isWall(gh.x+d.x,gh.y+d.y)&&!(d.x===-gh.dx&&d.y===-gh.dy));
    if(!opts.length)opts=[{x:-gh.dx,y:-gh.dy}];
    opts.sort((a,b)=>Math.hypot(wrap(gh.x+a.x)-p.x,gh.y+a.y-p.y)-Math.hypot(wrap(gh.x+b.x)-p.x,gh.y+b.y-p.y));
    const m=scared>0?opts[Math.floor(Math.random()*opts.length)]:(Math.random()<0.75?opts[0]:opts[Math.floor(Math.random()*opts.length)]);
    gh.dx=m.x;gh.dy=m.y;gh.x=wrap(gh.x+m.x);gh.y+=m.y;
    if(gh.x===p.x&&gh.y===p.y){
      if(scared>0){pts+=200;gh.x=19;gh.y=9;gh.px=19;gh.py=9;beep(700,0.09);}
      else{lives--;beep(180,0.25);if(lives<=0)over=true;else resetPos();return;}
    }
  }
}
const lerp=(a,b,t)=>Math.abs(b-a)>2?b:a+(b-a)*t;
function draw(t,now){
  x.fillStyle="#000";x.fillRect(0,0,c.width,c.height);
  x.strokeStyle="#1d4ed8";x.lineWidth=3;
  x.strokeRect(10,42,c.width-20,c.height-92);
  for(let r=0;r<ROWS;r++)for(let col=0;col<COLS;col++){
    const v=g[r][col],cx=col*T+T/2,cy=r*T+48;
    if(v==="."){x.fillStyle="#f5cfa0";x.beginPath();x.arc(cx,cy,2,0,7);x.fill();}
    else if(v==="o"){x.fillStyle="#f5cfa0";x.beginPath();x.arc(cx,cy,5+Math.sin(now*0.008),0,7);x.fill();}
  }
  x.font="bold 96px monospace";x.textAlign="center";x.textBaseline="middle";
  for(const L of LETTERS){x.fillStyle=L.col;x.fillText(L.t,L.x,L.y);}
  const px=(lerp(p.px,p.x,t)+0.5)*T,py=(lerp(p.py,p.y,t)+0.5)*T+38;
  const ang=dir.x===-1?Math.PI:dir.y===-1?-Math.PI/2:dir.y===1?Math.PI/2:0;
  const m=(0.05+Math.abs(Math.sin(now*0.015))*0.22)*Math.PI;
  x.save();x.translate(px,py);x.rotate(ang);x.fillStyle="#facc15";
  x.beginPath();x.moveTo(0,0);x.arc(0,0,8,m,Math.PI*2-m);x.closePath();x.fill();x.restore();
  for(const gh of ghosts){
    const gx=(lerp(gh.px,gh.x,t)+0.5)*T,gy=(lerp(gh.py,gh.y,t)+0.5)*T+38;
    x.fillStyle=scared>0?"#2563eb":gh.col;
    x.beginPath();x.arc(gx,gy-1,7.5,Math.PI,0);x.lineTo(gx+7.5,gy+7.5);x.lineTo(gx-7.5,gy+7.5);x.closePath();x.fill();
    x.fillStyle="#fff";x.beginPath();x.arc(gx-2.5,gy-2,2,0,7);x.arc(gx+2.5,gy-2,2,0,7);x.fill();
  }
  x.fillStyle="#cbd5e1";x.font="bold 18px monospace";x.textAlign="left";x.fillText(String(pts),14,26);
  x.textAlign="right";x.fillText(muted?"🔇":"🔊",c.width-14,26);
  for(let i=0;i<lives;i++){x.fillStyle="#facc15";x.beginPath();x.arc(24+i*28,c.height-20,8,0.25,6.03);x.lineTo(24+i*28,c.height-20);x.fill();}
  x.fillStyle="#ef4444";x.beginPath();x.arc(c.width-26,c.height-18,6,0,7);x.arc(c.width-17,c.height-16,6,0,7);x.fill();
  if(over){x.fillStyle="#ef4444";x.font="bold 26px monospace";x.textAlign="center";x.fillText("GAME OVER - R",c.width/2,c.height/2);}
}
const TICK=120;
function loop(now){
  const el=now-lastT;
  if(el>=TICK){step();lastT=now-(el%TICK);}
  draw(Math.min(1,(now-lastT)/TICK),now);
  raf=requestAnimationFrame(loop);
}
c.addEventListener("click",e=>{if(e.offsetX>c.width-50&&e.offsetY<45)muted=!muted;c.focus();});
addEventListener("keydown",e=>{
  const k=e.key.toLowerCase();
  if(["arrowup","arrowdown","arrowleft","arrowright"].includes(k))e.preventDefault();
  if(k==="arrowup"||k==="w")ndir={x:0,y:-1};
  if(k==="arrowdown"||k==="s")ndir={x:0,y:1};
  if(k==="arrowleft"||k==="a")ndir={x:-1,y:0};
  if(k==="arrowright"||k==="d")ndir={x:1,y:0};
  if(k==="m")muted=!muted;
  if(k==="r")reset();
});
reset();
</script></body></html>"""

st.components.v1.html(HTML, height=440)
