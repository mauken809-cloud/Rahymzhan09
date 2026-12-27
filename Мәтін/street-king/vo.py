import wave,sys,subprocess,warnings; warnings.simplefilter("ignore")
from piper import PiperVoice,SynthesisConfig
P=["Семей, зима не повод одеваться скучно!","Тёплые куртки, кардиганы, двойки и зимние кроссовки.","Весь образ в одном месте!","Стрит Кинг. Шакарима один.","Приходи на примерку!"]
m=PiperVoice.load("v/denis-ru_RU-denis-medium.onnx",config_path="v/denis-ru_RU-denis-medium.onnx.json")
for i,t in enumerate(P):
    with wave.open(f"p{i}.wav","wb") as w: m.synthesize_wav(t,w,syn_config=SynthesisConfig(length_scale=.99))
    subprocess.run(f"ffmpeg -v error -y -i p{i}.wav -af 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=80,equalizer=f=160:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5' -ar 48000 -ac 1 q{i}.wav".replace("{i}",str(i)),shell=True,check=True)
    print(i,subprocess.getoutput(f"ffprobe -v error -show_entries format=duration -of csv=p=0 q{i}.wav"))
