"""KING кэшбэк есеп кестесі. python3 src/keste.py ШЫҒУ.xlsx"""
import sys,datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.styles.protection import Protection
N=2000; K=1000; L=N+1
GOLD='E2B65A'; fill=lambda c:PatternFill('solid',fgColor=c)
HF=Font(name='Arial',size=10,bold=True,color=GOLD); BF=Font(name='Arial',size=11); IN=Font(name='Arial',size=11,color='0000FF')
thin=Border(bottom=Side(style='thin',color='DDD5C3')); T='#,##0\\ "₸"'; D='dd.mm.yyyy'
wrap=Alignment(wrap_text=True,vertical='center',horizontal='center')
wb=Workbook()
def sheet(name,widths,tab='000000'):
    w=wb.create_sheet(name); w.sheet_properties.tabColor=tab; w.sheet_view.showGridLines=False
    for c,x in widths.items(): w.column_dimensions[c].width=x
    return w
def head(w,r,vals,h=42):
    w.row_dimensions[r].height=h
    for i,v in enumerate(vals,1):
        c=w.cell(r,i,v); c.font=HF; c.fill=fill('14100A'); c.alignment=wrap
def put(w,a,v,f=None,font=BF,fl=None,al=None):
    c=w[a]; c.value=v; c.font=font
    if f:c.number_format=f
    if fl:c.fill=fill(fl)
    if al:c.alignment=al
    return c
wb.remove(wb.active)
# ---------- Нұсқау
g=sheet('Нұсқау',{'A':4,'B':78},GOLD)
txt=[('KING кэшбэк: қалай қолдану керек',1),('Тек сары ұяшықтарға жазасың. Қалғаны өзі есептеледі, оларға тиме.',0),
('Клиент келгенде',1),('1. «Сату» бетін аш, келесі бос жолды тап.',0),('2. Күнін, телефонын және чек сомасын жаз.',0),
('3. «Кэшбэк бар» және «Ең көбі» бағанын қара: клиентке қанша кэшбэк жұмсай алатынын айт.',0),
('4. Клиент кэшбэкпен төлегісі келсе, соманы «Кэшбэкпен төледі» бағанына жаз. Келмесе, бос қалдыр.',0),
('5. «Ақшамен алу керек» бағанындағы соманы ал. Дүкенді таңда.',0),
('Мысал',1),('03.02.2027 | 87001234567 | чек 40 000 ₸ → жаңа кэшбэк 2 000 ₸ (Silver, 5%)',0),
('05.03.2027 | 87001234567 | чек 30 000 ₸, кэшбэкпен 2 000 ₸ → ақшамен 28 000 ₸, жаңа кэшбэк 1 400 ₸',0),
('Ережелер',1),('Кэшбэк тек ақшамен төленген сомадан есептеледі және келесі күннен бастап жұмсалады.',0),
('Деңгей соңғы 6 айдағы бұрынғы чектер бойынша анықталады. Жаңа деңгей келесі сатып алудан бастап жұмыс істейді.',0),
('180 күн сатып алмаса, бүкіл кэшбэк күйеді. Әр сатып алу мерзімін ұзартады.',0),
('Жеңілдіктегі тауарды бұл кестеге жазба: оған кэшбэк жүрмейді.',0),
('Киім толық қайтарылса, сол жолдың чек сомасын және кэшбэгін 0 қыл. Бір бөлігі қайтарылса, соманы азайт.',0),
('Жолдарды өшірме, сұрыптама, араларына жол қоспа. Сатуды күн ретімен жаз.',0),
('Басқа беттер',1),('Тексеру: клиент «менде қанша бар?» деп сұраса, нөмірін жаз.',0),
('Клиенттер: барлық клиенттің тізімі. «Еске салу керек» деп тұрса, кэшбэгі 30 күнде күйеді, WhatsApp-қа жаз.',0),
('Есеп: ай сайынғы сатылым және кэшбэкке кеткен шығын.',0),('Баптау: пайыздар мен шектер. Оны тек иесі өзгертеді.',0),
('Мұнда клиенттердің телефоны бар. Сілтемені тек өз сатушыларыңа бер.',0)]
for i,(t,h) in enumerate(txt,1):
    c=put(g,f'B{i}',t,font=Font(name='Arial',size=14 if h else 11,bold=bool(h),color='8A6416' if h else '000000'),al=Alignment(wrap_text=True,vertical='center'))
    g.row_dimensions[i].height=30 if h or len(t)>72 else 19
