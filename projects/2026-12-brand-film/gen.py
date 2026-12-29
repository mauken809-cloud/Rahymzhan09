import torch,shots,sys,os,time
from PIL import Image
from diffusers import Flux2KleinPipeline
E=torch.load("emb.pt"); p=Flux2KleinPipeline.from_pretrained("m/klein",text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
W,H=576,1024
seed=int(sys.argv[1]); ids=sys.argv[2].split(",") if len(sys.argv)>2 else ["hero"]+list(shots.S)
if ids==["all"]: ids=list(shots.S)
for k in ids:
  f=f"img/{k}_{seed}.png"
  if os.path.exists(f): continue
  a=time.time(); im=None
  if k!="hero" and shots.S[k][0]: im=[Image.open("img/hero.png").convert("RGB").resize((432,576))]
  sz=(768,1024) if k=="hero" else (W,H)
  with torch.inference_mode():
    r=p(image=im,prompt_embeds=E[k][0],width=sz[0],height=sz[1],num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(seed)).images[0]
  r.save(f); print(k,round(time.time()-a),"s",flush=True)
