import random
import streamlit as st
import streamlit.components.v1 as components
from logic_utils import (
    check_guess,
    create_minesweeper_board,
    get_range_for_difficulty,
    parse_guess,
    reveal_minesweeper_cells,
    update_score,
)

# ## Canvas arcade games (HTML/JavaScript embedded in Streamlit)
def render_snake_game(speed_ms: int):
    # HTML/CSS builds the board; JavaScript handles live movement and controls.
    game_html = r"""<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { color-scheme: dark; font-family: system-ui, sans-serif; }
body { margin: 0; padding: 12px; color: #e8edf5; background: #101820; }
main { max-width: 620px; margin: auto; }
main:fullscreen { max-width: none; width: 100vw; height: 100vh; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center; }
main:fullscreen canvas { width: auto; height: min(65vh, 520px); max-width: 95vw; margin: 0 auto; }
.top { display: flex; justify-content: space-between; align-items: center; margin: 0 0 10px; }
.score { font-size: 1.15rem; font-weight: 700; color: #a7f3d0; }
canvas { display: block; width: 100%; height: auto; border: 2px solid #35534c; border-radius: 12px; background: #14251f; outline: none; }
.controls { display: grid; grid-template-columns: repeat(3, 56px); grid-template-rows: repeat(2, 44px); justify-content: center; gap: 6px; margin: 12px auto; }
button { border: 1px solid #527568; border-radius: 9px; background: #203b32; color: white; font-size: 1.25rem; cursor: pointer; }
button:hover { background: #2e5748; }
#up { grid-column: 2; } #left { grid-column: 1; grid-row: 2; } #down { grid-column: 2; grid-row: 2; } #right { grid-column: 3; grid-row: 2; }
.actions { display:flex; justify-content:center; }
#restart { padding: 8px 16px; font-size: .95rem; background:#176b50; }
p { text-align:center; color:#b8c8c1; margin: 8px 0 2px; font-size:.9rem; }
</style>
</head>
<body>
<main>
  <div class="top"><strong>Snake</strong><span class="score">Fruit eaten: <span id="score">0</span></span></div>
  <canvas id="board" width="600" height="400" tabindex="0" aria-label="Snake game board"></canvas>
  <div class="controls" aria-label="Direction controls">
    <button id="up" aria-label="Up">↑</button><button id="left" aria-label="Left">←</button>
    <button id="down" aria-label="Down">↓</button><button id="right" aria-label="Right">→</button>
  </div>
  <div class="actions"><button id="restart">Start Game</button><button id="fullscreen">FULL SCREEN</button><button id="exitFullscreen">SCREEN DEBUG</button></div>
  <p>Use the arrow keys or WASD. Eat the red fruit to grow. Avoid the walls and your tail.</p>
</main>
<script>
(() => {
  const canvas = document.getElementById('board');
  const ctx = canvas.getContext('2d');
  const cell = 20, cols = canvas.width / cell, rows = canvas.height / cell;
  const scoreEl = document.getElementById('score');
  let snake, direction, queued, fruit, score, over, started;
  function placeFruit() {
    do { fruit = { x: Math.floor(Math.random() * cols), y: Math.floor(Math.random() * rows) }; }
    while (snake.some(part => part.x === fruit.x && part.y === fruit.y));
  }
  function reset() {
    snake = [{x: 8, y: 10}, {x: 7, y: 10}, {x: 6, y: 10}];
    direction = {x: 1, y: 0}; queued = direction; score = 0; over = false; started = false;
    scoreEl.textContent = score; placeFruit(); draw(); canvas.focus();
  }
  function setDirection(x, y) {
    if (x !== -direction.x || y !== -direction.y) queued = {x, y};
    canvas.focus();
  }
  function draw() {
    ctx.fillStyle = '#14251f'; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = 'rgba(170,210,190,.07)'; ctx.lineWidth = 1;
    for (let x = 0; x <= cols; x++) { ctx.beginPath(); ctx.moveTo(x*cell,0); ctx.lineTo(x*cell,canvas.height); ctx.stroke(); }
    for (let y = 0; y <= rows; y++) { ctx.beginPath(); ctx.moveTo(0,y*cell); ctx.lineTo(canvas.width,y*cell); ctx.stroke(); }
    ctx.fillStyle = '#fb5b55'; ctx.beginPath(); ctx.arc(fruit.x*cell+cell/2,fruit.y*cell+cell/2,cell*.38,0,Math.PI*2); ctx.fill();
    snake.forEach((part,i) => { ctx.fillStyle = i === 0 ? '#a7f3d0' : '#42bd8a'; ctx.beginPath(); ctx.roundRect(part.x*cell+2,part.y*cell+2,cell-4,cell-4,5); ctx.fill(); });
    if (!started) {
      ctx.fillStyle = 'rgba(4,12,9,.78)'; ctx.fillRect(0,0,canvas.width,canvas.height);
      ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = 'bold 32px system-ui'; ctx.fillText('SNAKE',canvas.width/2,canvas.height/2-8);
      ctx.font = '18px system-ui'; ctx.fillText('Press Start Game to play',canvas.width/2,canvas.height/2+26);
    }
    if (over) {
      ctx.fillStyle = 'rgba(4,12,9,.74)'; ctx.fillRect(0,0,canvas.width,canvas.height);
      ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.font = 'bold 32px system-ui'; ctx.fillText('Game over',canvas.width/2,canvas.height/2-8);
      ctx.font = '18px system-ui'; ctx.fillText('Press New Game to play again',canvas.width/2,canvas.height/2+26);
    }
  }
  function step() {
    if (!started || over) return;
    direction = queued;
    const head = {x: snake[0].x+direction.x, y: snake[0].y+direction.y};
    const eating = head.x === fruit.x && head.y === fruit.y;
    const body = eating ? snake : snake.slice(0,-1);
    if (head.x < 0 || head.x >= cols || head.y < 0 || head.y >= rows || body.some(part => part.x === head.x && part.y === head.y)) {
      over = true; draw(); return;
    }
    snake.unshift(head);
    if (eating) { score++; scoreEl.textContent = score; placeFruit(); }
    else snake.pop();
    draw();
  }
  document.addEventListener('keydown', event => {
    const keys = {ArrowUp:[0,-1],w:[0,-1],W:[0,-1],ArrowDown:[0,1],s:[0,1],S:[0,1],ArrowLeft:[-1,0],a:[-1,0],A:[-1,0],ArrowRight:[1,0],d:[1,0],D:[1,0]};
    if (keys[event.key]) { event.preventDefault(); setDirection(...keys[event.key]); }
  });
  document.getElementById('up').onclick = () => setDirection(0,-1);
  document.getElementById('down').onclick = () => setDirection(0,1);
  document.getElementById('left').onclick = () => setDirection(-1,0);
  document.getElementById('right').onclick = () => setDirection(1,0);
  document.getElementById('restart').onclick = () => { reset(); started = true; document.getElementById('restart').textContent = 'New Game'; draw(); };
  document.getElementById('fullscreen').onclick = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.querySelector('main').requestFullscreen(); } catch (_) { document.getElementById('fullscreen').textContent = 'Fullscreen unavailable'; } };
  document.getElementById('exitFullscreen').onclick = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else if (window.parent.document.fullscreenElement) await window.parent.document.exitFullscreen(); } catch (_) {} };
  reset(); setInterval(step, __SNAKE_SPEED_MS__);
})();
</script>
</body>
</html>"""
    # Inject the chosen speed and embed the browser game in Streamlit.
    game_html = game_html.replace("__SNAKE_SPEED_MS__", str(speed_ms))
    components.html(game_html, height=650, scrolling=False)
