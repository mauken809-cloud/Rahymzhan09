"""Кездейсоқ сатуларды тәуелсіз есеппен салыстырады. python3 src/test_keste.py keste.xlsx recalc.py"""
import sys,random,datetime as dt,subprocess,shutil
from openpyxl import load_workbook
from dateutil.relativedelta import relativedelta as rd
random.seed(4); src,rec=sys.argv[1:3]; tmp=sys.argv[3]
wb=load_workbook(src); s=wb['Сату']; today=dt.datetime.now().date()
day=today-dt.timedelta(560); hist={}; exp=[]
ph=[f'70{i}{random.randint(1000000,9999999)}' for i in range(0,8)]
fm=[lambda p:'8'+p,lambda p:'+7'+p,lambda p:f'+7 ({p[:3]}) {p[3:6]}-{p[6:8]}-{p[8:]}',lambda p:p]
for r in range(2,182):
    day=min(today,day+dt.timedelta(random.choice([0,0,1,3,5,7]))); i=random.choices(range(8),[30,20,10,5,2,1,1,.7])[0]; p=ph[i]; h=hist.setdefault(p,[])
    C=random.choice([8000,15000,25000,39990,60000,120000]); 
    if random.random()<.05:C=0
    pos=[x for x in h if x['C']>0]
    ch=[]  # соңғы үзіліссіз тізбек
    for x in reversed(pos):
        if (( ch[-1]['d'] if ch else day)-x['d']).days>180: break
        ch.append(x)
    av=sum(x['H'] for x in ch if x['d']<day)-sum(x['F'] for x in ch)
    six=sum(x['C'] for x in h if x['d']>=day-rd(months=6)); l=2 if six>=500000 else 1 if six>=200000 else 0
    mx=max(0,min(av,int(C*[3,4,5][l]/10))); F=random.choice([0,mx,mx//2]) if C else 0
    H=int((C-F)*[5,7,10][l]/100+.5) if C else 0
    h.append(dict(d=day,C=C,F=F,H=H)); exp.append((r,av,mx if C else None,C-F if C else None,H if C else None,['Silver','Gold','Platinum'][l]))
    s[f'A{r}']=dt.datetime.combine(day,dt.time()); s[f'B{r}']=random.choice(fm)(p); s[f'C{r}']=C; s[f'F{r}']=F or None; s[f'K{r}']=random.choice(['Семей','Аягөз'])
wb['Тексеру']['B1']='8'+ph[0]; wb['Баптау']['B8']=today.year-1
wb.save(tmp); print(subprocess.run(['python3',rec,tmp,'300'],capture_output=True,text=True).stdout[:600])
w=load_workbook(tmp,data_only=True); s=w['Сату']; bad=0
for r,*x in exp:
    got=[s[f'{c}{r}'].value or None if c in'EGH' and s[f'{c}{r}'].value=='' else s[f'{c}{r}'].value for c in 'DEGHI']
    if got!=x: bad+=1; bad<6 and print(r,got,x)
print('қате жол:',bad,'/',len(exp)); print('ескертулер',{s[f'L{r}'].value for r in range(2,182)})
def bal(p):
    pos=[x for x in hist[p] if x['C']>0]; ch=[]
    for x in reversed(pos):
        if ((ch[-1]['d'] if ch else today)-x['d']).days>180: break
        ch.append(x)
    return sum(x['H']-x['F'] for x in ch)
b2=0
for row in w['Клиенттер'].iter_rows(min_row=2,max_row=10,values_only=True):
    if row[1]: print(row[1:9],'күтілген',bal(row[1][1:])); b2+=row[3]!=bal(row[1][1:])
print('клиент қатесі',b2); print([(w['Тексеру'][f'A{i}'].value,w['Тексеру'][f'B{i}'].value) for i in range(1,9)])
for r in (14,16,17,19): print([c.value for c in w['Есеп'][r]])
Y=today.year-1; a=[x for h in hist.values() for x in h if x['d'].year==Y]; print('жыл',sum(x['C'] for x in a),sum(x['F'] for x in a),sum(x['H'] for x in a))
