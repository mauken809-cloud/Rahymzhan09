from asm import *
x=np.clip(grade(base(781)),0,255); y=np.arange(OH)[:,None,None]; x=x*(1-.75*np.clip((y-1150)/600,0,1))
im=Image.fromarray(x.astype('uint8')[...,::-1]); d=ImageDraw.Draw(im); P='/home/user/Rahymzhan09/.claude/skills/montazh-pro/fonts/Montserrat-'
d.text((540,1420),'АҚКӨНІЛ',font=ImageFont.truetype(P+'Black.ttf',168),fill='white',anchor='ms')
d.text((540,1565),'ДОСЫН',font=ImageFont.truetype(P+'Black.ttf',168),fill=(232,190,92),anchor='ms')
d.text((540,1650),'киім алғанда',font=ImageFont.truetype(P+'Bold.ttf',68),fill='white',anchor='ms')
im.save(f'{S}/cover.jpg',quality=93)