# Space Invaders: player movement, shooting, waves, and score.
def render_space_invaders():
    # HTML/CSS builds the arcade screen; JavaScript runs the game loop.
    game_html = r"""<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { color-scheme: dark; font-family: system-ui, sans-serif; }
body { margin: 0; padding: 12px; color: #e7f5ff; background: #080d1a; }
main { max-width: 660px; margin: auto; }
main:fullscreen { max-width: none; width: 100vw; height: 100vh; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center; }
main:fullscreen canvas { width: auto; height: min(65vh, 680px); max-width: 95vw; margin: 0 auto; }
.hud { display:flex; justify-content:space-between; margin:0 0 8px; color:#b9fbc0; font-weight:700; }
canvas { display:block; width:100%; height:auto; background:#050914; border:2px solid #34415e; border-radius:8px; outline:none; }
.controls { display:flex; flex-wrap:wrap; justify-content:center; gap:10px; margin:10px 0; }
button { min-width:76px; padding:9px 14px; color:#f4f7ff; background:#263653; border:1px solid #64799e; border-radius:8px; font-weight:700; touch-action:none; }
button:active { background:#3c5a88; }
p { margin:4px; text-align:center; color:#adbad3; font-size:.9rem; }
</style>
</head>
<body>
<main>
  <div class="hud"><span>Score: <span id="score">0</span></span><span>Wave: <span id="wave">1</span></span><span>Lives: <span id="lives">3</span></span></div>
  <canvas id="game" width="560" height="640" tabindex="0" aria-label="Space Invaders game"></canvas>
  <div class="controls">
    <button id="left">LEFT</button><button id="fire">FIRE</button><button id="right">RIGHT</button><button id="restart">START GAME</button><button id="fullscreen">FULL SCREEN</button><button id="exitFullscreen">SCREEN DEBUG</button>
  </div>
  <p>Click the game, then use left/right arrows or A/D to move. Press Space to fire.</p>
</main>
<script>
(() => {
  const canvas = document.getElementById('game'), ctx = canvas.getContext('2d');
  const scoreEl = document.getElementById('score'), waveEl = document.getElementById('wave'), livesEl = document.getElementById('lives');
  const keys = new Set(), W = canvas.width, H = canvas.height;
  const stars = Array.from({length: 70}, () => ({x:Math.random()*W,y:Math.random()*H,r:Math.random()*1.5+.4}));
  let player, aliens, shots, enemyShots, score, wave, lives, over, started, lastTime, lastShot, lastAlienMove, hurtUntil, enemyDirection;
  function makeAliens() {
    aliens = [];
    enemyDirection = 1;
    for (let row=0; row<4; row++) for (let col=0; col<9; col++)
      aliens.push({x:(W-(8*48+30))/2+col*48,y:65+row*34,w:30,h:22,row});
  }
  function reset(startNow=false) {
    player={x:W/2,y:H-38,w:42,h:22}; shots=[]; enemyShots=[]; score=0; wave=1; lives=3; over=false; started=startNow;
    document.getElementById('restart').textContent=started?'NEW GAME':'START GAME';
    lastTime=0; lastShot=0; lastAlienMove=0; hurtUntil=0; makeAliens(); updateHud(); draw(); canvas.focus();
  }
  function updateHud(){scoreEl.textContent=score;waveEl.textContent=wave;livesEl.textContent=lives;}
  function overlap(a,b){return a.x < b.x+b.w && a.x+a.w > b.x && a.y < b.y+b.h && a.y+a.h > b.y;}
  function fire(){if(started&&!over) shots.push({x:player.x+player.w/2-2,y:player.y-10,w:4,h:13});}
  function update(now){
    if(!started||over) return;
    if(keys.has('ArrowLeft')||keys.has('a')||keys.has('A')) player.x-=5;
    if(keys.has('ArrowRight')||keys.has('d')||keys.has('D')) player.x+=5;
    player.x=Math.max(8,Math.min(W-player.w-8,player.x));
    if(keys.has(' ') && now-lastShot>230){fire();lastShot=now;}
    shots.forEach(s=>s.y-=8); shots=shots.filter(s=>s.y+s.h>0);
    enemyShots.forEach(s=>s.y+=4); enemyShots=enemyShots.filter(s=>s.y<H);
    const remainingRatio=aliens.length/36;
    const moveDelay=Math.max(230,720*Math.sqrt(remainingRatio)*Math.pow(0.94,wave-1));
    if(now-lastAlienMove>moveDelay){
      lastAlienMove=now;
      let dx=enemyDirection*13, hitEdge=false;
      const leftEdge=Math.min(...aliens.map(a=>a.x));
      const rightEdge=Math.max(...aliens.map(a=>a.x+a.w));
      if(enemyDirection>0 && rightEdge+dx>=W-8){dx=(W-8)-rightEdge;enemyDirection=-1;hitEdge=true;}
      else if(enemyDirection<0 && leftEdge+dx<=8){dx=8-leftEdge;enemyDirection=1;hitEdge=true;}
      aliens.forEach(a=>{a.x+=dx;if(hitEdge)a.y+=17;});
      if(aliens.some(a=>a.y+a.h>=player.y-5)){over=true;}
      if(aliens.length && Math.random()<Math.min(.65,moveDelay*.001)){const shooter=aliens[Math.floor(Math.random()*aliens.length)];enemyShots.push({x:shooter.x+shooter.w/2-2,y:shooter.y+shooter.h,w:4,h:12});}
    }
    for(const shot of shots){
      const hit=aliens.findIndex(a=>overlap(shot,a));
      if(hit>=0){aliens.splice(hit,1);shot.y=-100;score+=10;}
    }
    shots=shots.filter(s=>s.y>-50);
    if(now>hurtUntil && enemyShots.some(s=>overlap(s,player))){
      enemyShots=[];lives--;hurtUntil=now+900;player.x=W/2-player.w/2;
      if(lives<=0) over=true;
    }
    if(aliens.length===0){wave++;makeAliens();lastAlienMove=now;}
    updateHud();
  }
  function draw(){
    ctx.fillStyle='#050914';ctx.fillRect(0,0,W,H);
    ctx.fillStyle='#8292b8';stars.forEach(s=>{ctx.globalAlpha=.45;ctx.fillRect(s.x,s.y,s.r,s.r);});ctx.globalAlpha=1;
    ctx.fillStyle='#7cf7b5';
    ctx.fillRect(player.x+player.w/2-5,player.y-8,10,8);ctx.fillRect(player.x+5,player.y+2,player.w-10,player.h-2);ctx.fillRect(player.x,player.y+player.h-5,player.w,5);
    aliens.forEach(a=>{ctx.fillStyle=['#ff6b6b','#ffd166','#7bdff2','#cdb4db'][a.row];ctx.fillRect(a.x+5,a.y,a.w-10,5);ctx.fillRect(a.x,a.y+5,a.w,a.h-10);ctx.fillRect(a.x+5,a.y+a.h-5,7,5);ctx.fillRect(a.x+a.w-12,a.y+a.h-5,7,5);ctx.fillStyle='#10182c';ctx.fillRect(a.x+7,a.y+8,4,4);ctx.fillRect(a.x+a.w-11,a.y+8,4,4);});
    ctx.fillStyle='#9bf6ff';shots.forEach(s=>ctx.fillRect(s.x,s.y,s.w,s.h));
    ctx.fillStyle='#ff8c42';enemyShots.forEach(s=>ctx.fillRect(s.x,s.y,s.w,s.h));
    if(Date.now()<hurtUntil) {ctx.fillStyle='rgba(255,255,255,.45)';ctx.fillRect(player.x,player.y,player.w,player.h);}
    if(!started){ctx.fillStyle='rgba(3,6,15,.78)';ctx.fillRect(0,0,W,H);ctx.textAlign='center';ctx.fillStyle='#fff';ctx.font='bold 34px system-ui';ctx.fillText('SPACE INVADERS',W/2,H/2-8);ctx.font='18px system-ui';ctx.fillText('Press START GAME to play',W/2,H/2+27);}
    if(over){ctx.fillStyle='rgba(3,6,15,.78)';ctx.fillRect(0,0,W,H);ctx.textAlign='center';ctx.fillStyle='#fff';ctx.font='bold 38px system-ui';ctx.fillText('GAME OVER',W/2,H/2-8);ctx.font='18px system-ui';ctx.fillText('Press RESTART to play again',W/2,H/2+27);}
  }
  function frame(now){if(lastTime===0)lastTime=now;if(now-lastTime>=30){update(now);draw();lastTime=now;}requestAnimationFrame(frame);}
  document.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight',' '].includes(e.key))e.preventDefault();keys.add(e.key);});
  document.addEventListener('keyup',e=>keys.delete(e.key));
  function bindHold(id,key){const b=document.getElementById(id);b.addEventListener('pointerdown',e=>{e.preventDefault();keys.add(key);b.setPointerCapture(e.pointerId);});b.addEventListener('pointerup',()=>keys.delete(key));b.addEventListener('pointercancel',()=>keys.delete(key));}
  bindHold('left','ArrowLeft');bindHold('right','ArrowRight');
  document.getElementById('fire').addEventListener('pointerdown',e=>{e.preventDefault();fire();lastShot=performance.now();});
  document.getElementById('restart').onclick=()=>reset(true);
  document.getElementById('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.querySelector('main').requestFullscreen();}catch(_){document.getElementById('fullscreen').textContent='Fullscreen unavailable';}};
  document.getElementById('exitFullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(window.parent.document.fullscreenElement)await window.parent.document.exitFullscreen();}catch(_){}};
  canvas.addEventListener('click',()=>canvas.focus());
  reset();requestAnimationFrame(frame);
})();
</script>
</body>
</html>"""
    components.html(game_html, height=930, scrolling=False)
