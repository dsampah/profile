const STD=()=>document.documentElement.classList.contains('std');
/* Home-page banner: conference host cities drifting and bouncing, with names fading in now and then.
   Shows at most 30 venues: the 10 most recent of each conference. If a conference has fewer than 10,
   the free places go to the next most recent venues of the others.
   (data-set="ecscw|ct|infrahealth" on the canvas limits it to one conference; data-calm makes it slower.) */
{const cv=document.querySelector('canvas.net'),hero=cv&&cv.parentElement;if(cv){const cx=cv.getContext('2d');
const calm=cv.hasAttribute('data-calm'),SPD=calm?.55:1,SET=cv.dataset.set||'all';
// Venues as listed on ecscw.html, ct.html and infrahealth.html. To add a conference, add one line here.
// The newest venue of a conference pulses only while it is this year or later.
const SERIES={
  ecscw:{name:'ECSCW',dot:[253,204,0],venues:[[1989,"London"],[1991,"Amsterdam"],[1993,"Milan"],[1995,"Stockholm"],[1997,"Lancaster"],[1999,"Copenhagen"],[2001,"Bonn"],[2003,"Helsinki"],[2005,"Paris"],[2007,"Limerick"],[2009,"Vienna"],[2011,"Aarhus"],[2013,"Cyprus"],[2015,"Oslo"],[2017,"Sheffield"],[2018,"Nancy"],[2019,"Salzburg"],[2020,"Siegen"],[2021,"Zürich"],[2022,"Coimbra"],[2023,"Trondheim"],[2024,"Rimini"],[2025,"Newcastle"],[2026,"Munich"],[2027,"Limassol"]]},
  ct:{name:'C&T',dot:[95,211,172],venues:[[2003,"Amsterdam"],[2005,"Milan"],[2007,"Michigan"],[2009,"Pennsylvania"],[2011,"Brisbane"],[2013,"Munich"],[2015,"Limerick"],[2017,"Troyes"],[2019,"Vienna"],[2021,"Seattle"],[2023,"Lahti"],[2025,"Siegen"],[2027,"Delft"]]},
  infrahealth:{name:'infraHEALTH',dot:[245,158,139],venues:[[2007,"Copenhagen"],[2009,"Copenhagen"],[2011,"Copenhagen"],[2013,"Tromsø"],[2015,"Trento"],[2017,"Aarhus"],[2019,"Vienna"],[2021,"Kristiansand"],[2023,"Siegen"],[2025,"Troyes"]]}};
const MAX=30,EACH=10,NOW=new Date().getFullYear(),C=[];
{const keys=(SET==='all'?Object.keys(SERIES):[SET]).filter(k=>SERIES[k]);
  const pools=keys.map(k=>{const s=SERIES[k],top=Math.max(...s.venues.map(v=>v[0]));
    return [...s.venues].sort((a,b)=>b[0]-a[0]).map(([yr,city])=>({s,yr,city,last:yr===top&&yr>=NOW}))});
  pools.forEach(p=>C.push(...p.splice(0,EACH)));                       // the 10 most recent of each
  const rest=pools.flat().sort((a,b)=>b.yr-a.yr);                    // free places: next most recent of the others
  while(C.length<MAX&&rest.length)C.push(rest.shift());
  C.splice(MAX)}
const TAU=Math.PI*2,LINK=calm?150:(C.length>30?165:180),MAXL=calm?2:4,SHOW=calm?3.6:3.2,FADE=.6;
const F1='800 12px Manrope,system-ui,sans-serif',F2='600 13px Manrope,system-ui,sans-serif';
const rand=Math.random,rgba=(c,a)=>`rgba(${c[0]},${c[1]},${c[2]},${a})`;
let W=0,H=0,dpr=1,boxes=[],P=[],L=[],nextL=.4,clock=0;
function size(){const r=hero.getBoundingClientRect();dpr=Math.min(devicePixelRatio||1,2);W=r.width;H=r.height;cv.width=W*dpr;cv.height=H*dpr;
  boxes=[...hero.querySelectorAll('h1,p,.acts,.feed,.crumbs')].map(e=>{const b=e.getBoundingClientRect();return{x:b.left-r.left-8,y:b.top-r.top-8,w:b.width+16,h:b.height+16}})}
function init(){P=C.map(c=>{const a=rand()*TAU,v=(14+rand()*26)*SPD;return{c,x:12+rand()*(W-24),y:12+rand()*(H-24),vx:Math.cos(a)*v,vy:Math.sin(a)*v}})}
// label: "ECSCW – Limassol 2027"; the series name in its own colour
const parts=c=>[c.s.name,` – ${c.city} ${c.yr}`];
const LW=i=>{const[a,b]=parts(C[i]);cx.font=F1;const w=cx.measureText(a).width;cx.font=F2;return w+cx.measureText(b).width};
const clear=(x0,y,w)=>x0>6&&x0+w<W-6&&y>12&&y<H-10&&!boxes.some(b=>x0<b.x+b.w&&x0+w>b.x&&y+9>b.y&&y-9<b.y+b.h);
const side=i=>{const p=P[i],w=LW(i);return clear(p.x+10,p.y,w)?1:clear(p.x-10-w,p.y,w)?-1:0};
function step(dt){clock+=dt;
  for(const p of P){p.x+=p.vx*dt;p.y+=p.vy*dt;
    if(p.x<6){p.x=6;p.vx=Math.abs(p.vx)}else if(p.x>W-6){p.x=W-6;p.vx=-Math.abs(p.vx)}
    if(p.y<6){p.y=6;p.vy=Math.abs(p.vy)}else if(p.y>H-6){p.y=H-6;p.vy=-Math.abs(p.vy)}}
  // names: start a new one now and then, on a random city that has room for it
  if(clock>=nextL){nextL=clock+(.7+rand()*1.1)*(calm?1.8:1);
    if(L.length<MAXL){const cand=P.map((_,i)=>i).filter(i=>!L.some(l=>l.i===i)&&side(i));if(cand.length)L.push({i:cand[Math.floor(rand()*cand.length)],age:0,vis:0})}}
  for(const l of L){l.age+=dt;const room=side(l.i)!==0;l.vis=Math.max(0,Math.min(1,l.vis+(room?dt:-dt)/FADE*(room?1:2)));if(!room&&l.vis===0)l.age=SHOW}
  L=L.filter(l=>l.age<SHOW)}
function draw(){cx.setTransform(dpr,0,0,dpr,0,0);cx.clearRect(0,0,W,H);
  for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const d=Math.hypot(P[i].x-P[j].x,P[i].y-P[j].y);
    if(d<LINK){cx.strokeStyle=`rgba(${STD()?'60,150,170':'170,170,170'},${.5*(1-d/LINK)})`;cx.lineWidth=1.1;cx.beginPath();cx.moveTo(P[i].x,P[i].y);cx.lineTo(P[j].x,P[j].y);cx.stroke()}}
  for(const p of P){const c=p.c,col=c.s.dot;
    if(c.last){const g=.5+.5*Math.sin(TAU*clock/3);cx.fillStyle=rgba(col,.12+.12*g);cx.beginPath();cx.arc(p.x,p.y,14+6*g,0,TAU);cx.fill()}
    cx.fillStyle=rgba(col,c.last?1:.7);cx.beginPath();cx.arc(p.x,p.y,c.last?6:3.6,0,TAU);cx.fill()}
  cx.textBaseline='middle';
  for(const l of L){const p=P[l.i],c=C[l.i],sd=side(l.i)||1,w=LW(l.i),[a,b]=parts(c);
    cx.globalAlpha=l.vis*Math.min(1,l.age/FADE,(SHOW-l.age)/FADE);
    const x0=sd>0?p.x+10:p.x-10-w;cx.font=F1;cx.fillStyle=rgba(c.s.dot,1);cx.fillText(a,x0,p.y);
    const wa=cx.measureText(a).width;cx.font=F2;cx.fillStyle=STD()?'#e3f0f2':'#e6e6e6';cx.fillText(b,x0+wa,p.y);cx.globalAlpha=1}}
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.fonts.ready.then(()=>{size();init();
  addEventListener('resize',()=>{const oW=W,oH=H;size();P.forEach(p=>{p.x*=W/oW;p.y*=H/oH});if(still)draw()});
  if(still){for(let k=0;k<360;k++)step(1/60);draw()}
  else{let last=performance.now();(function f(now){step(Math.max(0,Math.min(.05,(now-last)/1000)));last=now;draw();requestAnimationFrame(f)})(last)}});}}