# ---------- Баптау (сатудан кейін орналасады)
s=sheet('Сату',dict(A=12,B=19,C=12,D=12,E=12,F=13,G=13,H=12,I=10,J=8,K=11,L=27,M=12,N=12,O=12,P=12,Q=8),'E2B65A')
v=sheet('Тексеру',{'A':34,'B':22}); k=sheet('Клиенттер',dict(A=6,B=16,C=14,D=14,E=11,F=13,G=13,H=10,I=20))
e=sheet('Есеп',dict(A=14,B=15,C=15,D=14,E=14,F=12,G=9,H=13)); b=sheet('Баптау',{'A':30,'B':16,'C':16,'D':16})
head(b,1,['Деңгей','Silver','Gold','Platinum'],26)
rows=[('6 айдағы сатып алу, бастап',[0,200000,500000],T),('Кэшбэк',[.05,.07,.10],'0%'),('Кэшбэкпен төлеу, чектің',[.3,.4,.5],'0%')]
for r,(t,xs,f) in enumerate(rows,2):
    put(b,f'A{r}',t)
    for c,x in zip('BCD',xs): put(b,f'{c}{r}',x,f,IN,'FFF6D6').protection=Protection(locked=False)
put(b,'A6','Кэшбэк мерзімі, күн'); put(b,'B6',180,'0',IN,'FFF6D6').protection=Protection(locked=False)
put(b,'A7','Деңгей есебі, ай'); put(b,'B7',6,'0',IN,'FFF6D6').protection=Protection(locked=False)
put(b,'A8','Есеп жылы'); put(b,'B8',2027,'0',IN,'FFF6D6').protection=Protection(locked=False)
put(b,'A10','5/7/10% иесі бекітті (02.01.2027). Қалған шарттар постердегідей.',font=Font(name='Arial',size=10,italic=True,color='777777'))
put(b,'A11','Пайызды өзгертсең, бұрынғы сатулар да қайта есептеледі. Сондықтан жаңа пайызға жаңа кесте баста.',font=Font(name='Arial',size=10,italic=True,color='777777'))
# ---------- Сату
head(s,1,['Күні','Телефон','Чек сомасы','Кэшбэк бар','Ең көбі жұмсауға болады','Кэшбэкпен төледі','Ақшамен алу керек','Жаңа кэшбэк','Деңгей','Кэшбэк %','Дүкен','Ескерту','кілт','соңғы','басы','6 ай','№'],48)
def clean(x):
    y=f'{x}&""'
    for ch in (' ','-','(',')','+'): y=f'SUBSTITUTE({y},"{ch}","")'
    return y
