import torch,shots,sys,os
from diffusers import Flux2KleinPipeline
p=Flux2KleinPipeline.from_pretrained("m/klein",transformer=None,vae=None,torch_dtype=torch.bfloat16)
out=torch.load("emb.pt") if os.path.exists("emb.pt") else {}
it={"hero":shots.HERO+shots.G,**{k:v[1]+shots.G for k,v in shots.S.items()}}
with torch.inference_mode():
  for k,t in it.items():
    if k in out and out[k][1]==t: continue
    e=p.encode_prompt(prompt=t,device="cpu",max_sequence_length=256)[0]; out[k]=(e.to(torch.bfloat16),t); print(k,e.shape,flush=True)
torch.save(out,"emb.pt")
