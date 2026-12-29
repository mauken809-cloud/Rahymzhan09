# i2v: python vid.py enc | run ids...
import torch,shots,sys,os,time,json,gc
from PIL import Image
from diffusers.utils import export_to_video
W,H,N=480,832,int(os.environ.get("NF","49"))
if sys.argv[1]=="enc":
  from transformers import UMT5EncoderModel,AutoTokenizer
  from diffusers.pipelines.wan.pipeline_wan_i2v import prompt_clean
  tk=AutoTokenizer.from_pretrained("m/wan/tokenizer"); te=UMT5EncoderModel.from_pretrained("m/wan/text_encoder",dtype=torch.bfloat16)
  only=sys.argv[2:]; o=torch.load('vemb.pt') if only else {}
  with torch.inference_mode():
    for k,(h,i,m) in shots.S.items():
      if only and k not in only: continue
      t=prompt_clean(m+" Photorealistic cinematic film, natural realistic motion, constant steady lighting, natural colors."); x=tk([t],padding="max_length",max_length=512,truncation=True,return_tensors="pt")
      n=int(x.attention_mask.sum()); e=te(x.input_ids,x.attention_mask).last_hidden_state; e[:,n:]=0; o[k]=e.to(torch.bfloat16).clone()
  torch.save(o,"vemb.pt"); print("enc ok"); sys.exit()
from diffusers import WanImageToVideoPipeline,UniPCMultistepScheduler
E=torch.load("vemb.pt")
p=WanImageToVideoPipeline.from_pretrained("m/wan",text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
import types
class DMD:   # few-step: x0 болжау + қайта шуылдату (1000,750,500,250, shift 5)
    order=1; init_noise_sigma=1.0; config=types.SimpleNamespace(num_train_timesteps=1000)
    def set_timesteps(s,n=4,device=None,**k):
        r=torch.tensor([1.,.75,.5,.25]); s.sig=5*r/(1+4*r); s.timesteps=(s.sig*1000).round().long().float(); s.i=0; s.num_inference_steps=4; s.g=torch.Generator().manual_seed(11)
    def scale_model_input(s,x,t): return x
    def step(s,v,t,x,return_dict=False,**k):
        x0=x.float()-s.sig[s.i]*v.float(); s.i+=1
        if s.i<4: n=s.sig[s.i]; x0=(1-n)*x0+n*torch.randn(x0.shape,generator=s.g)
        return (x0.to(x.dtype),)
p.scheduler=DMD()
for k in sys.argv[2:]:
  k,_,n=k.partition(":"); NN=int(n or N); f=f"clip/{k}.lat"
  if os.path.exists(f): continue
  if not os.path.exists(f"img/{k}.png"): print("no img",k,flush=True); continue
  a=time.time(); im=Image.open(f"img/{k}.png").convert("RGB"); w,h=im.size; nh=round(w*H/W); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh)).resize((W,H),3)
  with torch.inference_mode():
    lat=p(image=im,prompt_embeds=E[k],guidance_scale=1.0,num_inference_steps=4,width=W,height=H,num_frames=NN,generator=torch.Generator().manual_seed(int(os.environ.get("SEED","7"))),output_type="latent").frames
  torch.save(lat,f"clip/{k}.tmp"); os.rename(f"clip/{k}.tmp",f"clip/{k}.lat"); b=time.time(); print(k,"dit",round(b-a),flush=True)
