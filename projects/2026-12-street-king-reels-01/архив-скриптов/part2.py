import sys,subprocess
from reel2 import *
cv2.setNumThreads(1); k=int(sys.argv[1]); E=[0,125,250,375,600]; a,b=E[k],E[k+1]
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p w{k}.mp4",shell=True,stdin=subprocess.PIPE)
cap=cv2.VideoCapture(F); pos=None; fr=None
for i in range(a,b):
    t=i/30; c=vclip(t)
    if c[2]:
        j=round((c[2]+(t-c[0])*c[3])*60)
        if pos is None or j<pos or j-pos>40: cap.set(cv2.CAP_PROP_POS_FRAMES,j); pos=j-1
        while pos<j: ok,f2=cap.read(); fr=f2 if ok else fr; pos+=1
    p.stdin.write(np.asarray(comp(fr,c,t)).tobytes())
p.stdin.close(); p.wait()
