import torch,shots,sys,os,time,gc
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4); R="m/klein"; ids=[x.partition(":") for x in sys.argv[1:]]; I=torch.inference_mode
need=[k for k,_,_ in ids]
p=Flux2KleinPipeline.from_pretrained(R,transformer=None,vae=None,torch_dtype=torch.bfloat16); E={}
with I():
    for k in set(need): E[k]=p.encode_prompt(prompt=shots.S[k][1]+shots.L,device="cpu",max_sequence_length=256)[0]
del p; gc.collect(); print("enc ok",flush=True)
p=Flux2KleinPipeline.from_pretrained(R,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
for k,_,s in ids:
    t=time.time(); s=int(s or 7); ref=[Image.open("img/hero.png").convert("RGB").resize((432,576))] if shots.S[k][0] else None
    w,h=(768,1024) if k=="hero" else (576,1024)
    with I(): im=p(image=ref,prompt_embeds=E[k],width=w,height=h,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(s)).images[0]
    im.save(f"img/{k}_{s}.png")
    if k=="hero" and not os.path.exists("img/hero.png"): im.save("img/hero.png")
    print(k,s,round(time.time()-t),flush=True)
