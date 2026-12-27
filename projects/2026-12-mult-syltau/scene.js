// Мультик по скетчу «Сылтау»: тайминг, движения и голос — из Бастапқы/semey-skech.mp4
// ракурс, начало, вход, рукопожатие, объятие, отпустил, вышел, конец, причина, значок
const EP=[['A',0,1.2,1.9,2.25,2.85,3.6,3.17,'ЖЕЛАНИЯ ЖОҚ','bat'],['B',3.17,2.75,4.1,4.65,9,9.5,5.67,'ДОСЫ КЕЛДІ','army'],['A',5.67,6.4,7,7.35,7.95,8.6,8.43,'АПАШКІЛЕР КЕЛДІ','apa'],['B',8.43,8.95,9.6,10,10.55,11.15,11.33,'ТАҒЫ ЖЕЛАНИЯ ЖОҚ','zzz'],['A',11.33,11.95,12.6,12.9,13.4,14.1,14.2,'ШАШ АЛУ КЕРЕК','hair'],['A',14.2,15.15,15.85,16.3,16.9,17.95,18.2,'БӨЛЕЛЕР ШАШЛЫҒЫ','shash'],['A',18.2,19.7,20.25,20.7,21.25,22.35,22.97,'ИТІ АУЫРЫП ҚАЛДЫ','dog'],['B',22.97,24.65,25.25,25.6,26.3,26.95,26.94,'ІШІ АУЫРЫП ТҰР','bel']];
const WD=[[.47,'БҮГІН'],[.75,'ЖҰМЫСҚА'],[1,'ЖЕЛАНИЯ'],[1.27,'ЖОҚ'],[1.5,'*КЕТТІМ!'],[2.05],[3.27,'ДОС'],[3.45,'БАЛА'],[3.7,'АРМИЯДАН'],[4.05,'КЕЛДІ'],[4.28,'*КЕТТІМ'],[4.6,'*МЕН!'],[4.95],[5.87,'АПАШКІЛЕР'],[6.27,'КЕЛГЕН'],[6.5,'ҒОЙ'],[6.7,'*КЕТТІМ'],[6.95,'*МЕН'],[7.12,'*ДАВАЙ!'],[7.55],[8.53,'БҮГІН'],[8.73,'ЖҰМЫСҚА'],[9,'ЖЕЛАНИЯ'],[9.4,'*КЕТТІМ'],[9.85,'*МЕН!'],[10.25],[11.5,'ШАШ'],[11.72,'АЛУ'],[11.95,'КЕРЕК'],[12.25,'БҮГІН'],[12.42,'*КЕТТІМ'],[12.68,'*МЕН'],[12.95,'*ДАВАЙ!'],[13.3],[14.5,'БӨЛЕЛЕР'],[14.9,'ШАШЛЫҚҚА'],[15.25,'ШАҚЫРЫП'],[15.5,'ЖАТЫР'],[15.75,'*КЕТТІМ'],[16.1,'*ДАВАЙ!'],[16.5],[18.87,'БҮГІН'],[19.1,'ИТІМ'],[19.3,'АУЫРЫП'],[19.55,'ҚАЛДЫ'],[19.85,'*КЕТТІМ'],[20.15,'*МЕН!'],[20.55],[23.7,'БҮГІН'],[23.95,'БІРТҮРЛІ'],[24.3,'ІШІМ'],[24.55,'АУЫРЫП'],[24.85,'ТҰР'],[25.05,'*КЕТТІМ'],[25.4,'*МЕН!'],[25.75]];
const MOOD=[.5,.35,.1,-.15,-.35,-.55,-.75,-1], FL=1640;
function tee(x,y,w,h,c){pa(`M${x-w*.3} ${y} L${x+w*.3} ${y} L${x+w*.62} ${y+h*.24} L${x+w*.42} ${y+h*.36} L${x+w*.4} ${y+h} L${x-w*.4} ${y+h} L${x-w*.42} ${y+h*.36} L${x-w*.62} ${y+h*.24}Z`,c);C.fillStyle='rgba(0,0,0,.12)';C.fillRect(x,y,w*.4,h);ln([[x,y],[x,y-22]],5,'#c9c4bb')}
function rail(x,y,w,cols,h){ln([[x,y],[x+w,y]],12,'#23202a');const n=cols.length,k=w/n;cols.forEach((c,i)=>{rr(x+i*k+3,y+10,k-5,h-(i*37%50),12,c);C.fillStyle='rgba(0,0,0,.16)';C.fillRect(x+i*k+k*.55,y+24,k*.35,h-70)})}
function rack(x,y,w,h){ln([[x,y+h],[x,y+40],[x+40,y],[x+w-40,y],[x+w,y+40],[x+w,y+h]],22,'#c99a3e');ln([[x-3,y+h],[x-3,y+44],[x+38,y-4],[x+w-42,y-4]],6,'#f0cd7d');ln([[x,y+h-110],[x+w,y+h-110]],16,'#a87c2b')}
function shoe(x,y,c,s=1){at(x,y,s,()=>{pa('M-40 0 L-40 -34 Q-24 -30 -14 -36 Q6 -16 38 -14 Q46 -8 44 0Z',c);rr(-42,-2,88,10,5,'#efeae0')})}
function room(wall,wall2,floor){C.fillStyle='#cfc8cf';C.fillRect(0,0,W,520);const g=C.createLinearGradient(0,430,0,1330);g.addColorStop(0,wall);g.addColorStop(1,wall2);C.fillStyle=g;C.fillRect(0,430,W,900);const f=C.createLinearGradient(0,1330,0,H);f.addColorStop(0,floor);f.addColorStop(1,'#3a3240');C.fillStyle=f;C.fillRect(0,1330,W,600);C.fillStyle='#4a4150';C.fillRect(0,1318,W,22);C.strokeStyle='rgba(0,0,0,.13)';C.lineWidth=5;for(let i=-6;i<16;i++){C.beginPath();C.moveTo(540+(i-5)*110,1340);C.lineTo(540+(i-5)*260,H);C.stroke()}for(const y of[1400,1500,1650,1850]){C.beginPath();C.moveTo(0,y);C.lineTo(W,y);C.stroke()}
 for(const x of[170,540,910]){el(x,440,80,16,'#fff8e2');glow(x,470,420,'#ffe6ab',.55)}}
