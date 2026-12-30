/* Draws the विinkar films. window.DATA holds the parts (film_parts.py); render(film,t) draws the picture at t seconds. */
{
const D=window.DATA, NS='http://www.w3.org/2000/svg', W=1080, H=1920;
const el=(n,a={},p)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.append(e);return e}, set=(e,a)=>{for(const k in a)e.setAttribute(k,a[k])};
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), mix=(a,b,t)=>a+(b-a)*t, at=(t,a,b)=>cl((t-a)/(b-a));
const io=x=>x<.5?4*x**3:1-(-2*x+2)**3/2, out=x=>1-(1-x)**3, far=x=>x>=1?1:1-2**(-10*x), soft=x=>x*x*(3-2*x);
const spring=(t,f=1.9,d=5.5)=>t<=0?0:1-Math.exp(-d*t)*Math.cos(2*Math.PI*f*t);                 // reaches 1, a little over it, and settles
const swing=(t,a,f=1.3,d=2.4)=>t<=0?0:a*Math.exp(-d*t)*Math.sin(2*Math.PI*f*t);

/* ---- a logo or heading made of parts; ink and yarn are colours */
function lockup(d,p,ink,yarn){
 const g=el('g',{},p), o={g,d};
 o.pen=el('g',{fill:'none',stroke:yarn,'stroke-linecap':'round','stroke-linejoin':'round'},g); let s=0;
 const stroke=(q,w)=>{const e={e:el('path',{d:q.d,'stroke-width':w,pathLength:1,'stroke-dasharray':'1 2'},o.pen),a:s,b:s+q.n};s=e.b;return e};
 o.lines=[stroke(d.thread,d.w)]; o.words=d.letters.map(l=>{const q=l.lines.map(z=>stroke(z,d.ww));o.lines.push(...q);return{done:el('path',{d:l.shape,fill:yarn,display:'none'},g),dot:l.dot&&el('circle',{cx:l.dot[0],cy:l.dot[1],r:0,fill:yarn},g),r:l.dot?.[2],a:q[0].a,b:s}}); o.len=s;
 o.balls=d.balls.map(b=>({b,e:el('path',{d:D.ball,fill:yarn},g)}));
 o.ink=d.ink.map(l=>({l,e:el('path',{d:l.d,fill:ink},g)}));
 o.hook=el('path',{d:d.hook,fill:yarn},g);
 return o;
}
/* s: {hook 0..1, ink: i=>[grow 0..1, tilt], pen 0..1, ball: {x,y,turn,size}} */
function pose(o,s){
 const far_=o.d.box[2]-o.d.box[0]+1500; set(o.hook,{transform:`translate(${(s.hook-1)*far_} 0)`});
 o.ink.forEach(({l,e},i)=>{const [p,a]=s.ink(i,l);set(e,{display:p>0?'inline':'none',transform:`translate(${l.x} ${l.y}) rotate(${a}) scale(1 ${Math.max(p,0)}) translate(${-l.x} ${-l.y})`})});
 const n=s.pen*o.len; for(const q of o.lines){const p=cl((n-q.a)/(q.b-q.a));set(q.e,{'stroke-dashoffset':1-p,display:p>0?'inline':'none'})}
 for(const w of o.words){set(w.done,{display:n>=w.b-.01?'inline':'none'});if(w.dot)set(w.dot,{r:w.r*cl(spring((n-w.a)/900,1.9,5.5),0,1.3)})}
 for(const {b,e} of o.balls){const q=s.ball||{};set(e,{display:q.size===0?'none':'inline',transform:`translate(${b.x+(q.x||0)} ${b.y+(q.y||0)}) rotate(${q.turn||0}) scale(${b.r/100*(q.sx??q.size??1)} ${b.r/100*(q.sy??q.size??1)})`})}
}
const place=(o,x,y,k)=>set(o.g,{transform:`translate(${x} ${y}) scale(${k})`});
const middle=(o,k)=>[-(o.d.box[0]+o.d.box[2])/2*k,-(o.d.box[1]+o.d.box[3])/2*k];

