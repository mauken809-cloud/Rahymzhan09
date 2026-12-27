import sys,torch,wave,numpy as np
import types;sys.modules['misaki.en']=types.ModuleType('misaki.en');sys.modules['misaki.en'].MToken=object;sys.modules['misaki.en'].G2P=object
from kokoro.model import KModel
from misaki import espeak
g=espeak.EspeakG2P(language='kk');m=KModel(repo_id='hexgrad/Kokoro-82M',config='kz/config.json',model='kz/kokoro_kazakh.pth').eval();vp=torch.load('kz/km_m1.pt',map_location='cpu',weights_only=True)
T=['Сәлем! Менің атым Нұрлан.','Мен отыз күнде стилімді толық өзгертемін.','Міне, менің шкафым.','Бір ескі күрте, бір созылған худи.','Болды, басқа ештеңе жоқ.'];o=[]
for t in T:
    p,_=g(t);a=m(p,vp[min(len(p)-1,vp.shape[0]-1)],speed=1.3).detach().numpy();o+=[a,np.zeros(2400)]
x=np.concatenate(o);w=wave.open('v3.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes());print(len(x)/24000,abs(x).max())
