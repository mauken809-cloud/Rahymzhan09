"""sobrat.py ПАПКА_ПРОЕКТА ВЫХОД.mp4 [ДО_СЕКУНДЫ] — кадры мультика + звук исходника + «поп» на каждой новой сцене + финал с логотипом."""
import json,os,subprocess,sys,tempfile
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+"/../street-king-reels/scripts")
from komiks import pops,logo
P,out=sys.argv[1:3]; p=json.load(open(P+"/plan.json",encoding="utf-8"))
src=float(subprocess.getoutput(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{p["source"]}"')); n=int(src*30); lim=float(sys.argv[3]) if len(sys.argv)>3 else n/30+p["tail"]; N=int(lim*30)
with tempfile.TemporaryDirectory() as T:
    subprocess.run(["node",D+"/render.js",P,"frames","0",str(min(n,N)),T],check=True)
    for i in range(n,N): logo((i-n)/30,p["logo_lines"],p.get("logo_file","logo_black.png")).convert("RGB").save(f"{T}/{i:05d}.jpg",quality=95)
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",T+"/%05d.jpg","-i",p["source"],"-i",pops(p,lim),"-filter_complex",f"[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]aresample=48000,afade=t=out:st={n/30-.15}:d=0.15,apad[a];[a][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[o]","-map","[v]","-map","[o]","-ar","48000","-c:v","libx264","-preset","medium","-crf","18","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-t",str(lim),"-movflags","+faststart",out],check=True)
print("видео ->",out)
