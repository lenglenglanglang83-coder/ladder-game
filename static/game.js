const $ = id => document.getElementById(id);
let setup, players = [], current = 0, started = false;
let moves = 0, pendingCard = null, phase = "idle";
const diceFaces = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"];
const colors = ["#172d50", "#e45a43", "#8355bd", "#159b91"];
const icons = {law:"⚖", ethics:"✓", attack:"⚠", defense:"▣", recovery:"☁"};
const keys = ["law", "ethics", "attack", "defense", "recovery"];
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

async function init() {
  setup = await (await fetch("/api/setup")).json();
  drawLegend(); drawBoard(); renderLeaderboard(setup.leaderboard);
}
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function drawLegend() {
  $("legend").innerHTML = keys.map(k => `<span style="background:${setup.categories[k].color}">${icons[k]} ${setup.categories[k].name}</span>`).join("");
}
function boardOrder() {
  const arr = [];
  // Square 1 starts at the bottom-left; each row reverses direction.
  for (let row=9; row>=0; row--) {
    let nums = Array.from({length:10}, (_,i)=>row*10+i+1);
    if (row % 2 === 1) nums.reverse();
    arr.push(...nums);
  }
  return arr;
}
function squarePoint(n) {
  const r=Math.floor((n-1)/10);
  const c=r%2===0 ? (n-1)%10 : 9-((n-1)%10);
  return {x:c*100+50,y:(9-r)*100+50};
}
function drawBoardLinks() {
  let out = `<defs>
    <linearGradient id="ladderGradient" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fff2a8"/><stop offset="55%" stop-color="#e9a52e"/><stop offset="100%" stop-color="#a65c13"/></linearGradient>
    <linearGradient id="snakeGradient" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#65e6a3"/><stop offset="50%" stop-color="#159b72"/><stop offset="100%" stop-color="#07523e"/></linearGradient>
    <filter id="artGlow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>`;
  Object.entries(setup.ladders).forEach(([a,b]) => {
    const p=squarePoint(+a), q=squarePoint(+b), dx=q.x-p.x, dy=q.y-p.y, len=Math.hypot(dx,dy);
    const px=-dy/len*13, py=dx/len*13;
    out += `<g class="ladder-art" filter="url(#artGlow)">
      <line x1="${p.x+px}" y1="${p.y+py}" x2="${q.x+px}" y2="${q.y+py}"/>
      <line x1="${p.x-px}" y1="${p.y-py}" x2="${q.x-px}" y2="${q.y-py}"/>`;
    for(let t=.1;t<.95;t+=.14) {
      const x=p.x+dx*t, y=p.y+dy*t;
      out += `<line x1="${x+px}" y1="${y+py}" x2="${x-px}" y2="${y-py}"/>`;
    }
    out += `</g>`;
  });
  Object.entries(setup.snakes).forEach(([a,b],i) => {
    const p=squarePoint(+a), q=squarePoint(+b);
    const dx=q.x-p.x, dy=q.y-p.y, dist=Math.hypot(dx,dy);
    const bend=(i%2===0?1:-1)*Math.min(95,dist*.23);
    const nx=-dy/dist, ny=dx/dist;
    const c1x=p.x+dx*.28+nx*bend, c1y=p.y+dy*.28+ny*bend;
    const c2x=p.x+dx*.72-nx*bend, c2y=p.y+dy*.72-ny*bend;
    const path=`M ${p.x} ${p.y} C ${c1x} ${c1y}, ${c2x} ${c2y}, ${q.x} ${q.y}`;
    const headAngle=Math.atan2(dy,dx)*180/Math.PI;
    out += `<g class="snake-art">
      <path class="snake-shadow" d="${path}"/>
      <path class="snake-body" d="${path}"/>
      <path class="snake-belly" d="${path}"/>
      <path class="snake-scales" d="${path}"/>
      <g transform="translate(${p.x} ${p.y}) rotate(${headAngle})">
        <ellipse class="snake-head" cx="0" cy="0" rx="24" ry="19"/>
        <ellipse class="snake-cheek" cx="13" cy="8" rx="9" ry="7"/>
        <ellipse class="snake-eye-white" cx="-7" cy="-9" rx="6" ry="7"/>
        <ellipse class="snake-eye-white" cx="8" cy="-9" rx="6" ry="7"/>
        <circle class="snake-pupil" cx="-5" cy="-8" r="2.5"/>
        <circle class="snake-pupil" cx="10" cy="-8" r="2.5"/>
        <circle class="snake-nostril" cx="17" cy="1" r="1.7"/>
        <path class="snake-smile" d="M 4 10 Q 13 15 21 8"/>
        <path class="snake-tongue" d="M 20 13 Q 31 16 37 11 M 32 13 L 38 7 M 32 13 L 39 17"/>
      </g>
      <g transform="translate(${q.x} ${q.y})">
        <path class="snake-tail" d="M -8 -5 Q 0 0 9 0 Q 0 5 -8 5 Z"/>
      </g>
    </g>`;
  });
  $("boardOverlay").innerHTML=out;
}
function drawBoard() {
  const board=$("board"); board.innerHTML="";
  boardOrder().forEach(n=>{
    const cat=setup.board_categories[n], tile=document.createElement("div");
    tile.className="tile"+(n===1?" start":"")+(n===100?" finish":"");
    tile.dataset.square=n; tile.style.background=setup.categories[cat].color;
    tile.innerHTML=`<span class="num">${n}</span><span class="tile-icon">${icons[cat]}</span>`;
    board.appendChild(tile);
  });
  drawBoardLinks(); renderTokens();
}
function renderTokens() {
  document.querySelectorAll(".token").forEach(x=>x.remove());
  players.forEach((p,i)=>{
    const tile=document.querySelector(`[data-square="${p.pos}"]`);
    if(tile) {
      const token=document.createElement("span");
      token.className=`token t${i%4}`+(started&&i===current?" active-token":"");
      token.textContent=p.name.slice(0,1).toUpperCase();
      tile.appendChild(token);
    }
  });
  $("players").innerHTML=players.map((p,i)=>`<div class="player-row ${i===current&&started?"active":""}">
    <div class="player-left"><i class="dot" style="background:${colors[i%4]}"></i><b>${escapeHtml(p.name)}</b></div>
    <span class="player-position">Square ${p.pos}</span></div>`).join("") || '<p class="board-note">Add at least one player.</p>';
  $("turnLabel").textContent=started?`${players[current].name}'s turn`:"Ready to play";
}
function setStatus(title, text) {
  $("questionTitle").textContent=title;
  $("questionText").textContent=text;
}
$("addPlayer").onclick=()=>{
  const name=$("playerName").value.trim();
  if(!name||players.length>=4||started) return;
  players.push({name,pos:1}); $("playerName").value=""; renderTokens();
};
$("playerName").addEventListener("keydown",e=>{if(e.key==="Enter")$("addPlayer").click();});