# Pac-Man: maze movement, pellets, power mode, and ghosts.
def render_pacman():
    # Maze rendering, movement, ghosts, and power mode run in the browser.
    game_html = r"""<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root { color-scheme: dark; font-family: system-ui, sans-serif; }
body { margin:0; padding:12px; background:#080b18; color:#f5f7ff; }
main { max-width:620px; margin:auto; }
main:fullscreen { max-width:none; width:100vw; height:100vh; box-sizing:border-box; display:flex; flex-direction:column; justify-content:center; }
main:fullscreen canvas { width:auto; height:min(65vh, 540px); max-width:95vw; margin:0 auto; }
.hud { display:flex; justify-content:space-between; margin-bottom:8px; color:#ffe66d; font-weight:700; }
#powerStatus { color:#79cfff; min-width:130px; text-align:right; }
#powerStatus.ending { color:#fff; animation:powerFlash .25s steps(2,end) infinite; }
@keyframes powerFlash { 50% { opacity:.25; } }
canvas { display:block; width:100%; height:auto; background:#000; border:2px solid #3849b8; border-radius:8px; outline:none; }
.controls { display:flex; flex-wrap:wrap; justify-content:center; gap:6px; margin:10px auto; }
button { min-width:56px; padding:9px 12px; color:#fff; background:#222d65; border:1px solid #6577d8; border-radius:8px; font-weight:700; touch-action:none; }
button:active { background:#4053ad; }
#start { min-width:120px; background:#8b6f00; }
p { text-align:center; color:#b8c0dd; margin:5px 0; font-size:.9rem; }
</style>
</head>
<body>
<main>
  <div class="hud"><span>Score: <span id="score">0</span></span><span>Lives: <span id="lives">3</span></span><span id="powerStatus"></span></div>
  <canvas id="board" width="560" height="620" tabindex="0" aria-label="Pac-Man game board"></canvas>
  <div class="controls"><button id="up">UP</button><button id="left">LEFT</button><button id="down">DOWN</button><button id="right">RIGHT</button><button id="start">START GAME</button><button id="fullscreen">FULL SCREEN</button><button id="exitFullscreen">SCREEN DEBUG</button></div>
  <p>Use the arrow keys or WASD to collect every pellet and avoid the ghosts.</p>
</main>
<script>
(() => {
  // Classic 28x31 arcade maze adapted from https://github.com/sean-foley/pacman/blob/main/docs/maze.txt.
  const map = [
    '############################',
    '#............##............#',
    '#.####.#####.##.#####.####.#',
    '#o####.#####.##.#####.####o#',
    '#.####.#####.##.#####.####.#',
    '#..........................#',
    '#.####.##.########.##.####.#',
    '#.####.##.########.##.####.#',
    '#......##....##....##......#',
    '######.##### ## #####.######',
    '######.##### ## #####.######',
    '######.##          ##.######',
    '######.## ###--### ##.######',
    '######.## #HHHHHH# ##.######',
    '      .   #HHHHHH#   .      ',
    '######.## #HHHHHH# ##.######',
    '######.## ######## ##.######',
    '######.##          ##.######',
    '######.## ######## ##.######',
    '######.## ######## ##.######',
    '#............##............#',
    '#.####.#####.##.#####.####.#',
    '#.####.#####.##.#####.####.#',
    '#o..##.......  .......##..o#',
    '###.##.##.########.##.##.###',
    '###.##.##.########.##.##.###',
    '#......##....##....##......#',
    '#.##########.##.##########.#',
    '#.##########.##.##########.#',
    '#..........................#',
    '############################',
  ];
  const canvas=document.getElementById('board'),ctx=canvas.getContext('2d');
  const scoreEl=document.getElementById('score'),livesEl=document.getElementById('lives'),powerEl=document.getElementById('powerStatus');
  const cell=20,cols=28,rows=31,dirs={ArrowUp:[0,-1],w:[0,-1],W:[0,-1],ArrowDown:[0,1],s:[0,1],S:[0,1],ArrowLeft:[-1,0],a:[-1,0],A:[-1,0],ArrowRight:[1,0],d:[1,0],D:[1,0]};
  let walls,pellets,player,ghosts,score,lives,powerTicks,started,ended,won,moveClock,invincibleUntil,stepCount;
  function key(x,y){return `${x},${y}`;}
  function reset(startNow=false){
    walls=new Set();pellets=new Map();
    map.forEach((line,y)=>[...line].forEach((tile,x)=>{if(tile==='#')walls.add(key(x,y));else if(tile==='.'||tile==='o')pellets.set(key(x,y),tile==='o');}));
    player={x:13,y:23,fromX:13,fromY:23,moveTime:0,dir:[0,0],next:[0,0]};
    ghosts=[{name:'Blinky',x:13,y:11,fromX:13,fromY:11,moveTime:0,color:'#ff3030',home:[13,11]},{name:'Pinky',x:13,y:14,fromX:13,fromY:14,moveTime:0,color:'#ff9ee7',home:[13,14]},{name:'Inky',x:12,y:14,fromX:12,fromY:14,moveTime:0,color:'#54d8ff',home:[12,14]},{name:'Clyde',x:15,y:14,fromX:15,fromY:14,moveTime:0,color:'#ff9c30',home:[15,14]}];
    score=0;lives=3;powerTicks=0;started=startNow;ended=false;won=false;moveClock=0;invincibleUntil=0;stepCount=0;
    document.getElementById('start').textContent=started?'NEW GAME':'START GAME';updateHud();draw();canvas.focus();
  }
  function updateHud(){scoreEl.textContent=score;livesEl.textContent=lives;if(powerTicks>0){const seconds=Math.ceil(powerTicks*220/1000);powerEl.textContent=powerTicks<=8?`POWER ENDING: ${seconds}s`:`POWER: ${seconds}s`;powerEl.className=powerTicks<=8?'ending':'';}else{powerEl.textContent='';powerEl.className='';}}
  function smoothPosition(from,to,start,duration,now){let delta=to-from;if(Math.abs(delta)>cols/2)return to;const t=Math.max(0,Math.min(1,(now-start)/duration));const eased=t*t*(3-2*t);return from+delta*eased;}
  function normalize(x,y){if(y===14&&x<0)x=cols-1;else if(y===14&&x>=cols)x=0;return [x,y];}
  function open(x,y,ghost=false){[x,y]=normalize(x,y);if(x<0||x>=cols||y<0||y>=rows||walls.has(key(x,y)))return false;const tile=map[y][x];return ghost||(tile!=='H'&&tile!=='-');}
  function setDirection(direction){player.next=direction;canvas.focus();}
  function movePlayer(now){
    player.fromX=player.x;player.fromY=player.y;player.moveTime=now;
    const [nx,ny]=player.next;
    if(open(player.x+nx,player.y+ny))player.dir=player.next;
    const [dx,dy]=player.dir;
    const [nextX,nextY]=normalize(player.x+dx,player.y+dy);if(open(nextX,nextY)){player.x=nextX;player.y=nextY;}
    const pellet=key(player.x,player.y);
    if(pellets.has(pellet)){if(pellets.get(pellet)){score+=50;powerTicks=32;}else score+=10;pellets.delete(pellet);}
    if(pellets.size===0){won=true;ended=true;}
  }
  function moveGhost(ghost,now){
    const options=[[0,-1],[1,0],[0,1],[-1,0]].filter(([dx,dy])=>{const [x,y]=normalize(ghost.x+dx,ghost.y+dy);return open(x,y,true);});
    if(!options.length)return;
    options.sort((a,b)=>{
      const da=Math.abs(ghost.x+a[0]-player.x)+Math.abs(ghost.y+a[1]-player.y);
      const db=Math.abs(ghost.x+b[0]-player.x)+Math.abs(ghost.y+b[1]-player.y);
      return (powerTicks>0?db-da:da-db)+(Math.random()-.5)*1.8;
    });
    const choice=options[0];ghost.fromX=ghost.x;ghost.fromY=ghost.y;ghost.moveTime=now;[ghost.x,ghost.y]=normalize(ghost.x+choice[0],ghost.y+choice[1]);
  }
  function tick(now){
    if(!started||ended||now-moveClock<220)return;
    moveClock=now;movePlayer(now);stepCount++;if(stepCount%2===0)ghosts.forEach(ghost=>moveGhost(ghost,now));
    if(now>invincibleUntil){
      const touched=ghosts.find(g=>g.x===player.x&&g.y===player.y);
      if(touched){
        if(powerTicks>0){score+=200;touched.x=touched.home[0];touched.y=touched.home[1];touched.fromX=touched.x;touched.fromY=touched.y;touched.moveTime=now;}
        else{lives--;player.x=13;player.y=23;player.fromX=13;player.fromY=23;player.moveTime=now;player.dir=[0,0];player.next=[0,0];invincibleUntil=now+1100;if(lives<=0)ended=true;}
      }
    }
    if(powerTicks>0)powerTicks--;updateHud();
  }
  function draw(){
    ctx.fillStyle='#000';ctx.fillRect(0,0,canvas.width,canvas.height);
    for(let y=0;y<rows;y++)for(let x=0;x<cols;x++){
      if(walls.has(key(x,y))){ctx.fillStyle='#172bba';ctx.fillRect(x*cell,y*cell,cell,cell);ctx.strokeStyle='#5265ff';ctx.lineWidth=2;ctx.strokeRect(x*cell+2,y*cell+2,cell-4,cell-4);}
      else if(map[y][x]==='-'){ctx.fillStyle='#ff9ee7';ctx.fillRect(x*cell,y*cell+cell*.42,cell,cell*.16);}
    }
    pellets.forEach((power,k)=>{const [x,y]=k.split(',').map(Number);ctx.fillStyle=power?'#fff3a3':'#ffe8a3';ctx.beginPath();ctx.arc(x*cell+cell/2,y*cell+cell/2,power?6:2.5,0,Math.PI*2);ctx.fill();});
    ghosts.forEach(g=>{
      const gx=smoothPosition(g.fromX,g.x,g.moveTime,440,performance.now()),gy=smoothPosition(g.fromY,g.y,g.moveTime,440,performance.now());const x=gx*cell,y=gy*cell;const flashing=powerTicks>0&&powerTicks<=8&&Math.floor(performance.now()/160)%2===0;ctx.fillStyle=powerTicks>0?(flashing?'#fff':'#3157e8'):g.color;ctx.beginPath();ctx.arc(x+cell/2,y+cell*.43,cell*.39,Math.PI,0);ctx.lineTo(x+cell*.9,y+cell*.9);ctx.lineTo(x+cell*.7,y+cell*.76);ctx.lineTo(x+cell*.5,y+cell*.9);ctx.lineTo(x+cell*.3,y+cell*.76);ctx.lineTo(x+cell*.1,y+cell*.9);ctx.closePath();ctx.fill();
      ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(x+cell*.38,y+cell*.4,cell*.12,0,Math.PI*2);ctx.arc(x+cell*.62,y+cell*.4,cell*.12,0,Math.PI*2);ctx.fill();ctx.fillStyle='#172bba';ctx.beginPath();ctx.arc(x+cell*.4,y+cell*.4,cell*.055,0,Math.PI*2);ctx.arc(x+cell*.64,y+cell*.4,cell*.055,0,Math.PI*2);ctx.fill();
    });
    const playerX=smoothPosition(player.fromX,player.x,player.moveTime,220,performance.now()),playerY=smoothPosition(player.fromY,player.y,player.moveTime,220,performance.now());const px=playerX*cell+cell/2,py=playerY*cell+cell/2;ctx.fillStyle='#ffe500';ctx.beginPath();ctx.arc(px,py,cell*.42,.22*Math.PI,1.78*Math.PI);ctx.lineTo(px,py);ctx.closePath();ctx.fill();
    if(!started||ended){ctx.fillStyle='rgba(0,0,0,.76)';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.textAlign='center';ctx.fillStyle='#ffe500';ctx.font='bold 34px system-ui';ctx.fillText(!started?'PAC-MAN':won?'YOU WIN':'GAME OVER',canvas.width/2,canvas.height/2-8);ctx.fillStyle='#fff';ctx.font='18px system-ui';ctx.fillText(!started?'Press START GAME to play':`Score: ${score}`,canvas.width/2,canvas.height/2+27);}
  }
  function frame(now){tick(now);draw();requestAnimationFrame(frame);}
  document.addEventListener('keydown',event=>{if(dirs[event.key]){event.preventDefault();setDirection(dirs[event.key]);}});
  [['up',[0,-1]],['right',[1,0]],['down',[0,1]],['left',[-1,0]]].forEach(([id,dir])=>document.getElementById(id).onclick=()=>setDirection(dir));
  document.getElementById('start').onclick=()=>reset(true);
  document.getElementById('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.querySelector('main').requestFullscreen();}catch(_){document.getElementById('fullscreen').textContent='Fullscreen unavailable';}};
  document.getElementById('exitFullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(window.parent.document.fullscreenElement)await window.parent.document.exitFullscreen();}catch(_){}};
  canvas.addEventListener('click',()=>canvas.focus());
  reset();requestAnimationFrame(frame);
})();
</script>
</body>
</html>"""
    components.html(game_html, height=850, scrolling=False)
