from lib import *
import json
cv2.setNumThreads(1); r=[]
for a,b in SH:
    ks=list(range(a,b,5)); ks=[k for k in ks if b-k>1]+[b]
    for p,n in zip(ks,ks[1:]):
        t=(p+n)//2
        if t in(p,n): continue
        s,x,y=rd(t),rd(p),rd(n); c=np.maximum(conf(s,x,flow(s,x)),conf(s,y,flow(s,y)))
        r.append((float((c<.45).mean()),p,n))
r.sort(reverse=True); json.dump(r,open(f'{S}/hard.json','w'))
print([(round(x,3),p) for x,p,n in r[::12]]); print(sorted(p for x,p,n in r[:60]))
