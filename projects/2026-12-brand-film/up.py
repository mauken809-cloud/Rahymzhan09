# клип -> 24 кадр/с x4 -> jpg кадрлар (up/ID/0001.jpg), 1920x3328
import torch,sys,os,cv2,numpy as np,time,glob
from esr import load
m=load()
def one(k):
    c=cv2.VideoCapture(f"clip/{k}.mp4"); fr=[]
    while True:
        r,f=c.read()
        if not r: break
        fr.append(f)
    d=f"up/{k}"; os.makedirs(d+"_t",exist_ok=True); a=time.time()
    for i in range(0,len(fr)):
        x=torch.from_numpy(fr[i][...,::-1].copy()).permute(2,0,1)[None].float()/255
        with torch.inference_mode(): y=m(x.to(torch.bfloat16).to(memory_format=torch.channels_last)).float().clamp(0,1)[0].permute(1,2,0).numpy()
        cv2.imwrite(f"{d}_t/{i:04d}.jpg",(y[...,::-1]*255).round().astype(np.uint8),[1,93])
    os.rename(d+"_t",d); print(k,len(fr),round(time.time()-a),flush=True)
os.makedirs("up",exist_ok=True)
import shots
while True:
    left=[k for k in shots.S if not os.path.exists(f"up/{k}") and os.path.exists(f"clip/{k}.mp4")]
    for k in left: one(k)
    if os.path.exists("clip/DONE") and not left: break
    if not left: time.sleep(5)
