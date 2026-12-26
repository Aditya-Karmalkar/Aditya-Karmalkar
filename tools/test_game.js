const fs=require('fs'),vm=require('vm'),assert=require('assert');
let now=0,raf,allListeners={};const els={};
const ctx=new Proxy({}, {get(t,k){ if(k==='createLinearGradient'||k==='createRadialGradient')return()=>({addColorStop(){}});return t[k]??(()=>{});},set(t,k,v){t[k]=v;return true}});
function el(id){return els[id]||(els[id]={id,textContent:'',hidden:false,style:{},listeners:{},addEventListener(k,f){this.listeners[k]=f},focus(){},getContext(){return ctx},width:960,height:640});}
const document={getElementById:el,querySelectorAll(){return []}};
const mock={document,matchMedia:()=>({matches:false}),Image:class {constructor(){this.complete=false;this.naturalWidth=0}},localStorage:{getItem:()=>null,setItem(){}},performance:{now:()=>now},requestAnimationFrame:f=>raf=f,addEventListener:(k,f)=>allListeners[k]=f,console,Math,Set,Array,Date,setInterval:()=>0,clearInterval(){},window:{}};
vm.createContext(mock);vm.runInContext(fs.readFileSync(require('path').join(__dirname,'../docs/game.js'),'utf8'),mock);
function tick(ms){now+=ms;raf(now)}
function key(code){tick(135);allListeners.keydown({code,preventDefault(){}});allListeners.keyup({code});tick(135)}
const maps=[
[['..........','..##......','.....#....','..#..#....','..#.......','....###...','..........','..........'],[0,0],[[4,0],[1,5],[8,4]],[9,7],[[7,1],[8,1],[9,1],[5,6],[6,6],[7,6]]],
[['..........','...##.....','......#...','.#....#...','.#........','...###....','..........','..........'],[0,7],[[0,1],[5,3],[9,6]],[9,0],[[3,2],[4,2],[5,2],[7,6],[8,6],[8,5],[7,1],[8,1],[9,1]]],
[['..........','..#...#...','..#...#...','....#.....','....#.....','.#........','.#....##..','..........'],[0,0],[[0,7],[5,1],[9,4]],[9,7],[[3,0],[4,0],[5,0],[2,6],[3,6],[4,6],[7,3],[8,3],[9,3]]]
];
function path(grid,start,target,avoid){let q=[[start,[]]],seen=new Set([start.join(',')]);let bad=new Set(avoid.map(p=>p.join(',')));while(q.length){let [p,a]=q.shift();if(p.join(',')===target.join(','))return a;for(let [dx,dy,k] of [[1,0,'ArrowRight'],[-1,0,'ArrowLeft'],[0,1,'ArrowDown'],[0,-1,'ArrowUp']]){let x=p[0]+dx,y=p[1]+dy,c=x+','+y;if(y>=0&&y<grid.length&&x>=0&&x<grid[0].length&&grid[y][x]!=='#'&&!bad.has(c)&&!seen.has(c)){seen.add(c);q.push([[x,y],a.concat(k)])}}}throw Error('unreachable '+target)}
el('start').listeners.click();
for(let i=0;i<maps.length;i++){let [grid,p,cores,exit,avoid]=maps[i];for(let target of cores){path(grid,p,target,avoid).forEach(key);p=target}assert.equal(el('progress').textContent,'3 / 3 cores');path(grid,p,exit,avoid).forEach(key);assert.equal(el('overlay').hidden,false);console.log('sector',i+1,'score',el('score').textContent,'result',el('overlay-title').textContent);if(i<2){assert.equal(el('overlay-title').textContent,'Sector cleared.');el('start').listeners.click();}else assert.equal(el('overlay-title').textContent,'Mission complete!');}
assert.equal(el('score').textContent,1650);assert.equal(el('lives').textContent,'● ● ●');console.log('PASS: all sectors, collection, portals, score, and completion.');el('restart').listeners.click();assert.equal(el('score').textContent,0);console.log('PASS: restart.');