function bgA(){room('#a79db0','#7d7389','#83788a');C.strokeStyle='rgba(255,255,255,.12)';C.lineWidth=7;for(let i=0;i<16;i++){C.beginPath();for(let y=470;y<1310;y+=30)C.lineTo(i*72+Math.sin(y/46+i*2)*20,y);C.stroke()}
 rr(70,540,360,170,8,'#3a1f27');rr(82,552,336,146,4,null,GOLD,4);pa('M212 610 L204 572 L228 592 L250 562 L272 592 L296 572 L288 610Z',GOLD);tx('STREET KING',250,650,40,GOLD);
 rr(480,690,560,20,4,'#23202a');for(const [x,c]of[[570,'#26345f'],[760,'#2a2a33'],[940,'#5a3b32']]){rr(x-72,612,144,78,26,c);C.beginPath();C.arc(x,616,34,Math.PI,0);C.lineWidth=9;C.strokeStyle=c;C.stroke();rr(x-72,644,144,9,2,'rgba(255,255,255,.18)')}
 rail(490,740,560,['#20263f','#2c3558','#17181f','#3b3f52','#e6e2da','#22252f','#7a2c3a','#8e3546','#1f4f9e','#24283c'],400);
 rail(60,750,340,['#33303a','#5b4034','#25232b','#6a4a3a','#2a2f45','#1c1c24'],330);
 for(const y of[1170,1260]){rr(420,y,620,14,3,'#2a2630');for(let i=0;i<6;i++)shoe(480+i*102,y,['#1d2a55','#22222a','#7c2d2d','#dcd6ca'][(i+y/90|0)%4],.9)}
 rack(20,860,330,560);tee(105,900,140,330,'#f1ece3');tee(205,900,140,350,'#22283f');tee(290,900,130,320,'#f1ece3')}
