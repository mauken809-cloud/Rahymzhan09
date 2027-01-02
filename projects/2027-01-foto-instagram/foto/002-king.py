"""KING за обувью на родном фоне. 002-king.py чистое_фото isnet.onnx папка"""
import sys,os,numpy as np,onnxruntime as ort
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../.claude/skills/street-king-foto/scripts'))
from foto import font,extend
from dizain import spaced
im=Image.open(sys.argv[1]).convert('RGB'); s=ort.InferenceSession(sys.argv[2])
x=(np.asarray(im.resize((1024,1024),3))/255.-.5).transpose(2,0,1)[None].astype('float32')
o=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(); o=(o-o.min())/(o.max()-o.min())
m=Image.fromarray((((o-.25)/.5).clip(0,1)*255).astype('uint8')).resize(im.size,3).filter(ImageFilter.GaussianBlur(.6)); m.save(sys.argv[3]+'/002-mask.png')
def text(W,H,dy):
    c=Image.new('L',(W,H)); d=ImageDraw.Draw(c); f=font(True,100); b=f.getbbox('KING'); f=font(True,int(100*(W-114)/(b[2]-b[0]))); b=f.getbbox('KING')
    d.text((W/2-(b[0]+b[2])/2,48+dy-b[1]),'KING',font=f,fill=255); return c
def small(im,dy):
    d=ImageDraw.Draw(im)
    d.text((120,930+dy),'ЗИМНИЕ КРОССОВКИ',font=font(True,66),fill='white',anchor='ls')
    d.text((120,1010+dy),'19.900₸',font=font(False,54),fill='white',anchor='ls')
    f=font(True,26); w=sum(f.getlength(c)+6 for c in 'STREET.KING')-6; spaced(d,(955-w,1010+dy),'STREET.KING',f,'white',6)
for n,col in (('white',(255,255,255)),('navy',(20,33,56))):
    for tag,H in (('post',1080),('story',1920)):
        dy=0 if H==1080 else round((H-1080)*.3); b=im.copy() if not dy else extend(im,1080,H); mm=Image.new('L',(1080,H)); mm.paste(m,(0,dy))
        clean=b.copy(); b.paste(col,mask=text(1080,H,dy)); b.paste(clean,mask=mm); small(b,dy)
        b.save(f'{sys.argv[3]}/002-krossovki_king-{n}_{tag}.jpg',quality=95,subsampling=0)
