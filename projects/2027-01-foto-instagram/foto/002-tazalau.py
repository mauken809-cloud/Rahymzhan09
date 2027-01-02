"""Убирает красную плашку с коробки и восстанавливает верх букв adidas, срезанный ею."""
import sys, numpy as np
from PIL import Image
A=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float); O=A.copy()
def sm(r,n=25):
    p=np.pad(r,((n,n),(0,0)),'edge'); k=np.ones(2*n+1)/(2*n+1)
    return np.stack([np.convolve(p[:,c],k,'valid') for c in range(3)],1)
t=sm(np.median(A[868:873],0)); b=sm(np.median(A[1034:1042],0))
rng=np.random.default_rng(2); N=rng.normal(0,1.2,A.shape[:2])
for x0,y0,x1,y1 in ((316,873,764,947),(350,940,730,994)):
    for y in range(y0,y1):
        u=(y-872)/(1036-872); new=t[x0:x1]*(1-u)+b[x0:x1]*u+N[y,x0:x1,None]
        f=np.minimum(1,np.minimum(np.arange(x1-x0)+1,x1-x0-np.arange(x1-x0))/4)[:,None]
        O[y,x0:x1]=O[y,x0:x1]*(1-f)+new*f
w=np.array([222,216,216.])
def bar(x0,x1,y0,y1):
    for y in range(y0-1,y1):
        for x in range(x0-1,x1+2):
            k=min(1,max(0,min(x-x0+1,x1-x+1)/2))*min(1,(y-y0+1.5)/2); O[y,x]=O[y,x]*(1-k)+w*k
bar(494,503,984,994); bar(547,556,984,994); bar(507,515,984,991)
Image.fromarray(O.clip(0,255).astype('uint8')).save(sys.argv[2])
