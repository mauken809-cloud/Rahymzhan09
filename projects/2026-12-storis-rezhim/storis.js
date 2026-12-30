// node storis.js → Дайын/storis_*.png. Тексты и цвета меняются здесь.
const {chromium}=require('playwright'),path=require('path');
const R=path.resolve(__dirname,'../..');
const T={
 svetlaya:{bg:'#E8D9B5',ink:'#1C1812',h1:'#D9C9A3',h1s:'#CFBE96',h2:'#C9B78C',h2s:'#BDA97C',br:'#8A7347',w:'#B39E6E',w2:'#C6B384'},
 chernaya:{bg:'#0E0C09',ink:'#E3C27A',h1:'#1A160F',h1s:'#15110B',h2:'#251F14',h2s:'#1D180F',br:'#B08D4A',w:'#15120C',w2:'#4A3C20'}};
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
const art=c=>`<svg width="1080" height="1920" style="position:absolute;inset:0">
<path fill="${c.h1}" d="M0 1560L130 1490 230 1525 400 1440 520 1500 690 1425 800 1480 930 1435 1080 1500V1920H0Z"/>
<path fill="${c.h1s}" d="M400 1440L520 1500 640 1447 600 1560 520 1600 450 1540ZM690 1425L800 1480 860 1460 840 1560 760 1600 720 1520ZM130 1490L230 1525 290 1497 270 1580 170 1600Z"/>
<path fill="${c.h2}" d="M0 1650L160 1585 330 1640 500 1600 700 1655 880 1580 1080 1640V1920H0Z"/>
<path fill="${c.h2s}" d="M160 1585L330 1640 300 1725 200 1725ZM880 1580L1080 1640V1725H930Z"/>
<rect y="1722" width="1080" height="198" fill="${c.w}"/>
${bridge(c)}
<g fill="${c.w2}"><rect x="90" y="1762" width="230" height="5" rx="2"/><rect x="400" y="1785" width="330" height="5" rx="2"/><rect x="760" y="1758" width="240" height="5" rx="2"/><rect x="180" y="1822" width="300" height="5" rx="2"/><rect x="620" y="1838" width="280" height="5" rx="2"/></g></svg>`;
const html=c=>`<meta charset=utf8><style>
@font-face{font-family:M;src:url(file://${R}/.claude/skills/montazh-kz/fonts/Montserrat.ttf);font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:${c.bg};color:${c.ink};font-family:M;position:relative;overflow:hidden}
.a{position:absolute;left:82px;right:82px;display:flex;justify-content:space-between;align-items:baseline}
</style>${art(c)}
<div class=a style="top:268px;font-size:33px;font-weight:600"><span>STREET.KING.SEMEY</span><span>Мужская одежда</span></div>
<h1 class=a id=h style="top:490px;font-size:171px;font-weight:800;line-height:1;letter-spacing:-.015em;white-space:nowrap;left:78px">Ждём вас</h1>
<div class=a style="top:690px;font-size:49px;font-weight:600;line-height:1.22;display:block">за новыми образами<br>и стильными покупками.</div>
<div class=a style="top:872px;font-size:33px;font-weight:500"><span>Режим работы</span><span>Адрес</span></div>
<div class=a style="top:916px;font-weight:800"><span style="font-size:68px;letter-spacing:-.02em">10:00–19:00</span><span style="font-size:46px">Шакарима, 1</span></div>
<div class=a style="top:1040px">${[10,11,12,13,14,15,16,17,18,19].map(n=>`<i style="font-style:normal;width:74px;height:74px;border-radius:50%;border:3px solid ${c.ink};display:grid;place-items:center;font-size:27px;font-weight:700;${n<19?`background:${c.ink};color:${c.bg}`:''}">${n}</i>`).join('')}</div>
<div class=a style="top:1172px;font-size:42px;font-weight:800">До встречи в STREET.KING.</div>`;
(async()=>{const b=await chromium.launch(),fs=require('fs');for(const k in T){const p=await b.newPage({viewport:{width:1080,height:1920}});
 const f=path.join(require('os').tmpdir(),k+'.html');fs.writeFileSync(f,html(T[k]));await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:`${R}/Дайын/storis_rezhim_${k}.png`})}await b.close()})();
