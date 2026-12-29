# SRVGGNet x4 (Real-ESRGAN general) : кадрды 480x832 -> 1080x1920
import torch,torch.nn as nn,torch.nn.functional as F
class SR(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); s.up=up; b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b.append(nn.Conv2d(nf,3*up*up,3,1,1)); s.body=nn.ModuleList(b); s.ps=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.ps(o)+F.interpolate(x,scale_factor=s.up,mode="nearest")
def load():
    m=SR(); d=torch.load("esr.pth",map_location="cpu"); m.load_state_dict(d.get("params_ema",d.get("params",d))); return m.eval().to(torch.bfloat16).to(memory_format=torch.channels_last)
