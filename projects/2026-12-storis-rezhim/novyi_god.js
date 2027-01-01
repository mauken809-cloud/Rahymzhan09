// node novyi_god.js → Дайын/storis_ng_*.png. Новогодние сторис; рисунки и цвета берутся из storis.js
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),os=require('os');
const {T,G,art,R}=require('./storis.js');
const S={
 otkryty_kz:{hi:'Құрметті достар,',h:'Ертеңнен бастап<br>жұмыстамыз!',fs:98,p:'2 қаңтардан бастап әдеттегідей<br>10:00–{do}:00. Онлайн тапсырыс<br>та қабылдаймыз.',b:'Жаңа тауарлармен күтеміз!',y:'2027'},
 otkryty_ru:{hi:'Дорогие друзья,',h:'с завтрашнего<br>дня работаем!',fs:104,p:'Со 2 января в обычном режиме,<br>10:00–{do}:00. Онлайн-заказы<br>тоже принимаем.',b:'Ждём вас, есть новые товары!',y:'2027',vid:'Мужская одежда'},
 rahmet:{hi:'Құрметті достар,',h:'2026-да бізді<br>таңдағандарыңызға<br>шексіз рақмет!',fs:80,p:'2027 жыл әр үйге береке<br>мен қуаныш әкелсін.',b:'Жаңа жылда STREET.KING-те<br>кездескенше!',y:'2027'},
 demalys:{hi:'Құрметті достар,',h:'1 қаңтар –<br>демалыс күні',fs:112,p:'2 қаңтардан бастап<br>10:00–{do}:00 жұмыс істейміз.',b:'Жаңа жылда STREET.KING-те<br>кездескенше!',y:'2027'}};
const html=(c,g,s)=>`<html lang=kk><meta charset=utf8><style>
@font-face{font-family:M;src:url(file://${R}/.claude/skills/montazh-kz/fonts/Montserrat.ttf);font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:${c.bg};color:${c.ink};font-family:M;position:relative;overflow:hidden}
.a{position:absolute;left:82px;right:82px}</style>${art(c,g)}
<div class=a style="top:268px;font-size:33px;font-weight:600;display:flex;justify-content:space-between"><span>${g.nik}</span><span>${s.vid||'Ерлер дүкені'}</span></div>
<div class=a style="top:372px"><div style="font-size:48px;font-weight:600">${s.hi}</div>
<h1 style="font-size:${s.fs}px;font-weight:800;line-height:1.08;letter-spacing:-.02em;margin-top:12px;white-space:nowrap">${s.h}</h1>
<div style="font-size:44px;font-weight:500;line-height:1.28;margin-top:34px">${s.p.replace('{do}',g.do)}</div>
<div style="font-size:44px;font-weight:800;line-height:1.28;margin-top:22px">${s.b}</div></div>
<svg width=1080 height=1920 style="position:absolute;inset:0"><text x="84" y="1318" font-family="M" font-weight="800" font-size="350" textLength="918" lengthAdjust="spacing" fill="${c.ink}">${s.y}</text></svg>`;
(async()=>{const b=await chromium.launch();
 for(const sk in S)for(const gk in G)for(const k in T){
  const p=await b.newPage({viewport:{width:1080,height:1920}}),f=path.join(os.tmpdir(),'ng.html');
  fs.writeFileSync(f,html(T[k],G[gk],S[sk]));await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:`${R}/Дайын/storis_ng_${sk}_${gk}_${k}.png`});await p.close()}
 await b.close()})();