function bgB(){room('#d3d2d6','#a9a6b2','#8b8492');rr(470,560,590,16,4,'#f7f4ee');rr(470,690,590,16,4,'#f7f4ee');for(const x of[470,760,1052])ln([[x,540],[x,700]],8,'#f7f4ee');for(const [x,w,h,c]of[[520,90,80,'#e0852f'],[640,100,100,'#d7a65c'],[800,90,70,'#c9994f'],[920,120,110,'#e0852f']]){rr(x,690-h,w,h,6,c);C.fillStyle='rgba(0,0,0,.12)';C.fillRect(x+w*.5,690-h,w*.5,h)}
 for(const [x,c]of[[570,'#27365f'],[735,'#1e1f28'],[900,'#33405f']]){tee(x,745,170,270,c);ln([[x,760],[x,1000]],5,'#9aa0b4')}
 for(const y of[1100,1200,1290]){rr(440,y,440,12,3,'#f7f4ee');for(let i=0;i<4;i++)shoe(500+i*105,y,['#1b1b22','#2a3a6a','#efe9de'][(i+(y/100|0))%3],.9)}
 rr(40,700,330,470,14,'#c77a2c');rr(66,726,278,418,8,'#c4d2dc');pl([[90,1140],[200,730],[270,730],[160,1140]],'rgba(255,255,255,.35)');
 rack(850,820,300,620);for(let i=0;i<4;i++)rr(880+i*52,860,44,400,10,['#e9e6f2','#c9cde6','#f3efe8','#b9bfdd'][i])}
function chair(x,s){at(x,FL,s,()=>{for(const q of[-1,1])ln([[q*130,-110],[q*158,6]],16,'#1b1a20');rr(-156,-345,312,230,70,'#8d6a35');rr(-140,-330,280,200,58,'#b98d47');rr(-168,-158,336,74,34,'#c99a4e');rr(-168,-104,336,20,10,'#8d6a35')})}
function icon(k,t){const w=Math.sin(t*9);({
 bat(){rr(-70,-36,130,72,14,null,INK,11);rr(63,-15,16,30,5,INK);if(w>-.3)rr(-55,-22,24,44,5,RED);tx('0%',18,2,44,RED)},
 zzz(){rr(-84,20,168,46,22,'#8fa4d8');rr(-84,-6,66,40,18,'#fff',INK,5);['Z','Z','Z'].forEach((z,i)=>tx(z,-12+i*36,-2-i*28+w*5,34+i*12,'#4a5fa8'))},
 army(){at(0,96,.33,()=>man({noShadow:1,top:'#5d6b3a',top2:'#47532c',pants:'#4c5830',mood:1,mouth:.8,t,hands:[[-120,-190],[150,-430+w*18]],hat(){pa('M-112 -56 Q-100 -150 10 -146 Q120 -140 112 -56Z','#4c5830');rr(-30,-74,150,24,10,'#38421f');pl([[0,-122],[7,-105],[25,-104],[11,-93],[16,-76],[0,-86],[-16,-76],[-11,-93],[-25,-104],[-7,-105]],RED)}}))},
 apa(){for(const q of[-1,1])at(q*46,100+q*4,.31,()=>man({noShadow:1,top:q<0?'#8c3b5c':'#2f7a72',top2:'#fff',pants:'#5a3a52',hair:'#8d8790',mood:1,mouth:.4+.3*w*q,t:t+q,hat(){pa('M-120 40 Q-136 -150 0 -152 Q136 -150 120 40 L98 30 Q104 -84 0 -88 Q-104 -84 -98 30Z','#fbf7ef');el(0,-120,9,9,GOLD)}}))},
 hair(){at(-28,96,.33,()=>man({noShadow:1,hairType:'mop',mood:-.2,top:'#27336b',t}));at(70,-6,1,()=>{for(const q of[-1,1]){C.save();C.rotate(q*(.28+.2*w));ln([[0,-60],[0,14]],13,'#aab3c4');C.beginPath();C.arc(-q*4,36,17,0,7);C.lineWidth=11;C.strokeStyle=RED;C.stroke();C.restore()}})},
 shash(){at(0,-4,1,()=>{for(const y of[-24,22]){ln([[-98,y],[98,y]],8,'#8a8f9c');['#8a3d1f','#d9483a','#a34a24','#e9d9a8','#8a3d1f'].forEach((c,i)=>rr(-72+i*31,y-19,28,38,10,c))}},1,-.3);for(let i=0;i<3;i++)ln([[-40+i*40,-62],[-30+i*40+w*7,-80],[-42+i*40,-98]],7,'#b9b3bd')},
 dog(){el(-74,-8,24,50,'#7a4a26',.3);el(74,-8,24,50,'#7a4a26',-.3);rr(-66,-72,132,136,58,'#c98c4e');for(const q of[-1,1]){el(q*26,-16,10,12,INK);ln([[q*40,-46],[q*16,-38-0]],7,'#7a4a26')}el(0,24,36,27,'#f2dfc2');el(0,10,14,10,INK);ln([[10,36],[74,58]],12,'#fff');ln([[52,50],[74,58]],12,RED);rr(-58,-88,116,28,10,'#fff');rr(-6,-86,12,24,2,RED);rr(-12,-80,24,12,2,RED);el(34,8+(t*60%30),6,10,'#58b4ec')},
 bel(){at(0,100,.34,()=>man({noShadow:1,mood:-.2,sad:1,tint:'rgba(90,170,70,.38)',t,hands:[[-20,-235],[24,-225]],lean:w*.04}));for(let i=0;i<3;i++){const a=-.8+i*.8;ln([[86+Math.cos(a)*14,20+Math.sin(a)*14],[86+Math.cos(a)*(36+w*6),20+Math.sin(a)*(36+w*6)]],10,RED)}}})[k]()}
