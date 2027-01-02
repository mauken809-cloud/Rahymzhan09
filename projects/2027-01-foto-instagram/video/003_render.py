"""003_render.py видео папка_масок выход.mp4"""
import sys,os,subprocess,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); K=__import__('003_kadr')
v,o,out=sys.argv[1:]; n,e,keys=eval(open(o+'/plan.txt').read())
R=480   # KING только вверху кадра, ниже маска не нужна
def g(i): return cv2.LUT(cv2.cvtColor(cv2.imread(f'{o}/f{i+1:04d}.png')[:R],cv2.COLOR_BGR2GRAY),(255*(np.arange(256)/255)**.5).astype('uint8'))
def warp(i,k,gi):
    m=cv2.imread(f'{o}/m{k:04d}.png',0)[:R]; sm=lambda a:cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    f=cv2.calcOpticalFlowFarneback(sm(gi),sm(g(k)),None,.5,4,25,3,7,1.5,0); h,w=m.shape; f=cv2.resize(f,(w,h))*2; y,x=np.mgrid[0:h,0:w].astype('float32')
    return cv2.remap(m,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
def mask(i):
    """Плавное среднее соседних масок плана: одна ошибка модели не даёт мерцания."""
    sh=lambda j:sum(c<=j for c in e); gi=g(i); S=W=0
    for k in keys:
        if sh(k)==sh(i) and abs(k-i)<26: w=1-abs(k-i)/26; S=S+w*warp(i,k,gi); W+=w
    return ((S/W-105)*2.2+128).clip(0,255)
def one(i):
    cv2.setNumThreads(1); im=Image.open(f'{o}/f{i+1:04d}.png').convert('RGB'); m=np.zeros((im.height,im.width),'uint8'); m[:R]=mask(i)
    return K.draw(im,Image.fromarray(m),i/30).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',v,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','17','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
with ProcessPoolExecutor(4) as x:
    for b in x.map(one,range(n)): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
