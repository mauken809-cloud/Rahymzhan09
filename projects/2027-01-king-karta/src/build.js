const {chromium}=require('playwright');const d=__dirname;(async()=>{const b=await chromium.launch();
for(const c of ['semey','ayagoz']){const p=await b.newPage({deviceScaleFactor:5});await p.goto('file://'+d+'/karta.html?c='+c);await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:d+'/../king-karta_'+c+'_baspa.pdf',preferCSSPageSize:true,printBackground:true});
// көру үшін: 3 мм қиылатын шетсіз, 90×50 мм
const m=96/25.4;for(const [i,n] of [['a','aldy'],['b','arty']]){const r=await p.locator('#'+i).boundingBox();await p.screenshot({path:`${d}/../king-karta_${c}_${n}.png`,fullPage:true,clip:{x:r.x+3*m,y:r.y+3*m,width:90*m,height:50*m}})}
}await b.close()})()
