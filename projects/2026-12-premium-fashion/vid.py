import sys,os,time,torch,numpy as np,subprocess,shots,gc
from PIL import Image
from diffusers import WanImageToVideoPipeline,WanPipeline,FlowMatchEulerDiscreteScheduler,AutoencoderKLWan
torch.set_num_threads(4); R="m/wan"; os.makedirs("clip",exist_ok=True); W,H=480,832
S0=float(os.environ.get("INIT",.88))
class DMD(FlowMatchEulerDiscreteScheduler):
    def set_timesteps(self,n=None,device=None,**k): super().set_timesteps(sigmas=[S0,.757,.522],device=device)
if not os.path.exists("vemb.pt"):
    p=WanPipeline.from_pretrained(R,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    with torch.inference_mode(): E={k:p.encode_prompt(x+" Photorealistic cinematic fashion film, dark, natural realistic motion, steady lighting.",do_classifier_free_guidance=False,device="cpu")[0].clone() for k,x in shots.V.items()}
    torch.save(E,"vemb.pt"); del p; gc.collect(); print("enc ok",flush=True)
E=torch.load("vemb.pt"); vae=AutoencoderKLWan.from_pretrained(R,subfolder="vae",torch_dtype=torch.bfloat16)
p=WanImageToVideoPipeline.from_pretrained(R,vae=vae,text_encoder=None,tokenizer=None,image_encoder=None,image_processor=None,torch_dtype=torch.bfloat16); p.scheduler=DMD(shift=1.0,stochastic_sampling=True)
for a in sys.argv[1:]:
    k,n,*sd=a.split(":"); n=int(n); t=time.time(); im=Image.open(f"img/{k}.png").convert("RGB"); w,h=im.size; nh=round(w*H/W); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh)).resize((W,H),3)
    g=torch.Generator().manual_seed(int(sd[0]) if sd else 5); x=p.video_processor.preprocess(im,height=H,width=W).to(torch.bfloat16)[:,:,None].repeat(1,1,13,1,1)
    with torch.inference_mode():
        e=vae.encode(x).latent_dist.mode().float(); c=vae.config; e=(e-torch.tensor(c.latents_mean).view(1,-1,1,1,1))/torch.tensor(c.latents_std).view(1,-1,1,1,1)
        T=(n-1)//4+1; e=torch.cat([e,e[:,:,-1:].repeat(1,1,max(0,T-e.shape[2]),1,1)],2)[:,:,:T]; z=(1-S0)*e+S0*torch.randn(e.shape,generator=g)
        v=p(image=im,latents=z,prompt_embeds=E[k],height=H,width=W,num_frames=n,guidance_scale=1.0,num_inference_steps=3,output_type="np",generator=g).frames[0]
    b=(np.clip(v,0,1)*255).round().astype(np.uint8); subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p",f"clip/{k}.t.mp4"],input=b.tobytes(),check=True); os.rename(f"clip/{k}.t.mp4",f"clip/{k}.mp4"); print(k,n,round(time.time()-t),flush=True)
