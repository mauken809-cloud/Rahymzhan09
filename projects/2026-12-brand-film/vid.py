# i2v: python vid.py enc | run ids...
import torch,shots,sys,os,time,json,gc
from PIL import Image
from diffusers.utils import export_to_video
W,H,N=480,832,int(os.environ.get("NF","49"))
if sys.argv[1]=="enc":
  from transformers import UMT5EncoderModel,AutoTokenizer
  from diffusers.pipelines.wan.pipeline_wan_i2v import prompt_clean
  tk=AutoTokenizer.from_pretrained("m/wan/tokenizer"); te=UMT5EncoderModel.from_pretrained("m/wan/text_encoder",dtype=torch.bfloat16)
  o={}
  with torch.inference_mode():
    for k,(h,i,m) in shots.S.items():
      t=prompt_clean(m+" Photorealistic cinematic film, natural realistic motion, dramatic warm golden lighting."); x=tk([t],padding="max_length",max_length=512,truncation=True,return_tensors="pt")
      n=int(x.attention_mask.sum()); e=te(x.input_ids,x.attention_mask).last_hidden_state; e[:,n:]=0; o[k]=e.to(torch.bfloat16).clone()
  torch.save(o,"vemb.pt"); print("enc ok"); sys.exit()
from diffusers import WanImageToVideoPipeline,UniPCMultistepScheduler
E=torch.load("vemb.pt")
p=WanImageToVideoPipeline.from_pretrained("m/wan",text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
p.scheduler=UniPCMultistepScheduler.from_config(p.scheduler.config,flow_shift=5.0)
for k in sys.argv[2:]:
  f=f"clip/{k}.mp4"
  if os.path.exists(f): continue
  if not os.path.exists(f"img/{k}.png"): print("no img",k,flush=True); continue
  a=time.time(); im=Image.open(f"img/{k}.png").convert("RGB"); w,h=im.size; nh=round(w*H/W); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh)).resize((W,H),3)
  with torch.inference_mode():
    lat=p(image=im,prompt_embeds=E[k],guidance_scale=1.0,num_inference_steps=4,width=W,height=H,num_frames=N,generator=torch.Generator().manual_seed(7),output_type="latent").frames
  torch.save(lat,f"clip/{k}.lat"); b=time.time(); print(k,"dit",round(b-a),flush=True)
  with torch.inference_mode():
    v=p.vae; mean=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1); std=1/torch.tensor(v.config.latents_std).view(1,-1,1,1,1)
    z=(lat.float()/std+mean).to(torch.bfloat16); x=v.decode(z,return_dict=False)[0]; fr=p.video_processor.postprocess_video(x.float(),output_type="np")[0]
  export_to_video(list(fr),f"clip/{k}_t.mp4",fps=24,quality=10); os.rename(f"clip/{k}_t.mp4",f); print(k,"vae",round(time.time()-b),flush=True)
