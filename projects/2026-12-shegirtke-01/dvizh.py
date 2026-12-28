"""Оживление кадра: FastWan2.2-TI2V-5B (Apache 2.0) на процессоре.
python3 dvizh.py text ПАПКА            — тексты (один раз)
python3 dvizh.py go ПАПКА ШИР ВЫС КАДР [КАДР ...] — ПАПКА/КАДР.mp4, длина из plan.json"""
import sys,os,time,json,torch,numpy as np
from PIL import Image
R="FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"; mode,K=sys.argv[1:3]
E=" Realistic film, natural motion, steady camera with a slow push-in, green grasshopper insect characters."
D={"1":"The skinny grasshopper in the brown sweater talks sadly and shakes the empty bread bag, the grasshopper in the striped shirt turns his head and looks at him, antennae sway.",
"2":"The grasshopper in the striped undershirt is angry and frowning, with heavy eyebrow ridges and fangs, he scolds strictly, his mouth opens and closes, he shakes his raised finger and holds banknotes, antennae sway.",
"3":"Static camera. The skinny grasshopper in the brown knitted sweater with holes and grey trousers stands upright holding banknotes at the shop window with black puffer jackets, amazed, his mouth opens and closes as he talks, eyes wide, snow falls, antennae tremble. The STREET.KING sign stays still.",
"4":"Static camera. The grasshopper in sunglasses, black puffer jacket and white sneakers walks slowly in place in the doorway carrying a black STREET.KING shopping bag in his hand, whole body in frame, the bag swings gently, light haze behind him.",
"5":"The grasshopper shouts furiously, mouth opens wide, head shakes, eyes bulge, antennae vibrate.",
"6":"The grasshopper in the black jacket talks with a smug smile, mouth moves, he lowers his sunglasses and tilts his head.",
"7":"Two grasshoppers run fast toward the camera on a snowy street, the one behind waves a wooden rolling pin, handheld camera, snow falling.",
"8":"Two grasshoppers in black jackets nod and pose confidently, the left one speaks, antennae sway, camera slowly pushes in, light snow."}
torch.set_num_threads(4); t=time.time()
from diffusers import WanImageToVideoPipeline,WanPipeline,FlowMatchEulerDiscreteScheduler
class DMD(FlowMatchEulerDiscreteScheduler):  # 3 шага FastWan: 1000, 757, 522, между ними новый шум
    def set_timesteps(self,n=None,device=None,**k): super().set_timesteps(sigmas=[float(os.environ.get('INIT',1.0)),.757,.522],device=device)
if mode=="text":
    p=WanPipeline.from_pretrained(R,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    with torch.no_grad():
        for k,x in D.items(): torch.save(p.encode_prompt(x+E,do_classifier_free_guidance=False,device="cpu")[0],f"{K}/w{k}.pt")
    print("текст",round(time.time()-t)); sys.exit()
w,h=int(sys.argv[3]),int(sys.argv[4]); jobs=sys.argv[5:]
import subprocess
def save(v,path):  # v: (кадры,h,w,3) 0..1
    a=(np.clip(np.asarray(v),0,1)*255).round().astype(np.uint8)
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{a.shape[2]}x{a.shape[1]}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",path],input=a.tobytes(),check=True)
save(np.random.rand(5,h,w,3),f"{K}/_test.mp4")
from diffusers import AutoencoderKLWan
vae=AutoencoderKLWan.from_pretrained(R,subfolder="vae",torch_dtype=torch.bfloat16)
p=WanImageToVideoPipeline.from_pretrained(R,vae=vae,text_encoder=None,tokenizer=None,image_encoder=None,image_processor=None,torch_dtype=torch.bfloat16)
p.scheduler=DMD(shift=1.0,stochastic_sampling=True)
assert p.config.expand_timesteps
plan={x["k"]:x["d"] for x in json.load(open(os.path.dirname(os.path.abspath(__file__))+"/plan.json"))}
for k in jobs:
    t=time.time(); n=int(np.ceil(plan[k]*24/4))*4+1
    im=Image.open(next(q for q in (f"{K}/{k}cb.png",f"{K}/{k}b.png",f"{K}/{k}.png") if os.path.exists(q))).convert("RGB").resize((w,h),Image.LANCZOS)
    z=None; g=torch.Generator().manual_seed(int(os.environ.get("SEED",5)))
    if "INIT" in os.environ:  # старт не с чистого шума, а с исходного кадра: лицо героя сохраняется лучше (INIT=0.9–0.95)
        s0=float(os.environ["INIT"]); x=p.video_processor.preprocess(im,height=h,width=w).to(torch.bfloat16)[:,:,None].repeat(1,1,13,1,1)
        with torch.no_grad(): e=vae.encode(x).latent_dist.mode().float()
        c=vae.config; e=(e-torch.tensor(c.latents_mean).view(1,-1,1,1,1))/torch.tensor(c.latents_std).view(1,-1,1,1,1)
        T=(n-1)//4+1; e=torch.cat([e,e[:,:,-1:].repeat(1,1,T-e.shape[2],1,1)],2)
        z=(1-s0)*e+s0*torch.randn(e.shape,generator=g)
    v=p(image=im,latents=z,prompt_embeds=torch.load(f"{K}/w{k}.pt"),height=h,width=w,num_frames=n,guidance_scale=1.0,num_inference_steps=3,output_type="np",generator=g).frames[0]
    save(v,f"{K}/{k}{os.environ.get('SUF','')}.mp4"); print(k,n,round(time.time()-t),flush=True)