$("startGame").onclick=()=>{
  if(players.length<2){alert("Add at least two players to play.");return;}
  started=true; current=0; moves=0; phase="starting"; pendingCard=null;
  players.forEach(p=>p.pos=1);
  $("rollBtn").disabled=false; $("choices").hidden=true; $("feedback").textContent="";
  $("diceStatus").textContent="Starting round: every player rolls once.";
  setStatus("Starting rolls!","Each player rolls once to leave the starting point. No questions yet.");
  renderTokens();
};
$("newGameTop").onclick=resetGame;
function resetGame() {
  started=false; phase="idle"; pendingCard=null; current=0; moves=0;
  players.forEach(p=>p.pos=1);
  $("rollBtn").disabled=true; $("dice").textContent="⚄"; $("dice").classList.remove("rolling");
  $("diceStatus").textContent="Add players, then start.";
  $("choices").hidden=true; $("feedback").textContent="";
  setStatus("Ready for a challenge?","Each player rolls once in the starting round. Questions begin after everyone has rolled.");
  renderTokens();
}
async function rollAnimation() {
  $("dice").classList.add("rolling");
  for(let i=0;i<14;i++){
    $("dice").textContent=diceFaces[Math.floor(Math.random()*6)];
    await sleep(75);
  }
  const result=Math.floor(Math.random()*6)+1;
  $("dice").textContent=diceFaces[result-1];
  $("dice").classList.remove("rolling");
  return result;
}
async function animateMovement(player, roll) {
  const target=Math.min(100,player.pos+roll);
  $("diceStatus").textContent=`${player.name} rolled ${roll}. Moving...`;
  for(let sq=player.pos+1;sq<=target;sq++){
    player.pos=sq; renderTokens(); await sleep(210);
  }
  if(setup.ladders[player.pos]){
    const end=Number(setup.ladders[player.pos]);
    $("diceStatus").textContent=`🪜 ${player.name} climbs the ladder!`;
    await sleep(350); player.pos=end; renderTokens(); await sleep(550);
  } else if(setup.snakes[player.pos]){
    const end=Number(setup.snakes[player.pos]);
    $("diceStatus").textContent=`🐍 ${player.name} slides down the snake!`;
    await sleep(350); player.pos=end; renderTokens(); await sleep(550);
  }
  return player.pos===100;
}
async function takeRoll() {
  if(!started || (phase!=="starting" && phase!=="move")) return;
  const rollPhase=phase, player=players[current];
  $("rollBtn").disabled=true;
  $("diceStatus").textContent=`${player.name} is rolling...`;
  const roll=await rollAnimation();
  moves++;
  const won=await animateMovement(player,roll);
  if(won){win(player);return;}
  if(rollPhase==="starting"){
    current++;
    if(current>=players.length){
      current=0; phase="question";
      $("diceStatus").textContent="Starting round complete. Back to Player 1!";
      renderTokens();
      await showQuestion();
    } else {
      $("diceStatus").textContent=`Starting roll complete. Next: ${players[current].name}.`;
      renderTokens(); $("rollBtn").disabled=false;
    }
  } else {
    nextPlayer();
  }
}
$("rollBtn").onclick=takeRoll;