# ## Mine Sweeper game UI and Python board logic
MINESWEEPER_FULLSCREEN_HTML = r"""<!doctype html><html><body style="margin:0;font-family:system-ui;background:transparent"><button id="fullscreen" style="padding:8px 14px;border:1px solid #64799e;border-radius:8px;background:#263653;color:white;font-weight:700;cursor:pointer">FULL SCREEN</button><button id="exitFullscreen" style="margin-left:8px;padding:8px 14px;border:1px solid #64799e;border-radius:8px;background:#743333;color:white;font-weight:700;cursor:pointer">SCREEN DEBUG</button><script>document.getElementById('fullscreen').onclick=async()=>{try{const doc=window.parent.document;if(doc.fullscreenElement){await doc.exitFullscreen();return;}const frame=window.frameElement;const target=frame.closest('[data-testid="stTabContent"]')||frame.closest('[data-testid="stVerticalBlock"]')||doc.documentElement;await target.requestFullscreen();}catch(_){document.getElementById('fullscreen').textContent='Fullscreen unavailable';}};document.getElementById('exitFullscreen').onclick=async()=>{try{const doc=window.parent.document;if(doc.fullscreenElement)await doc.exitFullscreen();else if(document.fullscreenElement)await document.exitFullscreen();}catch(_){}};</script></body></html>"""

