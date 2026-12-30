import sys; sys.argv=["film.py","1080"]
import film as F,cv2,numpy as np
im=cv2.resize(cv2.imread("img/3e.png"),(1080,1920),interpolation=cv2.INTER_LANCZOS4); im=cv2.addWeighted(im,1.5,cv2.GaussianBlur(im,(0,0),1.6),-.5,0); g=F.grade(im)
g*=1-.9*np.clip((F.yy/1920-.47)/.13,0,1)[...,None]
F.T[:]=[(0,9,["16 ЖАСЫМДА ҮЙДЕН БАСТАДЫМ"],[],"L",50,1,.585,"x"),(0,9,["АҚША ЖОҒАЛТТЫМ…"],[],"M",94,0,.645,"x"),(0,9,["БҮГІН","2 ДҮКЕНІМ БАР"],"all","M",118,0,.772,"x")]
F.text(g,1.0); o=(np.clip(g,0,1)*255).astype(np.uint8); cv2.imwrite("cover2.jpg",o,[1,93])
c=o[240:1680]; cv2.imwrite("ref/cv.jpg",np.hstack([cv2.resize(o,(720,1280)),cv2.copyMakeBorder(cv2.resize(c,(360,480)),0,800,20,0,0)]))
