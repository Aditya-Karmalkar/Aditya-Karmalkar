(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const canvas = $('game'), ctx = canvas.getContext('2d');
  const W=canvas.width,H=canvas.height,TW=90,TH=44,OX=435,OY=154;
  const sprite=new Image();sprite.src='assets/patch-sprites.png';
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const sectors=[
    {name:'Interface Lab',short:'Interface',accent:'#7dfad1',copy:'Mithub brings branches, reviews and visual version history to creative files.',project:'Mithub',url:'https://github.com/Aditya-Karmalkar/Mithub',
     map:['..........','..##......','.....#....','..#..#....','..#.......','....###...','..........','..........'],start:[0,0],cores:[[4,0],[1,5],[8,4]],exit:[9,7],hazards:[[[7,1],[8,1],[9,1],[8,1]],[[5,6],[6,6],[7,6],[6,6]]]},
    {name:'Intelligence Core',short:'Intelligence',accent:'#aca1ff',copy:'AI-powered products transform user intent and structured data into usable interfaces.',project:'Becomes',url:'https://becomesweb.vercel.app/',
     map:['..........','...##.....','......#...','.#....#...','.#........','...###....','..........','..........'],start:[0,7],cores:[[0,1],[5,3],[9,6]],exit:[9,0],hazards:[[[3,2],[4,2],[5,2],[4,2]],[[7,6],[8,6],[8,5],[8,6]],[[7,1],[8,1],[9,1],[8,1]]]},
    {name:'Cloud Frontier',short:'Cloud',accent:'#71dbff',copy:'Reliable products need secure infrastructure, thoughtful automation and real-world impact.',project:'Mapify OS',url:'https://github.com/Aditya-Karmalkar/MapifyOS',
     map:['..........','..#...#...','..#...#...','....#.....','....#.....','.#........','.#....##..','..........'],start:[0,0],cores:[[0,7],[5,1],[9,4]],exit:[9,7],hazards:[[[3,0],[4,0],[5,0],[4,0]],[[2,6],[3,6],[4,6],[3,6]],[[7,3],[8,3],[9,3],[8,3]]]}
  ];
  let state='ready',stage=0,points=0,life=3,best=0,p=[0,0],from=[0,0],to=[0,0],movedAt=-250,cores=[],hazards=[],lastTick=0,invincibleUntil=0,lastMove=0,clock=0;
  try{best=Number(localStorage.getItem('patch-quest-best')||0)||0;}catch{}
  $('best').textContent=best;
  const same=(a,b)=>a[0]===b[0]&&a[1]===b[1];
  const pos=(x,y)=>[OX+(x-y)*TW/2,OY+(x+y)*TH/2];
  const sector=()=>sectors[stage];
  const update=msg=>{
    const s=sector();$('sector').textContent='Sector 0'+(stage+1)+' / '+s.short;
    $('progress').textContent=(3-cores.length)+' / 3 cores';
    $('score').textContent=points;$('lives').textContent=Array.from({length:life},()=>'●').join(' ')||'—';
    $('meter').style.width=(100*(3-cores.length)/3)+'%';
    $('mission-title').textContent=s.name;$('mission-copy').textContent=s.copy;
    $('mission-link').textContent='Explore '+s.project+' ↗';$('mission-link').href=s.url;
    if(msg)$('status').textContent=msg;
    if(points>best){best=points;$('best').textContent=best;try{localStorage.setItem('patch-quest-best',best);}catch{}}
  };
  const init=(n)=>{
    stage=n;const s=sector();p=s.start.slice();from=p.slice();to=p.slice();movedAt=-1000;
    cores=s.cores.map(a=>a.slice());hazards=s.hazards.map(a=>({route:a,step:0}));
    lastTick=performance.now();invincibleUntil=lastTick+1400;
    update('Find all three data cores.');
  };
  const modal=(title,copy,button)=>{
    $('overlay-title').textContent=title;$('overlay-text').textContent=copy;$('start').textContent=button;$('overlay').hidden=false;
  };
  const start=()=>{
    if(state==='cleared'){init(stage+1);}
    else{points=0;life=3;init(0);}
    state='playing';$('overlay').hidden=true;canvas.focus({preventScroll:true});update('Quest active. Collect every core.');
  };
  const hurt=(now)=>{
    if(now<invincibleUntil||state!=='playing')return;
    life--;if(life<=0){life=0;state='lost';update('Quest ended. Try again.');modal('Connection lost.','Patch ran into too many sentries. Give the quest another try.','Try again');return;}
    p=sector().start.slice();from=p.slice();to=p.slice();movedAt=now-300;invincibleUntil=now+1900;update('Sentry collision — Patch respawned.');
  };
  function check(now){
    if(hazards.some(h=>same(h.route[h.step],p))){hurt(now);if(state!=='playing')return;}
    const i=cores.findIndex(c=>same(c,p));if(i!==-1){cores.splice(i,1);points+=100;update(cores.length?'Core collected!':'All cores collected. Find the exit portal.');}
    if(same(p,sector().exit)){
      if(cores.length){update('Portal locked until all cores are collected.');return;}
      points+=250;
      if(stage===sectors.length-1){state='won';update('All sectors completed!');modal('Mission complete!','You cleared every sector and unlocked the developer world. Score: '+points+'.','Play again');}
      else{state='cleared';update('Sector complete!');modal('Sector cleared.','You unlocked '+sector().project+'. The next sector is ready.','Next sector');}
    }
  }
  const dirs={up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};
  function move(dir,now=performance.now()){
    if(state!=='playing'||now-lastMove<90)return;
    const [dx,dy]=dirs[dir],next=[p[0]+dx,p[1]+dy],map=sector().map;
    if(next[1]<0||next[1]>=map.length||next[0]<0||next[0]>=map[0].length||map[next[1]][next[0]]==='#')return;
    from=p.slice();p=next;to=next.slice();movedAt=now;lastMove=now;check(now);
  }
  const keys={ArrowUp:'up',KeyW:'up',ArrowDown:'down',KeyS:'down',ArrowLeft:'left',KeyA:'left',ArrowRight:'right',KeyD:'right'};
  const held=new Set();
  addEventListener('keydown',e=>{if(keys[e.code]&&state==='playing'){e.preventDefault();if(!held.has(e.code))move(keys[e.code]);held.add(e.code);}});
  addEventListener('keyup',e=>held.delete(e.code));addEventListener('blur',()=>held.clear());
  document.querySelectorAll('[data-dir]').forEach(b=>{let timer;b.addEventListener('pointerdown',e=>{e.preventDefault();b.setPointerCapture(e.pointerId);clearInterval(timer);move(b.dataset.dir);timer=setInterval(()=>move(b.dataset.dir),140)});for(const e of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(e,()=>clearInterval(timer))});
  $('start').addEventListener('click',()=>{held.clear();start()});$('restart').addEventListener('click',()=>{held.clear();state='ready';points=0;life=3;init(0);modal('Ready to launch?','Collect every core, then reach the green portal.','Start quest')});
  const poly=(points,fill,stroke)=>{ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke()}};
  function ellipse(x,y,rx,ry,fill,stroke,width=1){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke()}}
  function tile(x,y,blocked){
    let [X,Y]=pos(x,y),a=[X,Y-TH/2],b=[X+TW/2,Y],c=[X,Y+TH/2],d=[X-TW/2,Y];
    poly([d,c,[c[0],c[1]+10],[d[0],d[1]+10]],'#121e32','#20324b');
    poly([c,b,[b[0],b[1]+10],[c[0],c[1]+10]],'#0d172b','#20324b');
    poly([a,b,c,d],blocked?'#19283b':(x+y)%2?'#17273b':'#1a2d42','#35465e');
    if(blocked){const h=42,bh=[b[0],b[1]-h],ch=[c[0],c[1]-h],dh=[d[0],d[1]-h],ah=[a[0],a[1]-h];
      poly([d,c,ch,dh],'#24384e','#42536e');poly([c,b,bh,ch],'#18283e','#354967');poly([ah,bh,ch,dh],'#354960','#61718a');
      ctx.fillStyle='#536f88';ctx.fillRect(X-11,Y-h-1,22,2);
    }
  }
  function coreAt(x,y,now){let [X,Y]=pos(x,y),bob=reduce?0:Math.sin(now/220+x)*4;ellipse(X,Y+7,21,8,'#0b1429','#4f9c8b');ctx.save();ctx.shadowColor=sector().accent;ctx.shadowBlur=17;const Y2=Y-21+bob;poly([[X,Y2-19],[X+13,Y2],[X,Y2+18],[X-13,Y2]],'#7dfad1','#d8fff3');poly([[X,Y2-19],[X+13,Y2],[X,Y2+18]],'#36a99a');ctx.restore();}
  function portalAt(x,y,now){let [X,Y]=pos(x,y),open=!cores.length;const col=open?sector().accent:'#526981';ellipse(X,Y+6,33,13,'#0c1726',col,2);ellipse(X,Y-16,25,36,null,col,3);ellipse(X,Y-16,18,28,null,open?'#e1fff4':'#31445b',1);if(open){let a=reduce?1:now/550;ellipse(X+Math.cos(a)*24,Y-16+Math.sin(a)*35,3,3,'#e8fff7');}ctx.fillStyle=col;ctx.font='700 11px system-ui';ctx.textAlign='center';ctx.fillText(open?'EXIT':'LOCKED',X,Y+30);}
  function bugAt(x,y,now){let [X,Y]=pos(x,y),b=reduce?0:Math.sin(now/180+x)*3;ellipse(X,Y+7,21,7,'#0b1429','#55364d');ctx.save();ctx.shadowColor='#ff6b99';ctx.shadowBlur=13;ellipse(X,Y-16+b,20,12,'#29192d','#ff7ca3',2);ellipse(X,Y-16+b,9,6,'#ff8baa');ctx.restore();ctx.strokeStyle='#b7527d';ctx.lineWidth=2;[[X-29,Y-8],[X+29,Y-8]].forEach(([a,b2])=>{ctx.beginPath();ctx.moveTo(X,Y-16+b);ctx.lineTo(a,b2);ctx.stroke()});}
  function robotAt(x,y,now){let [X,Y]=pos(x,y);ellipse(X,Y+6,23,9,'#071321aa','#4f6a72',1);if(now<invincibleUntil&&Math.floor(now/130)%2===0&&!reduce)ctx.globalAlpha=.65;const walking=now-movedAt<230,frame=walking&&!reduce?Math.floor(now/75)%8:0;if(sprite.complete&&sprite.naturalWidth){const sw=sprite.naturalWidth/4,sh=sprite.naturalHeight/2;ctx.drawImage(sprite,frame%4*sw,Math.floor(frame/4)*sh,sw,sh,X-64,Y-106,128,128);}else{ellipse(X,Y-35,21,25,'#dce9ee','#7dfad1',2);ellipse(X,Y-40,13,8,'#102538','#7dfad1');}ctx.globalAlpha=1;}
  function background(now){let g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#111c32');g.addColorStop(1,'#070c17');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
    const glow=ctx.createRadialGradient(W*.55,H*.5,20,W*.55,H*.5,500);glow.addColorStop(0,'#173e483d');glow.addColorStop(1,'#00000000');ctx.fillStyle=glow;ctx.fillRect(0,0,W,H);
    ctx.strokeStyle='#273b5335';ctx.lineWidth=1;for(let z=-700;z<1200;z+=80){ctx.beginPath();ctx.moveTo(z,630);ctx.lineTo(z+630,0);ctx.stroke();}for(let y=40;y<H;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke()}
    ctx.fillStyle='#7184a266';for(let i=0;i<32;i++){let x=(i*177+27)%960,y=(i*37+29)%125;ctx.fillRect(x,y,2,2)}ctx.fillStyle='#b4c0d7';ctx.font='600 12px system-ui';ctx.textAlign='left';ctx.fillText('PATCH / SECTOR '+(stage+1),24,34);ctx.fillStyle=sector().accent;ctx.fillRect(24,45,65,2);
  }
  function draw(now){clock=now;if(state==='playing'){const first=held.values().next();if(!first.done)move(keys[first.value],now);if(now-lastTick>1150){lastTick=now;hazards.forEach(h=>h.step=(h.step+1)%h.route.length);check(now);}}
    background(now);
    const map=sector().map;
    const duration=reduce?1:150;let t=Math.min(1,Math.max(0,(now-movedAt)/duration));t=t*t*(3-2*t);
    const renderP=[from[0]+(to[0]-from[0])*t,from[1]+(to[1]-from[1])*t];
    const items=[];
    for(let y=0;y<map.length;y++)for(let x=0;x<map[0].length;x++)items.push({x,y,type:map[y][x]==='#'?'wall':'floor'});
    items.sort((a,b)=>a.x+a.y-b.x-b.y).forEach(a=>tile(a.x,a.y,a.type==='wall'));
    const actors=cores.map(([x,y])=>({x,y,kind:'core'}));
    hazards.forEach(h=>actors.push({x:h.route[h.step][0],y:h.route[h.step][1],kind:'bug'}));
    actors.push({x:sector().exit[0],y:sector().exit[1],kind:'portal'},{x:renderP[0],y:renderP[1],kind:'robot'});
    actors.sort((a,b)=>a.x+a.y-b.x-b.y).forEach(a=>({core:coreAt,bug:bugAt,portal:portalAt,robot:robotAt}[a.kind])(a.x,a.y,now));
    requestAnimationFrame(draw);
  }
  init(0);requestAnimationFrame(draw);
})();
