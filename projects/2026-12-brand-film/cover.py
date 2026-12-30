import sys; sys.argv=["film.py","1080"]
import film as F,cv2,numpy as np
im=cv2.imread("img/h1.png"); im=cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.5,cv2.GaussianBlur(im,(0,0),1.6),-.5,0)
M=np.float32([[1.2,0,-150],[0,1.2,0]]); im=cv2.warpAffine(im,M,(1080,1920),borderMode=cv2.BORDER_REPLICATE); g=F.grade(im)
g*=1-.88*np.clip((F.yy/1920-.46)/.16,0,1)[...,None]
F.T[:]=[(0,9,["STREET KING","ДҮКЕНІНІҢ ТАРИХЫ"],[0],"M",72,0,.592,"x"),(0,9,["БӘРІ ҚАЛАЙ","БАСТАЛДЫ?"],[1],"M",132,0,.738,"x"),(0,9,["SEMEY  ·  AYAGOZ"],[],"L",42,12,.848,"x")]
F.text(g,1.0); o=(np.clip(g,0,1)*255).astype(np.uint8); cv2.imwrite("cover.jpg",o,[1,93])
c=o[240:1680]; cv2.imwrite("ref/cv.jpg",np.hstack([cv2.resize(o,(720,1280)),cv2.copyMakeBorder(cv2.resize(c,(360,480)),0,800,20,0,0)]))
