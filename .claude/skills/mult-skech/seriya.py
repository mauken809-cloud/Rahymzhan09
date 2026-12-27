"""seriya.py ПАПКА_ПРОЕКТА ВЫХОД.mp4 [ГОЛОС.wav] — мультсерия без исходного видео: кадры + своя музыка (и голос, если есть) + финал с логотипом."""
import json,os,subprocess,sys,tempfile
D=os.path.dirname(os.path.abspath(__file__)); Z=D+"/../street-king-reels/scripts"; sys.path.insert(0,Z)
from komiks import logo
P,out=sys.argv[1:3]; p=json.load(open(P+"/plan.json",encoding="utf-8")); n=int(p["logo_at"]*30); N=int(p["duration"]*30)
with tempfile.TemporaryDirectory() as T:
    subprocess.run([sys.executable,Z+"/zvuk.py",P+"/plan.json",sys.argv[3] if len(sys.argv)>3 else "-",T+"/z.wav"],check=True)
    subprocess.run(["node",D+"/render.js",P,"frames","0",str(n),T],check=True)
    for i in range(n,N): logo((i-n)/30,p["logo_lines"],p.get("logo_file","logo_black.png")).convert("RGB").save(f"{T}/{i:05d}.jpg",quality=95)
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",T+"/%05d.jpg","-i",T+"/z.wav","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-af","loudnorm=I=-14:TP=-1.5","-ar","48000","-c:v","libx264","-preset","medium","-crf","18","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-t",str(p["duration"]),"-movflags","+faststart",out],check=True)
print("видео ->",out)
