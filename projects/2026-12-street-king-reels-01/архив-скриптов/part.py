import sys,subprocess
from reel import *
cv2.setNumThreads(1); k=int(sys.argv[1]); n=510; a,b=[0,130,262,392,n][k],[0,130,262,392,n][k+1]
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p seg{k}.mp4",shell=True,stdin=subprocess.PIPE)
cap=cv2.VideoCapture(F); pos=None; fr=None
for i in range(a,b):
    t=i/30; c=clip(t+1e-6); u=0
    if c[2]:
        s,u=src(c,t); j=round(s*60)
        if pos is None or j<pos or j-pos>40: cap.set(cv2.CAP_PROP_POS_FRAMES,j); pos=j-1
        while pos<j: ok,f2=cap.read(); fr=f2 if ok else fr; pos+=1
    im=np.asarray(compose(fr,c,u,t)).astype(np.float32) if c[2] is None else None
    if c[2]:
        x=grade(crop(fr,c[4]+(c[5]-c[4])*u,c[6],c[7],c[8]))
        din,dout=t-c[0],c[1]-t
        q=max(0,1-din/.13) if c[0]>0 else 0; r=max(0,1-dout/.1); m=max(q,r)
        if m>0:   # zoom-whip
            z=1+.22*m*m; M=cv2.getRotationMatrix2D((540,960),0,z); x=cv2.warpAffine(x,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
            kz=int(110*m)|1; x=cv2.blur(x,(1,kz) if C.index(c)%2 else (kz,1))
        x=x*VG; tt=next((g for g in T if g[0]<=t<g[1]),None)
        if tt: x=x*SH
        if 1<=t<1.2: x=x+(255-x)*(.75*(1-(t-1)/.2))
        im=Image.fromarray(np.clip(x,0,255)[...,::-1].astype(np.uint8))
        im=np.asarray(title(im,tt[2],t-tt[0]) if tt else im)
    p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
