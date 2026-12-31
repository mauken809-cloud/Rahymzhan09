// node storis.js → Дайын/storis_*.png (Семей и Аягоз). Тексты и цвета меняются здесь.
const {chromium}=require('playwright'),path=require('path');
const R=path.resolve(__dirname,'../..');
const T={
 svetlaya:{bg:'#E8D9B5',ink:'#1C1812',h1:'#D9C9A3',h1s:'#CFBE96',h2:'#C9B78C',h2s:'#BDA97C',br:'#8A7347',w:'#B39E6E',w2:'#C6B384'},
 chernaya:{bg:'#0E0C09',ink:'#E3C27A',h1:'#1A160F',h1s:'#15110B',h2:'#251F14',h2s:'#1D180F',br:'#B08D4A',w:'#15120C',w2:'#4A3C20'}};
const G={
 semey:{file:'storis_rezhim_',nik:'STREET.KING.SEMEY',adres:'Шакарима, 1',do:19,art:c=>bridge(c)},
 ayagoz:{file:'storis_ayagoz_',nik:'STREET.KING.AYAGOZ',adres:'Актамберды, 33',do:22,art:c=>train(c)}};
// Аягоз: поезд на железнодорожном мосту
function train(c){
 const o=[],d=1610,win=(x,y,w,h)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5" fill="${c.h1}"/>`;
 const wh=(...xs)=>xs.map(x=>`<circle cx="${x}" cy="${d-13}" r="13" fill="${c.br}"/>`).join('');
 // мост: пути, ферма, опоры
 o.push(`<rect x="-10" y="${d}" width="1100" height="11" fill="${c.br}"/><rect x="-10" y="${d+58}" width="1100" height="9" fill="${c.br}"/>`);
 let z='';for(let x=-60;x<1140;x+=120)z+=`M${x} ${d+62}L${x+60} ${d+6}L${x+120} ${d+62}M${x+60} ${d+6}V${d+62}`;
 o.push(`<path d="${z}" stroke="${c.br}" stroke-width="6" fill="none"/>`);
 for(const x of [180,540,900])o.push(`<path d="M${x-26} ${d+66}H${x+26}L${x+34} 1745H${x-34}Z" fill="${c.br}"/>`);
 // вагоны
 for(const x of [-190,125,440]){o.push(`<path d="M${x} ${d-22}V${d-112}Q${x} ${d-128} ${x+16} ${d-128}H${x+284}Q${x+300} ${d-128} ${x+300} ${d-112}V${d-22}Z" fill="${c.br}"/><rect x="${x+298}" y="${d-42}" width="20" height="8" fill="${c.br}"/>`);
  for(let i=0;i<6;i++)o.push(win(x+25+i*44,d-100,30,34));
  o.push(`<rect x="${x+12}" y="${d-50}" width="276" height="5" fill="${c.h1}" opacity=".7"/>`,wh(x+45,x+78,x+222,x+255))}
 // локомотив
 const x=755;o.push(`<path d="M${x} ${d-22}V${d-126}Q${x} ${d-138} ${x+12} ${d-138}H${x+190}Q${x+216} ${d-138} ${x+228} ${d-114}L${x+248} ${d-68}Q${x+252} ${d-58} ${x+252} ${d-48}V${d-22}Z" fill="${c.br}"/><path d="M${x+172} ${d-116}H${x+192}Q${x+204} ${d-116} ${x+210} ${d-104}L${x+222} ${d-76}H${x+172}Z" fill="${c.h1}"/>`,
  win(x+122,d-116,34,40),`<rect x="${x+12}" y="${d-50}" width="205" height="5" fill="${c.h1}" opacity=".7"/><circle cx="${x+238}" cy="${d-46}" r="6" fill="${c.h1}"/>`,
  [0,1,2,3,4].map(i=>`<rect x="${x+20+i*18}" y="${d-114}" width="8" height="38" rx="3" fill="${c.h1}" opacity=".7"/>`).join(''),wh(x+40,x+73,x+175,x+208));
 return o.join('')}
