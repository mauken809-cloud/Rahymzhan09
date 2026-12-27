"""Раскадровка: по кадру из каждой сцены с номером, временем, текстом. python3 board.py ВЫХОД.jpg"""
import os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
P=os.path.dirname(os.path.abspath(__file__));R=P+'/../../.claude/skills/mult-skech/'
sys.stdout=open(os.devnull,'w');exec(open(P+'/gen.py').read().split('h=f"""')[0]);sys.stdout=sys.__stdout__
fn=R+'../montazh-pro/'+open(R+'font.txt').read().strip();F=lambda z:ImageFont.truetype(fn,z)
A=.0;K=[];AT={0:.6,1:.6,3:.85,6:.92,16:.7}
for i,s in enumerate(S):
    d=max(3,len(re.findall(r'\w+',s[3]))/2+.6);K.append((A,A+d,A+d*AT.get(i,.88)));A+=d
only=[int(x)-1 for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(S))
with tempfile.TemporaryDirectory() as T:
    def go(i):
        f=int(K[i][2]*30);subprocess.run(['node',R+'render.js',P,'frames',str(f),str(f+1),f'{T}/{i}'],check=True);return Image.open(f'{T}/{i}/{f:05d}.jpg').convert('RGB').resize((486,864),Image.LANCZOS)
    im=list(ThreadPoolExecutor(3).map(go,only))
n=4;w,h=516,1090;o=Image.new('RGB',(n*w+30,-(-len(im)//n)*h+30),'#141217');D=ImageDraw.Draw(o)
for j,(i,m) in enumerate(zip(only,im)):
    x,y=30+j%n*w,30+j//n*h;o.paste(m,(x,y+52));a,b,_=K[i]
    D.text((x,y+4),f'{i+1}. {S[i][0]}',font=F(28),fill='#e8b856');D.text((x+486,y+8),f'{int(a)//60}:{int(a)%60:02d}',font=F(24),fill='#999',anchor='ra')
    L=[''];
    for q in S[i][3].split():
        t=(L[-1]+' '+q).strip()
        if D.textlength(t,font=F(22))>486:L.append(q)
        else:L[-1]=t
    for r,l in enumerate(L):D.text((x,y+926+r*28),l,font=F(22),fill='#fff')
o.save(sys.argv[1],quality=88)
