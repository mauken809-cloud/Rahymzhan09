// Набор для 2D-мультика: фигуры, персонажи, камера, титры. Кадр 1080x1920.
const W=1080,H=1920; let C; const INK='#17131c',GOLD='#e8b856',CREAM='#f4ecd8',RED='#c9302c';
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), mix=(a,b,u)=>a+(b-a)*u, ez=u=>{u=cl(u);return u*u*(3-2*u)}, back=u=>{u=cl(u)-1;return 1+2.7*u*u*u+1.7*u*u}, seg=(t,a,b)=>cl((t-a)/(b-a));
function rr(x,y,w,h,r,f,s,lw){C.beginPath();C.roundRect(x,y,w,h,r);if(f){C.fillStyle=f;C.fill()}if(s){C.strokeStyle=s;C.lineWidth=lw||6;C.stroke()}}
function el(x,y,a,b,f,rot=0){C.beginPath();C.ellipse(x,y,Math.abs(a),Math.abs(b),rot,0,7);C.fillStyle=f;C.fill()}
function pl(p,f){C.beginPath();p.forEach((q,i)=>i?C.lineTo(...q):C.moveTo(...q));C.closePath();C.fillStyle=f;C.fill()}
function ln(p,w,s,cap='round'){C.beginPath();p.forEach((q,i)=>i?C.lineTo(...q):C.moveTo(...q));C.lineWidth=w;C.strokeStyle=s;C.lineCap=cap;C.lineJoin='round';C.stroke()}
function pa(d,f,s,w){const p=new Path2D(d);if(f){C.fillStyle=f;C.fill(p)}if(s){C.strokeStyle=s;C.lineWidth=w;C.lineCap='round';C.stroke(p)}}
function tx(t,x,y,z,f='#fff',st,lw=22,maxw=940){C.font=`900 ${z}px M`;const m=C.measureText(t).width;if(m>maxw){z*=maxw/m;C.font=`900 ${z}px M`}C.textAlign='center';C.textBaseline='middle';if(st){C.strokeStyle=st;C.lineWidth=lw;C.lineJoin='round';C.strokeText(t,x,y)}C.fillStyle=f;C.fillText(t,x,y)}
function at(x,y,s,f,fx=1,rot=0){C.save();C.translate(x,y);C.rotate(rot);C.scale(s*fx,s);f();C.restore()}
function glow(x,y,r,c,a=.5){const g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'transparent');C.globalAlpha=a;C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r);C.globalAlpha=1}
const layers={}; function layer(k,f){if(!layers[k]){const o=new OffscreenCanvas(W,H),s=C;C=o.getContext('2d');f();C=s;layers[k]=o}C.drawImage(layers[k],0,0)}
function cam(z,x,y,f){C.save();C.translate(W/2,H/2);C.scale(z,z);C.translate(-x,-y);f();C.restore()}
function vignette(a=.45){layer('v'+a,()=>{const g=C.createRadialGradient(540,900,500,540,960,1250);g.addColorStop(0,'transparent');g.addColorStop(1,`rgba(8,4,14,${a})`);C.fillStyle=g;C.fillRect(0,0,W,H)})}
function arm(sx,sy,hx,hy,side,col,skin,low,w=54){const L=98;let dx=hx-sx,dy=hy-sy,d=Math.hypot(dx,dy);if(d>2*L-2){const k=(2*L-2)/d;dx*=k;dy*=k;d=2*L-2;hx=sx+dx;hy=sy+dy}
 const h=Math.sqrt(L*L-d*d/4),nx=-dy/d,ny=dx/d;let k=side; if((nx*side)<0)k=side; const e1=[sx+dx/2+nx*h,sy+dy/2+ny*h],e2=[sx+dx/2-nx*h,sy+dy/2-ny*h];const e=low?(e1[1]>e2[1]?e1:e2):(e1[0]*side>e2[0]*side)?e1:e2;
 el(hx,hy,31,31,skin);ln([[sx,sy],e,[mix(e[0],hx,.8),mix(e[1],hy,.8)]],w,col)}
