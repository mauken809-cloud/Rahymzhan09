import json,sys,time,torch,soundfile as sf,os
torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
from voxcpm.modules.audiovae import audio_vae_v2 as A
for c in vars(A).values():
    if isinstance(c,type) and 'decode' in c.__dict__ and c.__name__.startswith('AudioVAE'):
        o=c.decode
        c.decode=lambda s,z,sr_cond=None,o=o:o(s,z,torch.tensor([24000]) if sr_cond is None else sr_cond)
m=VoxCPM.from_pretrained("m/k5",load_denoiser=False,optimize=False,device="cpu")
sr=m.tts_model.sample_rate; print("sr",sr,flush=True)
L=json.load(open("lines2.json")); only=[x for x in sys.argv[2].split(",") if x] if len(sys.argv)>2 else None
R="Ал жанында ең қабілетті қолбасшылардың бірі — жас Қасым сұлтан жүрді. Далада атың жүйрік болса да, қаласыз мемлекеттің тынысы тар."

modes=dict(
 a=lambda t:dict(text=t,reference_wav_path="ref24.wav",cfg_value=1.6),
 b=lambda t:dict(text="(natural casual conversation, lively, fast pace)"+t,reference_wav_path="ref24.wav",cfg_value=2.0),
 c=lambda t:dict(text=t,prompt_wav_path="ref24.wav",prompt_text=R,cfg_value=1.5))
for md in sys.argv[1].split(","):
  for k,t in L:
    if only and k not in only: continue
    for sd in ([1] if len(sys.argv)<4 else map(int,sys.argv[3].split(","))):
      f=f"tts2/{k}_{md}{sd}.wav"
      if os.path.exists(f): continue
      torch.manual_seed(sd*37+int(k)); a=time.time()
      w=m.generate(inference_timesteps=12,**modes[md](t)); sf.write(f,w,sr); print(k,md,sd,round(len(w)/sr,2),"s; c/s",round(len(t)/(len(w)/sr),1),"in",round(time.time()-a),flush=True)
