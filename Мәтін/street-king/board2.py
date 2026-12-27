from reel2 import *
cap=cv2.VideoCapture(F); cw,ch=300,533; P=20; TH=84; COL=5
B=Image.new("RGB",(COL*(cw+P)+P,3*(ch+TH+P)+100),(12,12,12)); d=ImageDraw.Draw(B)
d.text((P,26),"STREET.KING · раскадровка v2 · 20 секунд · живой голос",font=font("Montserrat-Black",40),fill=GOLD)
for i,c in enumerate(V):
    t=c[0]+(c[1]-c[0])*(.72 if i in(1,3,8) else .55); fr=None
    if c[2]: cap.set(cv2.CAP_PROP_POS_MSEC,(c[2]+(t-c[0])*c[3])*1000); fr=cap.read()[1]
    x=P+(i%COL)*(cw+P); y=100+(i//COL)*(ch+TH+P); B.paste(comp(fr,c,t).resize((cw,ch),Image.LANCZOS),(x,y))
    d.text((x,y+ch+6),f"{i+1}.  {c[0]:g}–{c[1]:g} с",font=font("Montserrat-Bold",24),fill=GOLD); d.text((x,y+ch+38),c[9],font=fit(c[9],"Montserrat-Medium",24,cw),fill=(235,235,235))
B.save("/home/user/Rahymzhan09/Раскадровка/street-king_v2_раскадровка.jpg",quality=90)