/* персонаж: x,y — ступни; s — масштаб; pose.hands=[[x,y],[x,y]] в местных координатах; mood -1 злой..1 рад */
function man(o){const p=Object.assign({s:1,flip:1,skin:'#f2c49b',top:'#27336b',top2:'#1d2756',pants:'#25262e',hair:'#1c1614',hairType:'short',mood:0,mouth:0,look:[0,0],walk:null,sit:0,lean:0,blink:0,hands:[[-120,-190],[120,-190]],t:0,front:[1,1]},o);
 at(p.x,p.y,p.s,()=>{const bob=p.walk!=null?Math.abs(Math.sin(p.walk))*-12:Math.sin(p.t*3)*2.5,sd=p.sit?62:0;
 if(!p.noShadow)el(0,6,150,22,'rgba(0,0,0,.28)');
 for(const q of[-1,1]){const sw=p.walk!=null?Math.sin(p.walk)*q:0; if(p.sit){ln([[q*40,-128],[q*86,-112],[q*82,-22]],64,p.pants);rr(q*82-42+q*8,-34,88,38,18,p.shoes||'#101014');rr(q*82-42+q*8,-8,88,12,6,'#e9e4da')}
  else{const fx=q*42+sw*46,fy=-Math.max(0,sw)*34;ln([[q*40,-190],[mix(q*40,fx,.5)+sw*8,-95+fy*.4],[fx,-26+fy]],64,p.pants);rr(fx-40+8,-34+fy,84,38,18,p.shoes||'#101014');rr(fx-40+8,-8+fy,84,12,6,'#e9e4da')}}
 C.translate(0,sd+bob);C.rotate(p.lean);
 const A=i=>{const q=i?1:-1;arm(q*84,-326,p.hands[i][0],p.hands[i][1]-(p.sit?sd:0),q,p.sleeve||p.top,p.skin,p.low&&p.low[i])};
 for(const i of[0,1])if(!p.front[i])A(i);
 rr(-34,-400,68,70,20,'#d9a67e');
 pa('M-70 -362 Q0 -384 70 -362 Q108 -350 108 -300 L100 -178 Q0 -158 -100 -178 L-108 -300 Q-108 -350 -70 -362Z',p.top);
 C.save();C.clip(new Path2D('M0 -384 L120 -384 L120 -150 L0 -150Z'));pa('M-70 -362 Q0 -384 70 -362 Q108 -350 108 -300 L100 -178 Q0 -158 -100 -178 L-108 -300 Q-108 -350 -70 -362Z','rgba(0,0,0,.13)');C.restore();
 if(p.deco)p.deco();else{pa('M-52 -372 Q0 -338 52 -372 L46 -346 Q0 -318 -46 -346Z',p.top2);ln([[0,-338],[0,-262]],7,'#aeb4cc');rr(-6,-268,12,24,5,'#d6d9e6')}
 for(const i of[0,1])if(p.front[i])A(i);
 // голова
 at(p.look[0]*4,-478+(p.nod||0),1,()=>{for(const q of[-1,1]){el(q*106,8,20,27,p.skin);el(q*106,8,10,15,'#d9a07a')}
  rr(-104,-118,208,232,92,p.skin);C.save();C.beginPath();C.roundRect(-104,-118,208,232,92);C.clip();C.fillStyle='rgba(120,50,20,.09)';C.fillRect(14,-130,120,260);if(p.tint){C.fillStyle=p.tint;C.fillRect(-120,-130,240,260)}C.restore();
  el(-62,52,20,12,'rgba(226,96,80,.32)');el(62,52,20,12,'rgba(226,96,80,.32)');
  const m=p.mood,lid=p.blink?1:cl(-m*.32,0,.4)+(p.lid||0);
  for(const q of[-1,1]){const ex=q*44;el(ex,4,27,30,'#fff');el(ex+p.look[0]*9,6+p.look[1]*9,14,15,'#3a2416');el(ex+p.look[0]*9+5,0+p.look[1]*9,5,5,'#fff');
   if(lid>0){C.save();C.beginPath();C.rect(ex-32,-30,64,64*lid);C.clip();el(ex,4,29,32,'#e2ad85');C.restore();ln([[ex-26,-28+62*lid],[ex+26,-28+62*lid]],5,'#5a3626')}
   ln([[ex-q*24,-40-m*8+(m<0?-m*17:0)],[ex+q*24,-42-m*8-(m<0?-m*9:0)+(p.sad?14:0)]],13,p.hair)}
  if(m<0&&!p.sad||1)pa('M2 10 L-9 40 Q0 48 12 41',null,'#c98d66',6);
  const o=p.mouth;if(o>.12){C.save();C.beginPath();C.ellipse(0,76,24+o*8,8+o*24,0,0,7);C.clip();C.fillStyle='#6d1a1f';C.fillRect(-50,30,100,100);C.fillStyle='#fff';C.fillRect(-40,58-o*14,80,10+o*6);el(0,76+8+o*24,20,12,'#e0686a');C.restore()}
  else pa(`M-26 ${76-m*4} Q0 ${76+m*22} 26 ${76-m*4}`,null,'#7a3527',7);
  const h=p.hair;if(p.hairType=='buzz')pa('M-106 -18 Q-112 -128 0 -130 Q112 -128 106 -18 L92 -40 Q84 -78 40 -82 Q0 -72 -40 -82 Q-84 -78 -92 -40Z',h);
  if(p.hairType=='short')pa('M-108 -8 Q-122 -140 -10 -146 Q118 -150 108 -8 L94 -34 Q92 -70 66 -84 Q20 -48 -56 -70 Q-90 -62 -94 -30Z',h);
  if(p.hairType=='mop'){const g=p.hairG||1;for(let i=0;i<11;i++){const a=Math.PI+(i/10)*Math.PI;el(Math.cos(a)*(92+18*g),-40+Math.sin(a)*(70+46*g),40+26*g,40+26*g,h)}pa('M-112 0 Q-120 -140 0 -140 Q120 -140 112 0 L88 -26 Q40 -60 0 -44 Q-40 -60 -88 -26Z',h)}
  if(p.hat)p.hat()});
 },p.flip)}
function snow(t,n=60,a=.8){for(let i=0;i<n;i++){const r=(i*7919%100)/100,x=(i*373+Math.sin(t*1.3+i)*40)%W,y=(i*617+t*(120+r*160))%(H+40)-20;C.globalAlpha=a*(.4+r*.6);el(x,y,3+r*5,3+r*5,'#fff')}C.globalAlpha=1}
function card(n,t,u){const s=back(u);C.save();C.translate(540,215);C.scale(s,s);const w=880;rr(-w/2+8,-62+10,w,124,18,'rgba(0,0,0,.35)');rr(-w/2,-62,w,124,18,CREAM);C.save();C.beginPath();C.roundRect(-w/2,-62,w,124,18);C.clip();C.fillStyle=RED;C.fillRect(-w/2,-62,150,124);C.restore();tx(''+n,-w/2+75,4,92,'#fff');tx(t,75,4,60,INK,null,0,670);C.restore()}
function word(t,u,gold){const s=mix(.72,1,back(u));C.save();C.translate(540,1560);C.scale(s,s);tx(t,0,0,112,gold?'#ffd23e':'#fff','#0d0a12',26,900);C.restore()}