const cable=(x0,y0,x1,y1,sag)=>x=>{const t=(x-x0)/(x1-x0);return y0+(y1-y0)*t+sag*4*t*(1-t)};
function bridge(c){
 const L=235,Rr=845,top=1375,deck=1640,o=[];
 const mid=cable(L,top+8,Rr,top+8,225),lf=cable(-150,deck-5,L,top+8,38),rt=cable(Rr,top+8,1230,deck-5,38);
 const pl=(f,a,b)=>{let d='';for(let x=a;x<=b;x+=5)d+=(d?'L':'M')+x+' '+f(x).toFixed(1);return d};
 for(const [f,a,b] of [[lf,-150,L],[mid,L,Rr],[rt,Rr,1230]]){
  o.push(`<path d="${pl(f,a,b)}" fill="none" stroke="${c.br}" stroke-width="5"/>`);
  for(let x=a+24;x<b-8;x+=24)o.push(`<path d="M${x} ${f(x)}V${deck}" stroke="${c.br}" stroke-width="1.6" opacity=".75"/>`)}
 o.push(`<rect x="-10" y="${deck}" width="1100" height="13" fill="${c.br}"/>`);
 for(const x of [L,Rr])o.push(`<g fill="${c.br}"><rect x="${x-23}" y="${top}" width="13" height="345"/><rect x="${x+10}" y="${top}" width="13" height="345"/><rect x="${x-23}" y="${top}" width="46" height="28"/><rect x="${x-23}" y="${top+120}" width="46" height="10"/><rect x="${x-27}" y="${top-7}" width="21" height="9"/><rect x="${x+6}" y="${top-7}" width="21" height="9"/><rect x="${x-36}" y="1712" width="72" height="22"/></g>`);
 return o.join('')}
const art=(c,g)=>`<svg width="1080" height="1920" style="position:absolute;inset:0">
<path fill="${c.h1}" d="M0 1560L130 1490 230 1525 400 1440 520 1500 690 1425 800 1480 930 1435 1080 1500V1920H0Z"/>
<path fill="${c.h1s}" d="M400 1440L520 1500 640 1447 600 1560 520 1600 450 1540ZM690 1425L800 1480 860 1460 840 1560 760 1600 720 1520ZM130 1490L230 1525 290 1497 270 1580 170 1600Z"/>
<path fill="${c.h2}" d="M0 1650L160 1585 330 1640 500 1600 700 1655 880 1580 1080 1640V1920H0Z"/>
<path fill="${c.h2s}" d="M160 1585L330 1640 300 1725 200 1725ZM880 1580L1080 1640V1725H930Z"/>
<rect y="1722" width="1080" height="198" fill="${c.w}"/>
${g.art(c)}
<g fill="${c.w2}"><rect x="90" y="1762" width="230" height="5" rx="2"/><rect x="400" y="1785" width="330" height="5" rx="2"/><rect x="760" y="1758" width="240" height="5" rx="2"/><rect x="180" y="1822" width="300" height="5" rx="2"/><rect x="620" y="1838" width="280" height="5" rx="2"/></g></svg>`;
const html=(c,g)=>`<meta charset=utf8><style>
@font-face{font-family:M;src:url(file://${R}/.claude/skills/montazh-kz/fonts/Montserrat.ttf);font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:${c.bg};color:${c.ink};font-family:M;position:relative;overflow:hidden}
.a{position:absolute;left:82px;right:82px;display:flex;justify-content:space-between;align-items:baseline}
</style>${art(c,g)}
<div class=a style="top:268px;font-size:33px;font-weight:600"><span>${g.nik}</span><span>Мужская одежда</span></div>
<h1 class=a id=h style="top:490px;font-size:171px;font-weight:800;line-height:1;letter-spacing:-.015em;white-space:nowrap;left:78px">Ждём вас</h1>
<div class=a style="top:690px;font-size:49px;font-weight:600;line-height:1.22;display:block">за новыми образами<br>и стильными покупками.</div>
<div class=a style="top:872px;font-size:33px;font-weight:500"><span>Режим работы</span><span>Адрес</span></div>
<div class=a style="top:916px;font-weight:800"><span style="font-size:68px;letter-spacing:-.02em">10:00–${g.do}:00</span><span style="font-size:46px">${g.adres}</span></div>
<div class=a style="top:1040px">${Array.from({length:g.do-9},(_,i)=>i+10).map(n=>`<i style="font-style:normal;width:${g.do>19?61:74}px;height:${g.do>19?61:74}px;border-radius:50%;border:3px solid ${c.ink};display:grid;place-items:center;font-size:${g.do>19?24:27}px;font-weight:700;${n<g.do?`background:${c.ink};color:${c.bg}`:''}">${n}</i>`).join('')}</div>
<div class=a style="top:1172px;font-size:42px;font-weight:800">До встречи в STREET.KING.</div>`;
module.exports={T,G,art,R};
if(require.main===module)(async()=>{const b=await chromium.launch(),fs=require('fs');for(const gk in G)for(const k in T){const g=G[gk];const p=await b.newPage({viewport:{width:1080,height:1920}});
 const f=path.join(require('os').tmpdir(),gk+k+'.html');fs.writeFileSync(f,html(T[k],g));await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:`${R}/Дайын/${g.file}${k}.png`})}await b.close()})();
