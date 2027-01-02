import numpy as np
from PIL import Image,ImageDraw,ImageFilter
im=Image.open('clean.png'); M=np.asarray(Image.open('isnet.png')).copy()
M[:,:]=np.clip((M.astype(float)-60)*255/150,0,255)
S=4
def poly(p):
    i=Image.new('L',(1080*S,1392*S)); ImageDraw.Draw(i).polygon([(x*S,y*S) for x,y in p],fill=255); return np.asarray(i.resize((1080,1392),Image.LANCZOS))
M[poly([(520,-5),(1085,-5),(1085,330),(606,304),(575,293),(541,283),(538,262),(528,232)])>0]=0
top=poly([(597,243),(629,241),(634,228),(680,214),(705,205),(730,195),(780,174),(830,154),(852,144),(880,132),(910,122),(914,124),(935,115),(957,103),(964,125),(973,155),(980,200),(984,240),(984,300),(983,334),(640,334),(606,302),(604,285),(599,262)])
M=np.maximum(M,top)
for y in range(325,800):
    r=np.where(M[y]>128)[0].max(); M[y,600:r]=255
for y in range(800,1000):
    r=np.where(M[y]>128)[0].max(); M[y,800:r]=255
m=Image.fromarray(M).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
im.putalpha(m); im.save('001-cut.png')
