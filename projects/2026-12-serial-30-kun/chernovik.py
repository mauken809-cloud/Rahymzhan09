"""Черновик серии без голоса: движение + бит + «поп» на сменах сцен. Из корня: python3 projects/2026-12-serial-30-kun/chernovik.py ВЫХОД.mp4"""
import json,os,re,subprocess,sys,tempfile
P=os.path.dirname(os.path.abspath(__file__));K=P+'/../../.claude/skills/';sys.path.insert(0,K+'street-king-reels/scripts')
import zvuk
from komiks import pops
g={'__file__':P+'/gen.py'};exec(open(P+'/gen.py').read().split('t=c=0')[0],g)
T=[0]
for s in g['S']:T.append(T[-1]+max(3,len(re.findall(r'\w+',s[3]))/2+.6))
D=T[-1];N=int(D*30)
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as t:
    json.dump({'duration':D,'voice':[],'music':.8},open(t+'/p.json','w'));zvuk.main(t+'/p.json','-',t+'/m.wav')
    R=[subprocess.Popen(['node',K+'mult-skech/render.js',P,'frames',str(N*i//3),str(N*(i+1)//3),t+'/f']) for i in range(3)]
    if any([r.wait() for r in R]):sys.exit('рендер кадров не удался')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',t+'/f/%05d.jpg','-i',t+'/m.wav','-i',pops({'counts':T[:-1]},D),'-filter_complex','[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a][2:a]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5[o]','-map','[v]','-map','[o]','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','21','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-t',str(D),'-movflags','+faststart',sys.argv[1]],check=True)
print(D)