async function showQuestion() {
  if(!started)return;
  phase="question"; pendingCard=null;
  $("rollBtn").disabled=true; $("choices").hidden=true; $("feedback").textContent="";
  $("categoryTag").textContent="YOUR TURN";
  setStatus(`${players[current].name}, answer your card!`,"Loading question...");
  renderTokens();
  const category=setup.board_categories[players[current].pos];
  try{
    const response=await fetch(`/api/card/${category}`);
    pendingCard=await response.json();
    $("categoryTag").textContent=pendingCard.category.toUpperCase();
    $("categoryTag").style.background=setup.categories[category].color;
    $("cardCount").textContent=`Player ${current+1} • Choose A, B, C, or D`;
    setStatus(`${players[current].name}'s question`,pendingCard.question);
    const letters=["A","B","C","D"];
    $("choices").innerHTML=pendingCard.choices.map((choice,i)=>
      `<button type="button" class="choice" data-choice="${i}"><b>${letters[i]}.</b> ${escapeHtml(choice)}</button>`
    ).join("");
    $("choices").hidden=false;
    $("choices").querySelectorAll("button").forEach(btn=>{
      btn.onclick=()=>checkAnswer(Number(btn.dataset.choice));
    });
  }catch(e){
    setStatus("Question unavailable","Please refresh the page and try again.");
  }
}
function checkAnswer(index) {
  if(!pendingCard||phase!=="question")return;
  if(index===pendingCard.correct){
    $("feedback").textContent=`Correct, ${players[current].name}! You earned one dice roll.`;
    $("feedback").className="feedback good";
    $("choices").hidden=true; pendingCard=null; phase="move";
    $("rollBtn").disabled=false;
    $("diceStatus").textContent=`${players[current].name} can now roll.`;
    setStatus("Correct answer!","Roll once to move. After your move, the next player gets their question.");
  }else{
    $("feedback").textContent=`Incorrect! No movement and no dice roll. Turn passes to the next player.`;
    $("feedback").className="feedback bad";
    $("choices").hidden=true; pendingCard=null;
    nextPlayer();
  }
}
async function nextPlayer() {
  current=(current+1)%players.length; phase="question";
  $("rollBtn").disabled=true;
  $("diceStatus").textContent=`Next turn: ${players[current].name}.`;
  renderTokens();
  await showQuestion();
}
function win(player) {
  started=false; phase="idle"; pendingCard=null; $("rollBtn").disabled=true;
  $("winnerTitle").textContent=`${player.name} wins!`;
  $("winnerDesc").textContent=`You reached square 100 in ${moves} total dice rolls. Your score has been added to the leaderboard.`;
  $("winnerModal").hidden=false;
  fetch("/api/score",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:player.name,moves})})
    .then(r=>r.json()).then(data=>renderLeaderboard(data.leaderboard));
}
$("closeWinner").onclick=()=>{$("winnerModal").hidden=true;resetGame();};
function renderLeaderboard(rows) {
  $("leaderboard").innerHTML=rows.length
    ? rows.map((r,i)=>`<li><b>${i+1}. ${escapeHtml(r.name)}</b><span>${r.moves} rolls</span></li>`).join("")
    : "<li>No scores yet. Be the first winner!</li>";
}

