"""Қара двойка алдынан: снимок клиента (вырезан BiRefNet_lite, MIT) → слои кеуде / қолдар / шалбар. Лицо и кисти заменены чёрным манекеном."""
import cv2,numpy as np
SW,SH=1000,1300; Y,X=np.mgrid[:SH,:SW].astype(np.float32)
def pm(pts,f=1.0): m=np.zeros((SH,SW),np.uint8); cv2.fillPoly(m,[np.int32(pts)],255); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),f)
def layers(src,dene):
    s=cv2.imread(src,cv2.IMREAD_UNCHANGED).astype(np.float32); c=s[...,:3].copy(); a=s[...,3]/255
    for q in([(655,350),(700,390),(700,440),(669,440),(666,415),(661,385)],[(622,905),(650,905),(650,965),(619,965)],[(350,985),(370,985),(378,1040),(350,1040)]): a=a*(1-pm(q))
    a=np.clip((cv2.GaussianBlur(cv2.erode(a,np.ones((3,3))),(0,0),.8)-.1)/.85,0,1)
    g=c.mean(2); skin=((c[...,2]-c[...,0]>14)&(g>32)).astype(np.uint8); hz=pm([(300,652),(382,652),(420,712),(404,762),(300,765)],.5)+pm([(612,604),(664,604),(664,715),(615,712),(596,672),(597,640)],.5)
    hand=cv2.GaussianBlur(cv2.morphologyEx((skin*(hz>.4)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),.9)
    a=a*(1-cv2.GaussianBlur(((hz>.4)&(g>135)&(skin<1)&(hand<.5)).astype(np.float32),(0,0),1).clip(0,.5)*2)
    red=np.clip((c[...,2]-c[...,1]-8)/14,0,1)*(Y>780)*(1-hand); c=c*(1-red[...,None])+(np.minimum(c[...,0],c[...,1])*.8)[...,None]*red[...,None]
    ln=pm([(505,1006),(590,1006),(590,1020),(505,1020)],2)[...,None]; c=c*(1-ln)+np.roll(c,26,0)*ln
    shoe=(np.clip((Y-1085-(X<500)*28)/10,0,1))[...,None]; logo=pm([(470,276),(504,276),(505,320),(474,320)],1)[...,None]; cl=(c*.35+c.mean(2,keepdims=True)*.65)*1.12+5; edge=np.clip(cl.mean(2)/38,1,9)[...,None]; cl=cl/edge**.75; c=cl*(1-np.maximum(shoe,logo))+(c*1.08+3)*np.maximum(shoe,logo)   # ткань чуть светлее, пересвет по краю убран
    # лицо → манекен
    M=np.float32([[.92,0,478-500*.92],[0,.98,20]]); h=cv2.warpAffine(dene[...,:3].astype(np.float32),M,(SW,SH)); op=pm([(436,50),(462,36),(492,42),(514,62),(523,100),(521,145),(508,185),(493,214),(476,205),(450,180),(434,140),(427,95)],3); nk=cv2.GaussianBlur(cv2.dilate(op,np.ones((25,25))),(0,0),4)[...,None]; c=c*(1-nk)+np.minimum(c.mean(2,keepdims=True),24)*nk; vg=np.clip(cv2.GaussianBlur(op,(0,0),14)*1.25-.12,.15,1); c=c*(1-op[...,None])+h*(op*vg*.9)[...,None]
    hg=cv2.GaussianBlur(g,(0,0),.7); c=c*(1-hand[...,None])+(24+np.clip(hg-95,-70,80)*.22)[...,None]*np.float32([1,.98,.97])*hand[...,None]
    AL=pm([(345,258),(376,308),(373,400),(364,470),(365,545),(372,600),(383,640),(386,656),(300,665),(200,650),(200,300),(290,270)]); AR=pm([(640,240),(611,276),(608,400),(606,480),(605,575),(612,612),(675,622),(720,580),(720,300)])
    L={}; hl,hr=hand*(X<500),hand*(X>500); L[-1]=np.dstack([c,a*np.maximum(AL,hl)]); L[1]=np.dstack([c,a*np.maximum(AR,hr)])
    hem=pm([(0,0),(1000,0),(1000,628),(603,629),(500,640),(384,650),(0,650)],.8); t=c.copy(); sl=np.interp(Y[:,0],[258,308,400,470,545,600,650],[345,376,373,364,365,372,384]); sr=np.interp(Y[:,0],[240,276,400,480,575,630],[640,611,608,606,604,602]); sh=np.clip((Y-285)/45,0,1); ta=a*hem*(1-AL*sh)*(1-AR*sh)*(1-hand)
    for y in range(262,650):
        l,r=int(sl[y])+4,int(sr[y])-4; e=min(10,max(0,(y-262)//2)); t[y,l-e:l]=t[y,l:l+e][::-1]*np.linspace(.6,1,e)[:,None]; t[y,r:r+e]=t[y,r-e:r][::-1]*np.linspace(1,.6,e)[:,None]; ta[y,l-e:l+3]=np.maximum(ta[y,l-e:l+3],hem[y,l]); ta[y,r-3:r+e]=np.maximum(ta[y,r-3:r+e],hem[y,r])
    L["t"]=np.dstack([t,ta])
    q=c.copy(); qa=a*(1-hem); hm=cv2.dilate((hand>.05).astype(np.uint8),np.ones((9,9)))>0; le=np.interp(Y[:,0],[600,645,690,764],[374,372,354,350]); re=np.interp(Y[:,0],[600,630,690,764],[596,600,622,629.5])
    for y in range(590,765):
        yy=max(y,662); l,r=int(le[y]),int(re[y]); src=q[yy].copy()
        if y<662: q[y,l:r]=src[l:r]
        if y<765: q[y,l:416]=src[416:416+416-l][::-1]*np.linspace(.94,1,416-l)[:,None]; q[y,590:r]=src[590-(r-590):590][::-1]*np.linspace(1,.94,r-590)[:,None]
        b=np.clip((y-745)/20,0,1); qa[y]=b*qa[y]+(1-b)*np.clip((np.arange(SW)-l)/1.5,0,1)*np.clip((r-np.arange(SW))/1.5,0,1)
    L["l"]=np.dstack([q,qa]); return L
