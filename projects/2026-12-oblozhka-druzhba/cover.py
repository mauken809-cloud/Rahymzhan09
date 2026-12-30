# python3 cover.py кадр.png  -> kadr.jpg без старой надписи + обложки kz/ru в Дайын
import sys,cv2,numpy as np,subprocess,os
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H+'/../..')
if len(sys.argv)>1:
    im=cv2.imread(sys.argv[1]); y0,y1,x0,x1=155,225,170,960
    roi=im[y0:y1,x0:x1]; hsv=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)
    g=roi.min(axis=2).astype(int); bg=cv2.medianBlur(roi,61).min(axis=2).astype(int)
    m=(((g>bg+10)|(g>238))*255).astype('uint8'); m=cv2.dilate(m,np.ones((9,9)))
    M=np.zeros(im.shape[:2],'uint8'); M[y0:y1,x0:x1]=m
    im=cv2.inpaint(im,M,7,cv2.INPAINT_TELEA)
    cv2.imwrite(H+'/kadr.jpg',im,[1,96])
F=f'file://{R}/.claude/skills/montazh-kz/fonts/Montserrat.ttf'
T={'kz':('НАҒЫЗ ДОС','күндемейді'),'ru':('ТА САМАЯ ДРУЖБА','без зависти')}
js="const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const l of ['kz','ru']){await p.goto('file://%s/'+l+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'%s/Дайын/druzhba_обложка_'+l+'_v1.png'})}await b.close()})()"%(H,R)
for l,(a,b) in T.items():
    big='<br>'.join(a.rsplit(' ',1)) 
    fs=190 if l=='kz' else 150
    open(f'{H}/{l}.html','w').write(f'''<meta charset=utf-8><style>@font-face{{font-family:M;src:url("{F}");font-weight:100 900}}
*{{margin:0}}body{{width:1080px;height:1920px;overflow:hidden;font-family:M;background:url(kadr.jpg) 0 0/1080px 1920px;position:relative}}
.g{{position:absolute;inset:0;background:linear-gradient(180deg,#0000 42%,#0a0705cc 66%,#0a0705f5 88%)}}
.t{{position:absolute;left:80px;right:80px;bottom:290px;color:#fff}}
h1{{font-size:{fs}px;line-height:.98;font-weight:900;letter-spacing:-.005em}}
h2{{font-size:104px;line-height:1.1;font-weight:600;letter-spacing:-.03em;color:#F0B45A;margin-top:22px}}</style>
<div class=g></div><div class=t><h1>{big}</h1><h2>{b}</h2></div>''')
subprocess.run(['node','-e',js],check=True)