for r in range(2,L+1):
    p=r-1; same=f'M$1:M{p},M{r}'; F={
    'M':f'=IF(B{r}="","",IF(AND(LEN({clean(f"B{r}")})>=10,LEN({clean(f"B{r}")})<=11,ISNUMBER(A{r})),RIGHT({clean(f"B{r}")},10),""))',
    'N':f'=IF(M{r}="","",_xlfn.MAXIFS(A$1:A{p},{same},C$1:C{p},">0"))',
    'O':f'=IF(M{r}="","",IF(OR(N{r}=0,A{r}-N{r}>Баптау!$B$6),A{r},_xlfn.MAXIFS(O$1:O{p},{same},C$1:C{p},">0")))',
    'P':f'=IF(M{r}="","",SUMIFS(C$1:C{p},{same},A$1:A{p},">="&EDATE(A{r},-Баптау!$B$7)))',
    'D':f'=IF(M{r}="","",SUMIFS(H$1:H{p},{same},A$1:A{p},">="&O{r},A$1:A{p},"<"&A{r})-SUMIFS(F$1:F{p},{same},A$1:A{p},">="&O{r}))',
    'I':f'=IF(M{r}="","",IF(P{r}>=Баптау!$D$2,"Platinum",IF(P{r}>=Баптау!$C$2,"Gold","Silver")))',
    'J':f'=IF(M{r}="","",INDEX(Баптау!$B$3:$D$3,MATCH(I{r},Баптау!$B$1:$D$1,0)))',
    'E':f'=IF(OR(M{r}="",N(C{r})<=0),"",MAX(0,MIN(D{r},INT(C{r}*INDEX(Баптау!$B$4:$D$4,MATCH(I{r},Баптау!$B$1:$D$1,0))))))',
    'G':f'=IF(OR(M{r}="",N(C{r})<=0),"",C{r}-F{r})',
    'H':f'=IF(OR(M{r}="",N(C{r})<=0),"",ROUND(MAX(0,G{r})*J{r},0))',
    'Q':f'=IF(OR(M{r}="",N(C{r})<=0),"",IF(COUNTIFS({same},C$1:C{p},">0")=0,MAX(Q$1:Q{p})+1,""))',
    'L':f'=IF(AND(A{r}="",B{r}="",C{r}=""),"",IF(NOT(ISNUMBER(A{r})),"Күнін жаз",IF(B{r}="","Телефонын жаз",IF(M{r}="","Нөмір қате",IF(A{r}<MAX(A$1:A{p}),"Күні ретімен емес",IF(C{r}="","Чек сомасын жаз",IF(N(F{r})>N(E{r}),"Кэшбэк артық жазылды",IF(K{r}="","Дүкенді таңда",IF(C{r}=0,"Қайтарылды",IF(AND(P{r}<Баптау!$D$2,P{r}+C{r}>=Баптау!$D$2),"Дұрыс. Енді Platinum",IF(AND(P{r}<Баптау!$C$2,P{r}+C{r}>=Баптау!$C$2),"Дұрыс. Енді Gold","Дұрыс")))))))))))'}
    for c in 'ABCDEFGHIJKLMNOPQ':
        x=s[f'{c}{r}']; x.font=BF; x.border=thin; x.alignment=Alignment(horizontal='center')
        if c in F: x.value=F[c]
        if c in 'ABCFK': x.fill=fill('FFF6D6'); x.font=IN; x.protection=Protection(locked=False)
        x.number_format={'A':D,'B':'@','N':D,'O':D,'J':'0%'}.get(c,T if c in 'CDEFGHP' else 'General')
for c in 'MNOPQ': s.column_dimensions[c].hidden=True
s.freeze_panes='C2'
def dv(w,rng,**q):
    d=DataValidation(allow_blank=True,showErrorMessage=True,**q); w.add_data_validation(d); d.add(rng)
