"""Вся серия: голос + бит + мультик + финал с логотипом. Из корня: python3 .../golos.py, затем python3 .../sobrat.py Дайын/имя.mp4"""
import json,os,re,subprocess,sys,tempfile
P=os.path.dirname(os.path.abspath(__file__));K=P+'/../../.claude/skills/';sys.path.insert(0,K+'street-king-reels/scripts')
import zvuk
from komiks import pops,logo
TL=json.loads(re.search(r'const TL=(.*?);/\*TL',open(P+'/scene.js').read(),re.S)[1]);E=TL[-1][2];D=E+2.6;n=int(E*30);N=int(D*30)
with tempfile.TemporaryDirectory() as t:
    json.dump({'duration':D,'voice':[{'at':0,'from':0,'to':E}],'music':.75},open(t+'/p.json','w'));zvuk.main(t+'/p.json',P+'/golos.wav',t+'/m.wav')
    R=[subprocess.Popen(['node',K+'mult-skech/render.js',P,'frames',str(n*i//3),str(n*(i+1)//3),t+'/f']) for i in range(3)]
    if any([r.wait() for r in R]):sys.exit('рендер кадров не удался')
    for i in range(n,N):logo((i-n)/30,['Семей, Шәкәрім 1','2-серия жақында','@street.king.semey'],'logo_black.png').convert('RGB').save(f'{t}/f/{i:05d}.jpg',quality=95)
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',t+'/f/%05d.jpg','-i',t+'/m.wav','-i',pops({'counts':[k[0] for k in TL]},D),'-filter_complex','[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[o]','-map','[v]','-map','[o]','-ar','48000','-c:v','libx264','-preset','veryfast','-crf','19','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',sys.argv[1]],check=True)
print('видео',D)
