"""003_render.py видео папка_масок выход.mp4"""
import sys,os,subprocess,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); K=__import__('003_kadr')
v,o,out=sys.argv[1:]; n,e,keys=eval(open(o+'/plan.txt').read())
def g(i): return cv2.LUT(cv2.cvtColor(cv2.imread(f'{o}/f{i+1:04d}.png'),cv2.COLOR_BGR2GRAY),(255*(np.arange(256)/255)**.5).astype('uint8'))
def warp(i,k):
    m=cv2.imread(f'{o}/m{k:04d}.png',0)
    if i==k: return m.astype(float)
    f=cv2.calcOpticalFlowFarneback(g(i),g(k),None,.5,4,31,4,7,1.5,0); h,w=m.shape; y,x=np.mgrid[0:h,0:w].astype('float32')
    return cv2.remap(m,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(float)
def mask(i):
    a=max(k for k in keys if k<=i); b=min(k for k in keys if k>=i); u=0 if a==b else (i-a)/(b-a)
    return warp(i,a) if a==b else warp(i,a)*(1-u)+warp(i,b)*u
def one(i):
    cv2.setNumThreads(1); s=[mask(j) for j in (i-1,i,i+1) if 0<=j<n and sum(c<=j for c in e)==sum(c<=i for c in e)]   # сглаживание дрожания
    return K.draw(Image.open(f'{o}/f{i+1:04d}.png').convert('RGB'),Image.fromarray(np.mean(s,0).astype('uint8')),i/30).tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',v,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-crf','17','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
with ProcessPoolExecutor(4) as x:
    for b in x.map(one,range(n)): p.stdin.write(b)
p.stdin.close(); sys.exit(p.wait())
