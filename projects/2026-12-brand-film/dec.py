# ресми Wan VAE: латент -> mp4
import torch,glob,os,time,imageio
from diffusers import AutoencoderKLWan
v=AutoencoderKLWan.from_pretrained("m/wan/vae",torch_dtype=torch.bfloat16).eval()
for m in v.modules():
    if isinstance(m,torch.nn.Conv3d): m.weight.data=m.weight.data.to(memory_format=torch.channels_last_3d)
    elif isinstance(m,torch.nn.Conv2d): m.weight.data=m.weight.data.to(memory_format=torch.channels_last)
me=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1); sd=torch.tensor(v.config.latents_std).view(1,-1,1,1,1)
for l in sorted(glob.glob("clip/*.lat")):
    f=l[:-4]+".mp4"
    if os.path.exists(f): continue
    a=time.time(); z=(torch.load(l).float()*sd+me).to(torch.bfloat16)
    with torch.inference_mode(): x=v.decode(z,return_dict=False)[0][0].float().clamp(-1,1)
    w=imageio.get_writer(f+".part.mp4",fps=24,quality=10,macro_block_size=8)
    for i in range(x.shape[1]): w.append_data(((x[:,i].permute(1,2,0)+1)*127.5).round().numpy().astype("uint8"))
    w.close(); os.rename(f+".part.mp4",f); print(f,round(time.time()-a),flush=True)
