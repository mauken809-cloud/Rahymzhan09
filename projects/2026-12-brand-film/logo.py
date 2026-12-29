# SEMEY -> SEMEY · AYAGOZ ; қара фон тазалау
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
im=np.asarray(Image.open("/home/user/Rahymzhan09/.claude/skills/street-king-reels/assets/logo_black.png").convert("RGB")).astype(np.float32)[230:1390]
im=np.clip((im-22)*255/233,0,255)
y0,y1=1108-230,1152-230; im[y0-3:y1+3,440:652]=0
f=ImageFont.truetype("fonts/PlayfairDisplay.ttf",27); f.set_variation_by_name(b"SemiBold"); m=Image.new("L",(1080,1160)); d=ImageDraw.Draw(m); s="SEMEY · AYAGOZ"; tr=1.5; w=sum(f.getlength(c)+tr for c in s)-tr; print(w); x=545-w/2
for c in s: d.text((x,1141-230),c,font=f,fill=255,anchor="ls"); x+=f.getlength(c)+tr
a=np.asarray(m,np.float32)[...,None]/255; im=im*(1-a)+a*np.float32([205,160,88])
Image.fromarray(im.clip(0,255).astype(np.uint8)).save("logo.png")