/* ---- granny squares: joined squares on their points; they pop up from the middle outwards */
/* y0 = middle of the row whose points show, way = 1: the other rows lie below it, -1: above it */
function squares(p,kind,d,y0,rows,way,shift=0){
 const g=el('g',{},p), half=d/Math.SQRT2*.965, list=[], s=way;
 for(let r=0;r<rows;r++) for(let i=-6;i<=6;i++){const x=W/2+(r%2?d:0)+2*d*i,y=y0+s*r*d; if(x<-d||x>W+d) continue;
  const c=(((i+2*(r>>1)+(r%2)+shift)%4)+4)%4; list.push({e:el('use',{href:`#${kind}${c}`},g),x,y,k:half/100,late:Math.abs(x-W/2)/W*1.1+(rows-1-r)*.16})}
 return {g,list};
}
const pop=(q,t)=>{for(const s of q.list){const a=t-s.late*.55, p=a<=0?0:spring(a,1.7,6); set(s.e,{display:p>0?'inline':'none',transform:`translate(${s.x} ${s.y}) rotate(${45+(1-Math.min(p,1))*-90}) scale(${s.k*p})`})}};
/* a crocheted strip that runs up the screen and changes the ground behind it */
function strip(root,kind,id,d=135){
 const c=el('clipPath',{id},root), e=el('path',{},c), g=el('g',{},root), half=d/Math.SQRT2*.965;
 for(let r=0;r<2;r++) for(let i=-5;i<=5;i++) el('path',{d:`M0 ${-d-6}L${d+6} 0L0 ${d+6}L${-d-6} 0Z`,fill:D.colours.LILAC,transform:`translate(${W/2+(r?d:0)+2*d*i} ${r*d})`},g);       // solid, so that nothing shows through
 for(let r=0;r<2;r++) for(let i=-5;i<=5;i++) el('use',{href:`#${kind}${(((i+r)%4)+4)%4}`,transform:`translate(${W/2+(r?d:0)+2*d*i} ${r*d}) rotate(45) scale(${half/100})`},g);
 return {id,g,move(p){const y=mix(H+d,-2.2*d,p); set(g,{transform:`translate(0 ${y})`,display:p>0&&p<1?'inline':'none'}); let q=`M-300 ${H+900}`; for(let i=-6;i<=6;i++){const x=W/2+2*d*i;q+=`L${x-d} ${y+d}L${x} ${y}`} set(e,{d:p>0?q+`L${W+1500} ${H+900}Z`:'M0 0'})}};
}
const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,width:W,height:H,style:'display:block'},document.body); svg.insertAdjacentHTML('beforeend',D.defs);
const {LILAC,VIOLET,PINK,BUTTER,WHITE,ROSE}=D.colours;

/* the Instagram name on a violet button */
function handle(p,y,size=52){
 const d=D.handle,k=size/d.up,w=d.w*k+92,h=size*2.06,g=el('g',{},p); el('rect',{x:-w/2,y:-h/2,width:w,height:h,rx:h/2,fill:VIOLET},g);
 for(const l of d.letters) el('path',{d:l.d,fill:WHITE,transform:`translate(${l.x*k} ${d.mid*k}) scale(${k} ${-k})`},g);
 return t=>{const s=spring(t,1.5,6);set(g,{display:t>0?'inline':'none',transform:`translate(${W/2} ${y+(1-s)*70}) scale(${mix(.55,1,s)})`})};
}
/* ---- the ending: ball, hook, letters, line, squares, and the Instagram name */
function outro(p){
 const g=el('g',{},p); el('rect',{width:W,height:H,fill:LILAC},g);
 const top=squares(g,'g',108,376,5,-1,0), low=squares(g,'g',108,1544,5,1,1), rope=el('path',{stroke:PINK,'stroke-linecap':'round',fill:'none'},g), o=lockup(D.logo,g,VIOLET,PINK), k=880/(D.logo.box[2]-D.logo.box[0]), [mx,my]=middle(o,k), b=D.logo.balls[0], name=handle(g,1296), rise=t=>-46*soft(at(t,2.2,2.75));
 return t=>{
  /* close to the ball first, then back to the whole logo */
  const e=soft(at(t,.42,1.02)), z=Math.exp(mix(Math.log(3.1),0,e)), f=(1/z-1/3.1)/(1-1/3.1), px=mix(b.x*k+mx,0,f), py=mix(b.y*k+my,0,f), X=W/2-px*z, Y=960-3+rise(t)-py*z, K=k*z;
  place(o,X+mx*z,Y+my*z,K);
  const drop=1-spring(t+.10,1.35,5.2), fall=drop*1250/z;
  pose(o,{hook:far(at(t,.55,1.15)),pen:io(at(t,1.05,2.45)),
   ink:(i,l)=>{const a=t-(l.up?.86+i*.075:.70+i*.10);return l.up?[spring(a,1.6,7.5),0]:[spring(a,1.5,6),swing(a,i?7:-7)]},
   ball:{y:-fall/k,turn:-drop*560+swing(t-.62,16,1.1,2.2)}});
  const bx=X+mx*z+b.x*K, by=Y+my*z+(b.y-fall/k)*K, up=at(t,.44,.72); set(rope,{d:`M${bx+b.r*K*.0} ${-200}V${mix(by-b.r*K*.9,-260,io(up))}`,'stroke-width':D.logo.w*K,display:up<1?'inline':'none'});
  pop(top,t-1.25); pop(low,t-1.25); name(t-2.42);
 };
}