// Original synthesized background loop. Browsers require a user tap before audio can start.
let musicOn = false;
let audioCtx = null;
let musicTimer = null;
let musicStep = 0;
let masterGain = null;
const melody = [523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.00, 698.46,
                523.25, 659.25, 783.99, 987.77, 880.00, 783.99, 659.25, 587.33];
function playMusicNote() {
  if (!audioCtx || !masterGain || !musicOn) return;
  const now = audioCtx.currentTime;
  const freq = melody[musicStep % melody.length];
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(freq, now);
  gain.gain.setValueAtTime(0.0001, now);
  gain.gain.exponentialRampToValueAtTime(0.035, now + 0.025);
  gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.28);
  osc.connect(gain); gain.connect(masterGain);
  osc.start(now); osc.stop(now + 0.30);

  // A soft bass note every other beat gives the loop a light game-like feel.
  if (musicStep % 2 === 0) {
    const bass = audioCtx.createOscillator();
    const bassGain = audioCtx.createGain();
    bass.type = "sine";
    bass.frequency.setValueAtTime(freq / 2, now);
    bassGain.gain.setValueAtTime(0.0001, now);
    bassGain.gain.exponentialRampToValueAtTime(0.025, now + 0.02);
    bassGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.34);
    bass.connect(bassGain); bassGain.connect(masterGain);
    bass.start(now); bass.stop(now + 0.36);
  }
  musicStep++;
}
async function toggleMusic() {
  if (!musicOn) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      $("musicBtn").textContent = "♫ Audio unavailable";
      return;
    }
    audioCtx = audioCtx || new AudioContextClass();
    if (audioCtx.state === "suspended") await audioCtx.resume();
    masterGain = masterGain || audioCtx.createGain();
    masterGain.gain.value = 0.55;
    masterGain.connect(audioCtx.destination);
    musicOn = true;
    musicStep = 0;
    playMusicNote();
    musicTimer = window.setInterval(playMusicNote, 300);
    $("musicBtn").textContent = "♫ Music: On";
    $("musicBtn").classList.add("music-on");
    $("musicBtn").setAttribute("aria-pressed", "true");
  } else {
    musicOn = false;
    if (musicTimer) window.clearInterval(musicTimer);
    musicTimer = null;
    if (masterGain && audioCtx) {
      masterGain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.04);
    }
    $("musicBtn").textContent = "♫ Music: Off";
    $("musicBtn").classList.remove("music-on");
    $("musicBtn").setAttribute("aria-pressed", "false");
  }
}
$("musicBtn").addEventListener("click", toggleMusic);


init();


// QR sharing: generates a QR code for the exact URL currently open in the browser.
const shareModal = $("shareModal");
$("shareQrBtn").addEventListener("click", () => {
  const gameUrl = window.location.href;
  $("shareUrl").textContent = gameUrl;
  const qrBox = $("shareQrCode");
  qrBox.innerHTML = "";
  if (window.QRCode) {
    new QRCode(qrBox, {
      text: gameUrl,
      width: 220,
      height: 220,
      colorDark: "#172d50",
      colorLight: "#ffffff",
      correctLevel: QRCode.CorrectLevel.H
    });
  } else {
    qrBox.textContent = "QR generator unavailable. Use Copy game link instead.";
  }
  shareModal.hidden = false;
});
$("closeShare").addEventListener("click", () => { shareModal.hidden = true; });
shareModal.addEventListener("click", event => {
  if (event.target === shareModal) shareModal.hidden = true;
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && !shareModal.hidden) shareModal.hidden = true;
});
$("copyGameLink").addEventListener("click", async () => {
  const button = $("copyGameLink");
  try {
    await navigator.clipboard.writeText(window.location.href);
    button.textContent = "Link copied!";
  } catch (error) {
    const field = document.createElement("textarea");
    field.value = window.location.href;
    document.body.appendChild(field);
    field.select();
    const copied = document.execCommand("copy");
    field.remove();
    button.textContent = copied ? "Link copied!" : "Copy failed — select the link above";
  }
  window.setTimeout(() => { button.textContent = "Copy game link"; }, 2200);
});