# Draw and handle one Mine Sweeper board for the selected size and difficulty.
def render_minesweeper(difficulty: str, size: int):
    # Scale mine count and isolate each board by size and difficulty.
    density = {'Easy': 0.10, 'Medium': 0.17, 'Hard': 0.25}[difficulty]
    mine_count = min(size * size - 1, max(3, round(size * size * density)))
    state_key = f'minesweeper_{size}_{difficulty}'
    if state_key not in st.session_state:
        st.session_state[state_key] = {
            'mines': None,
            'adjacent_counts': None,
            'revealed': set(),
            'flags': set(),
            'status': 'ready',
            'start_menu_initialized': True,
            'round': 1,
        }
    state = st.session_state[state_key]
    if not state.get('start_menu_initialized'):
        if state['status'] == 'playing' and state['mines'] is None and not state['revealed']:
            state['status'] = 'ready'
        state['start_menu_initialized'] = True
        st.session_state[state_key] = state
    # Show the start screen before drawing an active board.
    components.html(MINESWEEPER_FULLSCREEN_HTML, height=48, scrolling=False)
    if state['status'] == 'ready':
        st.info(f'{size} x {size} grid with {mine_count} mines. Select Start Game when you are ready.')
        if st.button('Start Game', key=f'{state_key}_start_{state["round"]}'):
            state['status'] = 'playing'
            st.session_state[state_key] = state
            st.rerun()
        return

    control_col, flag_col = st.columns([1, 2])
    with control_col:
        if st.button('New board', key=f'{state_key}_new_{state["round"]}'):
            st.session_state[state_key] = {
                'mines': None,
                'adjacent_counts': None,
                'revealed': set(),
                'flags': set(),
                'status': 'ready',
                'start_menu_initialized': True,
                'round': state['round'] + 1,
            }
            st.rerun()
    with flag_col:
        flag_mode = st.checkbox('Flag mode', key=f'{state_key}_flag_mode')

    st.caption(f'{size} x {size} grid | {mine_count} mines | {difficulty} difficulty')
    if state['status'] == 'won':
        st.success('Board cleared! You found every safe square.')
    elif state['status'] == 'lost':
        st.error('Boom! You hit a mine. Start a new board to try again.')
    else:
        st.caption('Reveal every safe square. Turn on Flag mode to mark suspected mines.')

    # Build classic tile colors for covered, revealed, and mined cells.
    number_colors = {
        1: '#0000ff',
        2: '#008000',
        3: '#ff0000',
        4: '#000080',
        5: '#800000',
        6: '#008080',
        7: '#000000',
        8: '#808080',
    }
    cell_css = []
    for style_row in range(size):
        for style_col in range(size):
            style_cell = (style_row, style_col)
            style_mine = state['mines'] is not None and style_cell in state['mines']
            style_revealed = style_cell in state['revealed'] or (
                state['status'] in ('won', 'lost') and style_mine
            )
            if style_mine and style_cell in state['revealed']:
                text_color = '#ffffff'
                background = '#ff0000'
            elif style_revealed and style_mine:
                text_color = '#000000'
                background = '#c0c0c0'
            elif style_revealed:
                nearby = state['adjacent_counts'][style_cell]
                text_color = number_colors.get(nearby, '#000000')
                background = '#c0c0c0'
            else:
                text_color = '#000000'
                background = '#c0c0c0'

            if style_revealed:
                border = 'border: 1px solid #808080;'
            else:
                border = (
                    'border-top: 3px solid #ffffff; '
                    'border-left: 3px solid #ffffff; '
                    'border-right: 3px solid #808080; '
                    'border-bottom: 3px solid #808080;'
                )
            widget_key = f'{state_key}_r{state["round"]}_{style_row}_{style_col}'
            cell_css.append(
                f'.st-key-{widget_key} button {{ '
                f'background-color: {background} !important; '
                f'color: {text_color} !important; {border} '
                'border-radius: 0 !important; min-height: 2.6rem; '
                'padding: 0 !important; font-weight: bold; }'
            )
    st.markdown('<style>' + ''.join(cell_css) + '</style>', unsafe_allow_html=True)

    # Draw the grid and handle each cell click.
    for row in range(size):
        columns = st.columns(size, gap='small')
        for col in range(size):
            cell = (row, col)
            revealed = cell in state['revealed']
            is_mine = state['mines'] is not None and cell in state['mines']
            if is_mine and (revealed or state['status'] in ('won', 'lost')):
                label = '\U0001F4A3'
            elif revealed:
                count = state['adjacent_counts'][cell]
                label = str(count) if count else '\u00a0'
            elif cell in state['flags']:
                label = '\U0001F6A9'
            else:
                label = '\u00a0'

            with columns[col]:
                clicked = st.button(
                    label,
                    key=f'{state_key}_r{state["round"]}_{row}_{col}',
                    use_container_width=True,
                    disabled=state['status'] != 'playing',
                )
            if clicked:
                if flag_mode:
                    if cell in state['flags']:
                        state['flags'].remove(cell)
                    elif cell not in state['revealed']:
                        state['flags'].add(cell)
                elif cell not in state['flags'] and cell not in state['revealed']:
                    if state['mines'] is None:
                        state['mines'], state['adjacent_counts'] = create_minesweeper_board(
                            size, mine_count, cell
                        )
                    if cell in state['mines']:
                        state['revealed'].add(cell)
                        state['status'] = 'lost'
                    else:
                        reveal_minesweeper_cells(
                            cell,
                            state['mines'],
                            state['adjacent_counts'],
                            state['revealed'],
                            state['flags'],
                            size,
                        )
                        if len(state['revealed']) == size * size - mine_count:
                            state['status'] = 'won'
                st.session_state[state_key] = state
                st.rerun()