function bubble(x,y,dir,k,t,u,v){const s=back(u)*(1-ez(v));if(s<.02)return;at(x,y+Math.sin(t*4)*6,s*1.18,()=>{el(dir*128,112,18,15,INK);el(dir*128,112,12,9,'#fff');el(dir*100,88,30,24,INK);el(dir*100,88,23,17,'#fff');const o=[[0,0,128,106],[-86,24,62,60],[86,22,62,60],[-52,-66,62,50],[54,-66,64,50]];o.forEach(q=>el(q[0],q[1],q[2]+7,q[3]+7,INK));o.forEach(q=>el(...q,'#fff'));C.save();C.beginPath();o.forEach(q=>{C.moveTo(q[0]+q[2],q[1]);C.ellipse(...q,0,0,7)});C.clip();icon(k,t);C.restore()})}
const loc=(o,wx,wy)=>{const sd=o.sit?62:0,x=(wx-o.x)/o.s,y=(wy-o.y)/o.s-sd,a=-(o.lean||0);return[x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)+sd]};
const mh=(a,b,u)=>[mix(a[0],b[0],u),mix(a[1],b[1],u)];
function frame(ctx,t,rot){C=ctx;C.clearRect(0,0,W,H);const n=Math.max(0,EP.filter(e=>t+1e-6>=e[1]).length-1),[ang,t0,ti,ts,th,tu,tx1,te,name,ic]=EP[n],A=ang=='A',d=A?1:-1,q=t-t0;
 const bx=A?785:310,bs=A?1.62:1.42,ws=1.72, sh=ez(seg(t,ts-.35,ts)), hg=ez(seg(t,th-.1,th+.18))*(1-ez(seg(t,tu-.05,tu+.2))), pat=hg*Math.abs(Math.sin((t-th)*13)), out=seg(t,tu+.05,tx1), shake=sh*(1-hg)*(t>ts?Math.sin((t-ts)*26)*16:0);
 const xs=A?-300:1380,x1=A?262:850,x2=A?455:600,xe=A?1420:-340; let wx=mix(xs,x1,ez(seg(t,ti,ts))); wx=mix(wx,x2,ez(seg(t,th-.15,th+.15))); if(out>0)wx=mix(x2,xe,out*out*(1.6-.6*out));
 const walking=(t>ti&&t<ts)||out>0, m=rot[Math.min(rot.length-1,Math.round(t*30))]||0, blink=(t*1000%2700)<120, rel=1-ez(seg(t,tu,tu+.2));
 const z=1.05+.05*seg(t,t0,te)+.09*hg-(q<.12?0:0), cx=540+(bx-540)*.12*hg;
 cam(z,cx,960+hg*10,()=>{layer('bg'+ang,A?bgA:bgB);
  chair(bx,bs);
  const b={x:bx,y:FL-10,s:bs,sit:1,t,top:'#262a3d',top2:'#171a29',hair:'#3a2a20',hairType:'buzz',skin:'#f6cfab',mood:cl(MOOD[n]+(out>.2?-.25:0),-1,1),blink,look:[cl((wx-bx)/330,-1,1),wx<-150||wx>1250?0:-.25],nod:hg*8,lid:n>4&&out==0&&t<ti?.18:0,mouth:hg>.5?.0:0};
  const w={x:wx,y:FL+50,s:ws,t,walk:walking?t*11.5:null,lean:d*(.05+.20*hg)*(out>0?.5:1),mood:out>0?1:ic=='bel'||ic=='dog'?-.1:.8,sad:(ic=='bel'||ic=='dog')&&out==0,mouth:m,look:[out>0?(A?1:-1):d*.9,.2],blink:(t*1000%3100)<110,nod:hg*10,tint:ic=='bel'&&out==0?'rgba(90,170,70,.28)':null};
  const hx=(wx+d*145+bx-d*130)/2,hy=1290+shake, k=sh*rel, sw=walking?Math.sin(t*11.5)*46:0;
  const bh=[[-92,-118],[92,-118]],near=A?0:1; bh[near]=mh(bh[near],loc(b,hx,hy),k); const far=1-near, back1=[wx-d*30,mix(1165,1125,pat)];
  if(out>.12&&n>3){bh[near]=mh(bh[near],[A?-52:52,-452],ez(seg(out,.15,.4)));if(n>5)b.blink=1}   // «рука-лицо»
  b.hands=bh;b.low=[near==0&&k>.3&&!(out>.12),near==1&&k>.3&&!(out>.12)]; const R=A?1:0; const wh=[[-125,-190+sw*.3],[125,-190-sw*.3]]; wh[0][0]+=sw;wh[1][0]-=sw; wh[R]=mh(wh[R],loc(w,hx,hy),k); wh[1-R]=mh(wh[1-R],loc(w,bx-d*40,1010),hg);
  if((ic=='bel')&&out==0)wh[1-R]=mh(wh[1-R],[d*18,-235],1-hg);
  w.hands=wh;w.low=[R==0&&k>.3,R==1&&k>.3];w.front=R?[0,1]:[1,0]; man(b); if(wx>-290&&wx<1370)man(w);
  if(hg>.05){const h=loc({...b},back1[0],back1[1]);at(bx,FL-10,bs,()=>{C.translate(0,62);const S=[far?84:-84,-326];const H2=mh([far?92:-92,-180],[h[0],h[1]-62],hg);el(H2[0],H2[1],30,30,b.skin)});if(pat>.7)for(let i=0;i<3;i++){const a=-2.2+i*.6;ln([[back1[0]+Math.cos(a)*62,back1[1]+Math.sin(a)*62],[back1[0]+Math.cos(a)*92,back1[1]+Math.sin(a)*92]],9,'#fff')}}
  if(out>.05&&out<.9)for(let i=0;i<4;i++){const u=(t*3+i*.27)%1;C.globalAlpha=.5*(1-u);el(wx-d*(120+u*190),FL+30-u*50-i*8,20+u*34,16+u*26,'#e9e2ee');C.globalAlpha=1}
 });
 vignette(.42);
 bubble(A?265:n==1?290:770,A?735:n==1?765:760,A?-1:n==1?1:1,ic,t,seg(t,t0+(n==1?.1:.35),t0+(n==1?.3:.6)),seg(t,n==1?ts:ti+.1,n==1?ts+.15:ti+.3));
 tx('КОГДА ВЗЯЛИ НА',540,150,78,'#fff','#0d0a12',22);tx('РАБОТУ КАЗАХА:',540,236,78,'#ffd23e','#0d0a12',22);
 C.save();C.translate(540,372);C.scale(.86,.86);C.translate(-540,-215);card(n+1,name,seg(t,t0+(n?0:.1),t0+(n?.28:.4)));C.restore();
 const c=WD.filter(a=>a[0]<=t+1e-6).pop(); if(c&&c[1])word(c[1].replace('*',''),seg(t,c[0],c[0]+.13)*.9+.1,c[1][0]=='*');
 if(n&&q<.1){C.fillStyle=`rgba(255,255,255,${.35*(1-q/.1)})`;C.fillRect(0,0,W,H)}
}
