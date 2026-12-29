from sd import *
from lib import *
import os
D="two young handsome kazakh asian men with short black hair, one in burgundy crew neck t-shirt and navy blue trousers, one in navy blue knitted hooded cardigan and black pants, calm friendly faces, soft eyebrows"
L="young man with short dark hair speaking into microphone, navy hoodie with white drawstrings, blurred stadium background"
def line(b):
    g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype('f4'); x=np.clip(cv2.GaussianBlur(g,(0,0),6)-g,0,255); x=np.clip(x/max(np.median(x[x>8]) if (x>8).any() else 16,8)*64,0,255)
    return Image.fromarray(np.repeat(x[...,None],3,-1).astype('uint8'))
pil=lambda b:Image.fromarray(b[...,::-1].copy())
def run(shots,gap,out,lim=10**9):
    os.makedirs(f'{S}/{out}',exist_ok=True); p=load(('tile','line'))
    emb={k:p.encode_prompt(P+d,'cpu',1,False)[0] for k,d in (('D',D),('L',L))}
    for a,b in shots:
        ks=klist(a,b,gap)[:lim]
        prev=None
        for k in ks:
            fn=f'{S}/{out}/{k:04d}.png'; s=rd(k,'clean2')
            if not os.path.exists(fn):
                t=time.time(); init=s
                if prev is not None:
                    ps,po=prev; f=flow(s,ps); w=(conf(s,ps,f)*.5)[...,None]; init=(s*(1-w)+warp(po,f)*w).clip(0,255).astype('uint8')
                c=pil(s)
                r=p(prompt_embeds=emb['L' if a==1158 else 'D'],image=pil(init),control_image=[c,line(s)],controlnet_conditioning_scale=[.5,.6],strength=.55,num_inference_steps=6,guidance_scale=1.,generator=torch.Generator().manual_seed(7)).images[0]
                cv2.imwrite(fn,color(np.array(r)[...,::-1],s)); print(k,round(time.time()-t,1),flush=True)
            prev=(s,cv2.imread(fn))
if __name__=='__main__':
    if sys.argv[1]=='test': run([(640,919)],5,'ktest',6)
    else: run(SH,int(sys.argv[2]),'keys')