# ## Streamlit application setup and game selection
st.set_page_config(page_title="Game selections", page_icon="🎮")

st.title("Game selections")
game_tabs = st.tabs(['Number Guessing Game', 'Snake', 'Mine Sweeper', 'Space Invaders', 'Pac-Man'])

# ## Number Guessing Game tab
with game_tabs[0]:
    # Difficulty determines the number range and attempt limit.
    st.sidebar.header("Settings")

    difficulty = st.sidebar.selectbox(
        "Difficulty",
        ["Easy", "Normal", "Hard"],
        index=1,
    )

    attempt_limit_map = {
        #Fix: attempts limits tweaked to match difficulty.
        "Easy": 8,
        "Normal": 6,
        "Hard": 5,
    }
    attempt_limit = attempt_limit_map[difficulty]

    low, high = get_range_for_difficulty(difficulty)

    st.sidebar.caption(f"Range: {low} to {high}")
    st.sidebar.caption(f"Attempts allowed: {attempt_limit}")

    # Initialize or reset persistent state when difficulty changes.
    secret_is_outside_range = (
        "secret" in st.session_state
        and not low <= st.session_state.secret <= high
    )
    difficulty_changed = st.session_state.get("secret_difficulty") != difficulty

    #Fix: the secret number is now generated correctly based on the difficulty and range.
    if "secret" not in st.session_state or difficulty_changed or secret_is_outside_range:
        st.session_state.secret = random.randint(low, high)
        st.session_state.secret_difficulty = difficulty
        st.session_state.attempts = 0
        st.session_state.score = 0
        st.session_state.status = "playing"
        st.session_state.history = []

    if "attempts" not in st.session_state:
        #Fix: fixed attempts
        st.session_state.attempts = 0

    if "score" not in st.session_state:
        st.session_state.score = 0

    if "status" not in st.session_state:
        st.session_state.status = "playing"

    if "history" not in st.session_state:
        st.session_state.history = []

    # Present the current game state and collect the next guess.
    st.subheader("Make a guess")

    st.info(
        f"Guess a number between {low} and {high}. "
        f"Attempts left: {attempt_limit - st.session_state.attempts}"
    )

    with st.expander("Developer Debug Info"):
        st.write("Secret:", st.session_state.secret)
        st.write("Attempts:", st.session_state.attempts)
        st.write("Score:", st.session_state.score)
        st.write("Difficulty:", difficulty)
        st.write("History:", st.session_state.history)

    raw_guess = st.text_input(
        "Enter your guess:",
        key=f"guess_input_{difficulty}"
    )

    # Player actions: submit a guess, start a new game, or show hints.
    col1, col2, col3 = st.columns(3)
    with col1:
        submit = st.button("Submit Guess 🚀")
    with col2:
        new_game = st.button("New Game 🔁")
    with col3:
        show_hint = st.checkbox("Show hint", value=True)

    # Reset the current round before handling a submitted guess.
    if new_game:
        st.session_state.attempts = 0
        st.session_state.secret = random.randint(low, high)
        st.session_state.status = "playing"
        st.success("New game started.")
        st.rerun()

    if st.session_state.status != "playing":
        if st.session_state.status == "won":
            st.success("You already won. Start a new game to play again.")
        else:
            st.error("Game over. Start a new game to try again.")
        st.stop()

    # Compare the input, update score, and report win/loss state.
    if submit:
        st.session_state.attempts += 1

        ok, guess_int, err = parse_guess(raw_guess)

        if not ok:
            st.session_state.history.append(raw_guess)
            st.error(err)
        else:
            st.session_state.history.append(guess_int)

            if st.session_state.attempts % 2 == 0:
                secret = str(st.session_state.secret)
            else:
                secret = st.session_state.secret

            outcome, message = check_guess(guess_int, secret)

            if show_hint:
                st.warning(message)

            st.session_state.score = update_score(
                current_score=st.session_state.score,
                outcome=outcome,
                attempt_number=st.session_state.attempts,
            )

            if outcome == "Win":
                st.balloons()
                st.session_state.status = "won"
                st.success(
                    f"You won! The secret was {st.session_state.secret}. "
                    f"Final score: {st.session_state.score}"
                )
            else:
                if st.session_state.attempts >= attempt_limit:
                    st.session_state.status = "lost"
                    st.error(
                        f"Out of attempts! "
                        f"The secret was {st.session_state.secret}. "
                        f"Score: {st.session_state.score}"
                    )

    st.divider()

