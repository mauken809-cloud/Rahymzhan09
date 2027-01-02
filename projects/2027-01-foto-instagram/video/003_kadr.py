"""Кадр ролика 003: KING за вещью, цена внизу. draw(кадр, маска, t) -> 1080x1920"""
import sys,os
from PIL import Image,ImageDraw,ImageFilter
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../.claude/skills/street-king-foto/scripts'); sys.path.insert(0,K)
from foto import font
from dizain import spaced
W,H=1080,1920
ease=lambda x:1-(1-min(1,max(0,x)))**3
_f=font(True,100); _b=_f.getbbox('KING'); F=font(True,int(100*(W-124)/(_b[2]-_b[0]))); B=F.getbbox('KING')
shade=Image.new('L',(1,H))
for y in range(H): shade.putpixel((0,y),int(255*.55*min(1,max(0,(y-1150)/300))))
shade=shade.resize((W,H))
def draw(im,m,t,top=165):
    im=im.resize((W,H),Image.LANCZOS); m=m.resize((W,H),Image.BICUBIC).point(lambda v:max(0,min(255,int((v-50)*1.6))))
    clean=im.copy(); k=ease(t/.6); L=Image.new('L',(W,H))
    ImageDraw.Draw(L).text((W/2-(B[0]+B[2])/2,top-B[1]+round(170*(1-k))),'KING',font=F,fill=int(255*k))
    im.paste((255,255,255),mask=L); im.paste(clean,mask=m)
    a=ease((t-.25)/.5); im=Image.composite(Image.new('RGB',(W,H)),im,shade.point(lambda v:int(v*a)))
    T=Image.new('L',(W,H)); d=ImageDraw.Draw(T); dx=round(-40*(1-a)); g=int(255*a)
    d.text((72+dx,1482),'СПОРТИВНАЯ ДВОЙКА',font=font(True,70),fill=g,anchor='ls')
    d.text((72+dx,1565),'24.900₸',font=font(False,64),fill=g,anchor='ls')
    f=font(True,26); w=sum(f.getlength(c)+6 for c in 'STREET.KING')-6; spaced(d,(W-110-w,1565),'STREET.KING',f,g,6)
    im.paste((0,0,0),mask=T.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.5))); im.paste((255,255,255),mask=T); return im
