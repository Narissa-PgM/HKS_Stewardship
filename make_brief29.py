from pathlib import Path
import json,collections
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import letter
p=Path(__file__).parent
q=json.loads((p/'tests/revised.json').read_text())['baseline']; d={'vCounts':q['vCounts'],'goalSpecs':[dict(g,id=f'G{i+1:02}') for i,g in enumerate(q['goalSpecs'])],'goals':[{'value':{'pct':g[-1]}} for g in q['goal']]};m=[dict(g,group=q['stages'][g['s']][0]) for g in q['mail']]
for name,fp in [('Cambr','/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'),('CambrB','/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,fp))
ink=HexColor('#17283d');mut=HexColor('#4a5b70');red=HexColor('#a51c30');teal=HexColor('#1f6f78');amber=HexColor('#946009');light=HexColor('#eef2f6');line=HexColor('#d5dee7')
out=p/'HKS_Stewardship_Brief.pdf';c=canvas.Canvas(str(out),pagesize=letter)
W,H=letter;L=32;R=580
def t(x,y,text,size=10,b=False,color=ink):c.setFillColor(color);c.setFont('CambrB' if b else 'Cambr',size);c.drawString(x,y,str(text))
def tr(x,y,text,size=10,b=False,color=ink):c.setFillColor(color);c.setFont('CambrB' if b else 'Cambr',size);c.drawRightString(x,y,str(text))
def box(x,y,w,h,fill=white,stroke=line):c.setFillColor(fill);c.setStrokeColor(stroke);c.roundRect(x,y,w,h,5,fill=1,stroke=1)
def wrap(x,y,v,w,size=10,b=False,color=mut,leading=13):
 font='CambrB' if b else 'Cambr';rows=[]
 for pp in str(v).split('\n'):
  cur=''
  for word in pp.split():
   trial=(cur+' '+word).strip()
   if pdfmetrics.stringWidth(trial,font,size)>w and cur:rows.append(cur);cur=word
   else:cur=trial
  rows.append(cur)
 for s in rows:
  t(x,y,s,size,b,color);y-=leading
 return y
def rule(y):c.setStrokeColor(line);c.line(L,y,R,y)
def start(page,title,sub):
 c.setFillColor(HexColor('#f7f8fa'));c.rect(0,0,W,H,fill=1,stroke=0)
 c.setFillColor(red);c.rect(0,782,W,10,fill=1,stroke=0)
 t(L,754,'SYNTHETIC SCENARIO | NOT HKS ACTUALS',10,True,red)
 t(L,736,'HARVARD KENNEDY SCHOOL | ASSOCIATE DIRECTOR, STEWARDSHIP',11,True,mut)
 t(L,701,title,26,True)
 t(L,680,sub,10.5,False,mut)
 rule(41);t(L,26,'Narissara Khomkhai | HKS work sample v2.9 | 27 Dec 2026 | Proposed, not approved',9,False,mut);tr(R,26,f'{page}/2',9,True,mut)
def card(x,y,w,n,label,detail):
 box(x,y,w,69);t(x+10,y+44,n,23,True,red);t(x+10,y+28,label,10.5,True);wrap(x+10,y+15,detail,w-20,8.7,False,mut,10)
def section(y,label):t(L,y,label,15,True);rule(y-7)
def pill(x,y,w,h,value,fill):
 c.setFillColor(fill);c.roundRect(x,y,w,h,3,fill=1,stroke=0);t(x+6,y+4,value,9,True,white)
start(1,'From donor intent to verified action','Decision snapshot | REF 004691SR | baseline values at sample checkpoint')
for i,(n,label,detail) in enumerate([('2','Overdue unsent','Both actually ready'),('12','Held','Of 24 obligations'),('3 / 9','Sent / ready','Actual sample state'),('3','Funds need action','F06, F07, F08')]):card(L+i*139,589,132,n,label,detail)
section(568,'Three decisions for the weekly stewardship review')
items=[('TODAY','Send or update donors','Gift officers','Release two overdue-ready reports; hold any case that loses actual clearance.'),
('NEXT','Resolve fund exceptions','Finance + agreement owner','Verify F06 reconciliation; keep F07 gift terms and F08 overcommitment held.'),
('JANUARY','Close capacity gap','Managing Director','132 h demand vs 116 h effective capacity; review a 16 h gap without bypassing checks.')]
for i,(when,title,owner,desc) in enumerate(items):
 y=505-i*60;box(L,y,548,51);pill(L+8,y+29,81,16,when,red if i==0 else teal);t(L+99,y+34,title,12,True);t(L+99,y+20,owner,9.6,True,mut);wrap(L+235,y+34,desc,304,9.7,False,mut,11)
section(368,'VERITAS | actual control matrix summary')
t(L,348,'24 report obligations; each dimension is a distinct signal, not an institutional score.',10,False,mut)
names=['V  Donor preference','E  Finance + editorial','R  Program content','I  Gift terms / funds','T  Permission','A  Owner / approval','S  Promise kept']
colors={'v':teal,'o':red,'p':HexColor('#d7ac50'),'n':HexColor('#a1adba')}
for i,(name,x) in enumerate(zip(names,d['vCounts'])):
 y=326-i*27;t(L,y,name,10.5,True);xx=205
 for k in ('v','o','p','n'):
  w=276*x[k]/24
  if w>0:c.setFillColor(colors[k]);c.rect(xx,y-4,w,11,fill=1,stroke=0);xx+=w
 tr(R,y,str(x['v'])+' met / '+str(x['o'])+' action',10,False,mut)
for i,(col,label) in enumerate([(teal,'Present / met'),(red,'Action required'),(HexColor('#d7ac50'),'Planned')]):
 x=L+i*147;c.setFillColor(col);c.rect(x,142,12,9,fill=1,stroke=0);t(x+17,142,label,9.5,False,mut)
wrap(L,124,'VERITAS is proposed for this sample and is not an official Harvard framework. Source records and actual release checks remain authoritative. The online matrix allows case-level drilldown, role/purpose filtering and CSV export.',548,10,False,mut,13)
wrap(L,78,'Published context: HKS mission and HKS 2036; official job REF 004691SR rechecked Dec 26. Prior annual report source not reverified directly. Full dated source register in package. Candidate qualifications requiring confirmation remain in the career profile.',548,9,False,mut,11)
c.showPage()
start(2,'SMARTER goals and correspondence','Current baseline against proposed targets | Gate 1 validates metrics and ownership')
section(646,'Goal contracts | nine measures')
t(L,625,'Goal / owner',10,True,mut);t(286,625,'Current / target',10,True,mut);tr(R,625,'Proposed date',10,True,mut)
for i,(g,z) in enumerate(zip(d['goalSpecs'],d['goals'])):
 y=605-i*37;v=z['value']['pct'] or 0;t(L,y,g['id']+'  '+g['n'],9.9,True)
 wrap(L,y-12,g['o'],246,8.6,False,mut,10)
 bx=282;bw=168;by=y-7;c.setFillColor(light);c.roundRect(bx,by,bw,12,2,fill=1,stroke=0)
 cv=teal if v>=g['t'] else amber if v>=g['amber'] else red;c.setFillColor(cv);c.roundRect(bx,by,max(0.5,bw*min(100,v)/100),12,2,fill=1,stroke=0)
 c.setStrokeColor(ink);c.setLineWidth(1.3);tx=bx+bw*g['t']/100;c.line(tx,by-3,tx,by+15)
 t(456,y-3,f"{v}% / {g['t']}%",10,True);tr(R,y-3,g['d'].replace(', 2027',' ’27'),8.8,False,mut)
 c.setStrokeColor(line);c.line(L,y-20,R,y-20)
t(L,269,'Current values are simulated; G08 is a planning ratio. G05 is sample annotations, not actual HKS evidence.',9.3,False,mut)
section(244,'Correspondence | 18 enriched drafts linked to decisions')
grp=collections.Counter(x['group'] for x in m);x=L
for g,n in grp.items():
 w=105;box(x,177,w,48);t(x+8,208,str(n),16,True,red);wrap(x+8,192,g,w-16,9.3,True,ink,10);x+=111
wrap(L,157,'Prepare evidence / review / deliver / recognize / listen. The platform includes subject, audience, full draft, request, timing, owner, evidence and review gate; contextual messages update across all 24 obligations.',548,10.2,False,ink,13)
wrap(L,109,'No messages sent. Drafts and figures are fictional. Private contact preferences and actual release holds remain separate from what-if forecasts. Use the live HTML or scoped CSVs for changed sample records.',548,9.5,False,mut,12)
wrap(L,69,'Source: v2.9 synthetic model; 19 duty pages, 7-stage lifecycle, 8 SOPs, photoreal concepts and source register.',548,8.9,False,mut,10)
c.showPage();c.save()
