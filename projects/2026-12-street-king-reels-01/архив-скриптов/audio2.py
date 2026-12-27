src=open('audio.py').read().split("dr=np.zeros(N)")[0].replace("N=17*SR","N=20*SR"); exec(src)
import subprocess
subprocess.run("ffmpeg -v error -y -i voc.wav -ac 1 -ar 48000 -af highpass=f=90 voc48.wav",shell=True,check=True)
w=wave.open("voc48.wav");V0=np.frombuffer(w.readframes(10**9),np.int16)/32768
A=[(.15,0,2.86),(3.0,19.25,19.97),(3.7,20.28,22.2),(5.5,22.6,23.5),(7.75,27.4,28.95),(9.1,29.25,30.12),(10.25,30.8,31.36),(10.75,31.85,34.2),(15.6,5.12,8.05)]
vo=np.zeros(N)
for t,a,b in A:
    x=V0[int(a*SR):int(b*SR)].copy(); f=int(.025*SR); x[:f]*=np.linspace(0,1,f); x[-f*2:]*=np.linspace(1,0,f*2)
    act=x[np.abs(x)>.02]; g=.16/np.sqrt((act**2).mean()) if len(act) else 1
    if a==31.85: # тихий конец фразы
        k=int(1.45*SR); r=np.ones(len(x)); r[k:]=2.4; r[k-2400:k]=np.linspace(1,2.4,2400); x*=r
    add(vo,np.tanh(x*g*1.3)/1.3,t)
bt=.5; dr=np.zeros(N);bs=np.zeros(N);ch=np.zeros(N);fx=np.zeros(N)
prog=[(43.65,[174.6,207.7,261.6,311.1]),(34.65,[138.6,174.6,207.7,261.6]),(51.91,[155.6,207.7,261.6,311.1]),(38.89,[155.6,196,233.1,293.7])]
def stab(fr,d=.42):
    n=int(d*SR);t=np.arange(n)/SR;x=sum(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*1.002*t)+.12*np.sin(6*np.pi*f*t) for f in fr); return x*np.exp(-t/.16)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.05)
def sub_(f,d):
    n=int(d*SR);t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.03)
for b in range(0,37):
    t=b*bt; f,cd=prog[(b//4)%4]
    if b!=27: add(dr,kick(),t,.8)
    if b%2: add(dr,clap(),t,.3)
    add(dr,hat(.045),t+.25,.13); add(dr,hat(.015),t+.125,.05); add(dr,hat(.015),t+.375,.05)
    add(bs,sub_(f,.2),t+.25,.42); 
    if b%4==3: add(bs,sub_(f*1.5,.11),t+.375,.36)
    if b%4 in(0,3): add(ch,stab(cd),t+(.0 if b%4==0 else .25),.075)
    if b%4==1: add(ch,stab(cd),t+.25,.075)
add(dr,kick(),18.5,.8);add(bs,sub_(43.65,1.2),18.5,.4);add(ch,stab(prog[0][1],1.2),18.5,.12)
e2=ch.copy(); 
for k,g in((.375,.4),(.75,.18)): n=int(k*SR); ch[n:]+=e2[:-n]*g
add(fx,whoosh(.45),16.32,.22); add(fx,impact(),16.75,.4)
sc=np.ones(N)
for b in range(37): i=int(b*bt*SR);n=int(.2*SR); sc[i:i+n]=np.minimum(sc[i:i+n],np.linspace(.3,1,n))
e=flt(np.abs(vo),5,"low",1); duck=1-.6*np.clip(e/.035,0,1); fade=np.ones(N);n=int(.8*SR);fade[-n:]=np.linspace(1,0,n)
M=(dr*.5+(bs+ch)*sc)*.5; M=(M+fx*.4)*duck*fade; wd=np.roll(ch*sc,500)*.12*duck*fade
L=np.stack([M+vo*1.25+wd,M+vo*1.25-wd],1); L=np.tanh(L*1.1)*.9
w=wave.open("mix2.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((L*32767).astype(np.int16).tobytes())
v=np.sqrt((vo[np.abs(vo)>.02]**2).mean())*1.25; m=np.sqrt((M[:int(13*SR)]**2).mean()); print("voice/music dB",20*np.log10(v/m))