# ## Snake tab
with game_tabs[1]:
    # Difficulty tabs select the snake's movement interval.
    st.subheader('Snake')
    st.caption('Eat fruit to grow longer. Avoid the walls and your tail.')
    difficulty_tabs = st.tabs(['Easy', 'Medium', 'Hard'])
    difficulty_settings = [
        (190, 'Beginner speed'),
        (115, 'Normal speed'),
        (70, 'Fast expert speed'),
    ]
    for difficulty_tab, (speed_ms, description) in zip(difficulty_tabs, difficulty_settings):
        with difficulty_tab:
            st.caption(f'{description} · Eat fruit to grow and avoid collisions.')
            render_snake_game(speed_ms)

# ## Mine Sweeper tab
with game_tabs[2]:
    # Select board size, then choose a mine density.
    st.subheader('Mine Sweeper')
    grid_size = st.selectbox(
        'Grid size',
        options=[6, 8, 10, 12],
        format_func=lambda size: f'{size} × {size}',
        index=1,
        key='minesweeper_grid_size',
    )
    st.caption('Choose a board size, then select a difficulty. Harder settings add more mines.')
    minesweeper_difficulty_tabs = st.tabs(['Easy', 'Medium', 'Hard'])
    for difficulty_tab, difficulty in zip(
        minesweeper_difficulty_tabs,
        ['Easy', 'Medium', 'Hard'],
    ):
        with difficulty_tab:
            render_minesweeper(difficulty, grid_size)
# ## Space Invaders tab
with game_tabs[3]:
    st.subheader('Space Invaders')
    st.caption('Move your ship, shoot the invaders, and survive each wave.')
    render_space_invaders()
# ## Pac-Man tab
with game_tabs[4]:
    st.subheader('Pac-Man')
    st.caption('Collect the pellets, use power pellets, and avoid or chase the ghosts.')
    render_pacman()