dv(s,f'A2:A{L}',type='date',operator='greaterThan',formula1='DATE(2026,12,31)',error='Күнін таңда',errorTitle='Күні')
dv(s,f'C2:C{L}',type='decimal',operator='greaterThanOrEqual',formula1='0',error='Тек сан жаз',errorTitle='Чек')
dv(s,f'F2:F{L}',type='custom',formula1='AND(ISNUMBER(F2),F2>=0,F2<=N(E2))',error='«Ең көбі» бағанындағы сомадан артық болмайды',errorTitle='Кэшбэк')
dv(s,f'K2:K{L}',type='list',formula1='"Семей,Аягөз"',error='Семей немесе Аягөз',errorTitle='Дүкен')
bad=FormulaRule(formula=['AND($L2<>"",LEFT($L2,5)<>"Дұрыс",$L2<>"Қайтарылды")'],fill=PatternFill('solid',bgColor='F8C9C4'))
s.conditional_formatting.add(f'L2:L{L}',bad)
s.conditional_formatting.add(f'L2:L{L}',FormulaRule(formula=['LEFT($L2,5)="Дұрыс"'],fill=PatternFill('solid',bgColor='CFE8CF')))
R=lambda c:f'Сату!${c}$2:${c}${L}'
# ---------- Тексеру
put(v,'A1','Клиенттің телефонын жаз',font=Font(name='Arial',size=13,bold=True)); put(v,'B1',None,'@',Font(name='Arial',size=13,bold=True,color='0000FF'),'FFF6D6').protection=Protection(locked=False)
q=f'RIGHT({clean("B1")},10)'; no='$B$12=0'
V=[(2,'Бүгін жұмсай алады',f'=IF($B$1="","",IF(OR({no},$B$14),0,MAX(0,SUMIFS({R("H")},{R("M")},$B$11,{R("A")},">="&$B$13,{R("A")},"<"&TODAY())-SUMIFS({R("F")},{R("M")},$B$11,{R("A")},">="&$B$13))))',T),
(3,'Ертең қосылады',f'=IF($B$1="","",IF({no},0,SUMIFS({R("H")},{R("M")},$B$11,{R("A")},TODAY())))',T),
(4,'Деңгейі',f'=IF($B$1="","",IF({no},"Клиент табылмады",IF(B5>=Баптау!D2,"Platinum",IF(B5>=Баптау!C2,"Gold","Silver"))))','General'),
(5,'Соңғы 6 айдағы сатып алуы',f'=IF($B$1="","",SUMIFS({R("C")},{R("M")},$B$11,{R("A")},">="&EDATE(TODAY(),-Баптау!B7)))',T),
(6,'Келесі деңгейге қалғаны',f'=IF(OR($B$1="",{no}),"",IF(B5>=Баптау!D2,"Ең жоғарғы деңгей",IF(B5>=Баптау!C2,Баптау!D2,Баптау!C2)-B5))',T),
(7,'Соңғы келген күні',f'=IF(OR($B$1="",{no}),"",$B$12)',D),(8,'Кэшбэк күйетін күн',f'=IF(OR($B$1="",{no}),"",$B$12+Баптау!B6+1)',D),
(11,'кілт',f'=IF(B1="","",{q})','General'),(12,'соңғы',f'=IF(B1="",0,_xlfn.MAXIFS({R("A")},{R("M")},$B$11,{R("C")},">0"))','0'),
(13,'басы',f'=IF(B1="",0,_xlfn.MAXIFS({R("O")},{R("M")},$B$11,{R("C")},">0"))','0'),(14,'күйді',f'=IF(B12=0,FALSE,TODAY()-B12>Баптау!B6)','General')]
for r,t,f,n in V:
    put(v,f'A{r}',t); put(v,f'B{r}',f,n,Font(name='Arial',size=13,bold=True),al=Alignment(horizontal='right')); v.row_dimensions[r].height=26
    if r>10: v.row_dimensions[r].hidden=True
