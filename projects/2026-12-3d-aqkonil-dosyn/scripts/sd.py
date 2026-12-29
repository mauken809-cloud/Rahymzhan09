import torch,time,sys,cv2,numpy as np
from PIL import Image
from diffusers import *
S='/tmp/claude-0/s/458475721195/scratchpad'
def load(cn=('tile',)):
    torch.set_num_threads(4); T=torch.bfloat16
    c=[ControlNetModel.from_pretrained(f'{S}/m/{n}',torch_dtype=T,**({'variant':'fp16'} if n=='line' else {'use_safetensors':False})) for n in cn]
    p=StableDiffusionControlNetImg2ImgPipeline.from_pretrained(f'{S}/m/sd',controlnet=c if len(c)>1 else c[0],torch_dtype=T,variant='fp16',safety_checker=None,feature_extractor=None,requires_safety_checker=False)
    p.load_lora_weights(f'{S}/m/lcm'); p.fuse_lora(); p.unload_lora_weights()
    p.scheduler=LCMScheduler.from_config(p.scheduler.config)
    p.unet.to(memory_format=torch.channels_last); p.set_progress_bar_config(disable=True)
    return p
P="3d animated movie still, stylized 3d cartoon characters, smooth cg skin, detailed cloth, cinematic lighting, soft global illumination, octane render, clothing store interior, "
N="photo, photorealistic, 2d, sketch, blurry, deformed, bad hands, text"
