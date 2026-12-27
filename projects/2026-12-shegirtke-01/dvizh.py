"""Оживление кадра: FastWan2.2-TI2V-5B (Apache 2.0) на процессоре.
python3 dvizh.py text ПАПКА            — тексты (один раз)
python3 dvizh.py go ПАПКА КАДР СЕК ШИР ВЫС  — ролик ПАПКА/КАДР.mp4"""
import sys,os,time,json,torch,numpy as np
from PIL import Image
R="FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"; mode,K=sys.argv[1:3]
E=" Realistic film, natural motion, steady camera with a slow push-in, green grasshopper insect characters."
D={"1":"The skinny grasshopper in the brown sweater talks sadly and shakes the empty bread bag, the grasshopper in the striped shirt turns his head and looks at him, antennae sway.",
"2":"The grasshopper in the striped undershirt speaks strictly, his mouth opens and closes, he shakes his raised finger and holds out banknotes, antennae sway.",
"3":"The grasshopper leans toward the glowing shop window, amazed, mouth opens, eyes widen, snow falls, antennae tremble.",
"4":"The grasshopper in the black puffer jacket walks confidently forward toward the camera through the doorway, light haze moves behind him.",
"5":"The grasshopper shouts furiously, mouth opens wide, head shakes, eyes bulge, antennae vibrate.",
"6":"The grasshopper in the black jacket talks with a smug smile, mouth moves, he lowers his sunglasses and tilts his head.",
"7":"Two grasshoppers run fast toward the camera on a snowy street, the one behind waves a slipper, handheld camera, snow falling.",
"8":"Two grasshoppers in black jackets nod and pose confidently, the left one speaks, antennae sway, camera slowly pushes in, light snow."}
torch.set_num_threads(4); t=time.time()
from diffusers import WanImageToVideoPipeline,WanPipeline,FlowMatchEulerDiscreteScheduler
class DMD(FlowMatchEulerDiscreteScheduler):  # 3 шага FastWan: 1000, 757, 522, между ними новый шум
    def set_timesteps(self,n=None,device=None,**k): super().set_timesteps(sigmas=[1.0,.757,.522],device=device)
if mode=="text":
    p=WanPipeline.from_pretrained(R,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    with torch.no_grad():
        for k,x in D.items(): torch.save(p.encode_prompt(x+E,do_classifier_free_guidance=False,device="cpu")[0],f"{K}/w{k}.pt")
    print("текст",round(time.time()-t)); sys.exit()
k,sec,w,h=sys.argv[3],float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
from diffusers import AutoencoderKLWan
from diffusers.utils import export_to_video
vae=AutoencoderKLWan.from_pretrained(R,subfolder="vae",torch_dtype=torch.bfloat16)
p=WanImageToVideoPipeline.from_pretrained(R,vae=vae,text_encoder=None,tokenizer=None,image_encoder=None,image_processor=None,torch_dtype=torch.bfloat16)
p.scheduler=DMD(shift=1.0,stochastic_sampling=True)
assert p.config.expand_timesteps
n=int(np.ceil(sec*24/4))*4+1; im=Image.open(next(q for q in (f"{K}/{k}cb.png",f"{K}/{k}b.png",f"{K}/{k}.png") if os.path.exists(q))).convert("RGB").resize((w,h),Image.LANCZOS)
v=p(image=im,prompt_embeds=torch.load(f"{K}/w{k}.pt"),height=h,width=w,num_frames=n,guidance_scale=1.0,generator=torch.Generator().manual_seed(5),num_inference_steps=3).frames[0]
export_to_video(v,f"{K}/{k}.mp4",fps=24,quality=9); print(k,n,round(time.time()-t))