# ---------- Клиенттер
head(k,1,['№','Телефон','Барлық сатып алуы','Кэшбэгі','Деңгейі','Соңғы келген күні','Күйетін күні','Қалған күн','Не істеу керек','кілт','басы'])
for r in range(2,K+2):
    i=r-1; z=f'J{r}=""'; F={'J':f'=IFERROR(INDEX({R("M")},MATCH({i},{R("Q")},0)),"")','A':f'=IF({z},"",{i})','B':f'=IF({z},"","8"&J{r})',
    'C':f'=IF({z},"",SUMIFS({R("C")},{R("M")},J{r}))','F':f'=IF({z},"",_xlfn.MAXIFS({R("A")},{R("M")},J{r},{R("C")},">0"))',
    'K':f'=IF({z},"",_xlfn.MAXIFS({R("O")},{R("M")},J{r},{R("C")},">0"))','G':f'=IF({z},"",F{r}+Баптау!$B$6+1)','H':f'=IF({z},"",MAX(0,G{r}-TODAY()))',
    'D':f'=IF({z},"",IF(H{r}=0,0,MAX(0,SUMIFS({R("H")},{R("M")},J{r},{R("A")},">="&K{r})-SUMIFS({R("F")},{R("M")},J{r},{R("A")},">="&K{r}))))',
    'E':f'=IF({z},"",IF(SUMIFS({R("C")},{R("M")},J{r},{R("A")},">="&EDATE(TODAY(),-Баптау!$B$7))>=Баптау!$D$2,"Platinum",IF(SUMIFS({R("C")},{R("M")},J{r},{R("A")},">="&EDATE(TODAY(),-Баптау!$B$7))>=Баптау!$C$2,"Gold","Silver")))',
    'I':f'=IF({z},"",IF(H{r}=0,"Кэшбэгі күйді",IF(AND(H{r}<=30,D{r}>0),"Еске салу керек","")))'}
    for c,f in F.items(): put(k,f'{c}{r}',f,{'C':T,'D':T,'F':D,'G':D,'H':'0'}.get(c)).border=thin
for c in 'JK': k.column_dimensions[c].hidden=True
k.freeze_panes='C2'; k.conditional_formatting.add(f'I2:I{K+1}',FormulaRule(formula=['$I2="Еске салу керек"'],fill=PatternFill('solid',bgColor='FFE08A')))
# ---------- Есеп
head(e,1,['Ай','Сатылым (чек)','Ақшамен түсті','Кэшбэк берілді','Кэшбэк жұмсалды','Шығын, чектен %','Чек саны','Қайта келгені'])
def line(r,cond,bold=False):
    f=Font(name='Arial',size=11,bold=bold)
    for c,src in zip('BCDE','CGHF'): put(e,f'{c}{r}',f'=SUMIFS({R(src)},{cond})',T,f)
    put(e,f'F{r}',f'=IF(B{r}=0,0,E{r}/B{r})','0.0%',f); put(e,f'G{r}',f'=COUNTIFS({cond},{R("C")},">0")','0',f); put(e,f'H{r}',f'=COUNTIFS({cond},{R("C")},">0",{R("N")},">0")','0',f)
    for c in 'ABCDEFGH': e[f'{c}{r}'].border=thin
for m in range(12):
    r=m+2; put(e,f'A{r}',f'=DATE(Баптау!$B$8,{m+1},1)','mm.yyyy'); line(r,f'{R("A")},">="&$A{r},{R("A")},"<"&EDATE($A{r},1)')
put(e,'A14','Жыл бойы',font=Font(name='Arial',size=11,bold=True))
for c in 'BCDEGH': put(e,f'{c}14',f'=SUM({c}2:{c}13)',T if c<'F' else '0',Font(name='Arial',size=11,bold=True))
put(e,'F14','=IF(B14=0,0,E14/B14)','0.0%',Font(name='Arial',size=11,bold=True))
for r,c in((16,'Семей'),(17,'Аягөз')): put(e,f'A{r}',c); line(r,f'{R("K")},$A{r},{R("A")},">="&$A$2,{R("A")},"<"&EDATE($A$13,1)')
put(e,'A19','Клиенттердің қолындағы барлық кэшбэк'); put(e,'E19',f'=SUM(Клиенттер!D2:D{K+1})',T,Font(name='Arial',size=11,bold=True))
e.freeze_panes='B2'
for w in (s,v,k,e,b,g):
    w.page_setup.orientation='landscape'; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    w.protection.sheet=True; w.protection.formatColumns=False
wb.active=1; 
for w in wb: w.sheet_view.tabSelected=(w.title=='Сату')
wb.save(sys.argv[1])