/* ---- the reel: लवकरच / coming soon, a strip of squares changes violet to pink, दादर / to dadar with a map pin, then the ending */
const PIN='M0 0C-22 -58 -112 -128 -112 -226A112 112 0 1 1 112 -226C112 -128 22 -58 0 0Z';
function town(p,ground,kind,yarn,clip){
 const g=el('g',clip?{'clip-path':`url(#${clip})`}:{},p); el('rect',{width:W,height:H,fill:ground},g); const low=squares(g,kind,108,1536,5,1,0), rope=el('path',{stroke:yarn,'stroke-linecap':'round',fill:'none'},g);
 const a=lockup(D.soon,g,WHITE,yarn), pin=el('g',{},g), line=el('path',{d:PIN,fill:'none',stroke:yarn,'stroke-width':21,'stroke-linecap':'round','stroke-linejoin':'round',pathLength:1,'stroke-dasharray':'1 2'},pin), dot=el('path',{d:D.ball,fill:yarn},pin), b=lockup(D.dadar,g,WHITE,yarn);
 return {g,low,rope,a,b,pin,line,dot};
}
function reel(p){
 const one=town(p,VIOLET,'n',ROSE), s1=strip(p,'g','c1'), two=town(p,PINK,'p',BUTTER,'c1'); p.append(s1.g);
 const s2=strip(p,'g','c2'), end=el('g',{'clip-path':'url(#c2)'},p), last=outro(end); p.append(s2.g); const T=D.times;
 const k1=880/(D.soon.box[2]-D.soon.box[0]), k2=880/(D.dadar.box[2]-D.dadar.box[0]), ball=D.soon.balls[0], y1=338, line2=952;
 return t=>{
  s1.move(soft(at(t,T.pink,T.pink+.62))); s2.move(soft(at(t,T.end-.12,T.end+.50))); const inEnd=t>T.end-.12; set(end,{display:inEnd?'inline':'none'}); if(inEnd) last(t-T.end-.16);
  const go=io(at(t,T.pink-.05,T.pink+.70));
  for(const w of [one,two]){
   const vis=w===one?t<T.pink+.7:t>T.pink&&t<T.end+.55; set(w.g,{display:vis?'inline':'none'}); if(!vis) continue;
   const [mx,my]=middle(w.a,k1), e=soft(at(t,.42,1.02)), z=Math.exp(mix(Math.log(3.6),0,e)), f=(1/z-1/3.6)/(1-1/3.6), px=mix(ball.x*k1+mx,0,f), py=mix(ball.y*k1+my,0,f);
   const small=mix(1,.90,go), cy=mix(850,y1-(w.a.d.box[1]*k1+my)*.90,go), X=W/2-px*z, Y=cy-py*z, K=k1*z*small;
   place(w.a,X+mx*z*small,Y+my*z*small,K);
   const drop=1-spring(t+.10,1.35,5.2), fall=drop*1050/z;
   pose(w.a,{hook:far(at(t,.55,1.15)),pen:io(at(t,1.10,2.35)),ink:i=>{const a=t-.70-i*.085;return[spring(a,1.5,6),swing(a,i%2?6:-6)+swing(t-T.pink-.1-i*.05,3)]},ball:{y:-fall/k1,turn:-drop*560+swing(t-.62,16,1.1,2.2)}});
   const bx=X+mx*z*small+ball.x*K, by=Y+my*z*small+(ball.y-fall/k1)*K, up=at(t,.44,.72); set(w.rope,{d:`M${bx} -200V${mix(by-ball.r*K*.9,-260,io(up))}`,'stroke-width':D.soon.w*K,display:up<1?'inline':'none'});
   pop(w.low,t-1.15);
   /* दादर */
   const u=t-T.pink, [nx]=middle(w.b,k2); place(w.b,W/2+nx,line2+D.dadar.hookline*k2,k2);
   const hop=swing(u-1.62,1,2.1,5);
   pose(w.b,{hook:far(at(u,.38,1.0)),pen:io(at(u,1.55,2.65)),ink:i=>{const a=u-.55-i*.10;return[spring(a,1.5,6),swing(a,i%2?6:-6)+swing(u-1.62,i%2?-2.5:2.5)]}});
   const px_=D.pin.x, land=spring(u-1.42,1.6,5.5), lift=(1-land)*-46; set(w.pin,{transform:`translate(${px_} ${line2-D.pin.up+(u>1.3?Math.min(0,lift):-46*soft(at(u,.8,1.3)))}) rotate(${swing(u-1.55,9,1.5,3)+swing(u-3.0,7,1.5,3)}) scale(${D.pin.k})`});
   const dr=io(at(u,.80,1.42)); set(w.line,{'stroke-dashoffset':1-dr,display:dr>0?'inline':'none'});
   const fd=1-spring(u-1.12,1.6,6), show=u>1.12; set(w.dot,{display:show?'inline':'none',transform:`translate(0 ${-226-fd*760}) rotate(${fd*420}) scale(.66)`});
  }
 };
}
const films={outro,reel}, made={};
window.render=(film,t)=>{if(!made[film]){svg.querySelectorAll('.film').forEach(e=>e.remove());made[film]=films[film](el('g',{class:'film'},svg))} made[film](t)};
}
