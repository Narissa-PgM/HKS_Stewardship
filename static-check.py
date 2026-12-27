from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import base64,json,re,hashlib,zipfile,csv
from xml.etree import ElementTree as ET
p=Path(__file__).resolve().parent.parent
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.scripts=[];self.in_script=False
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if t=='a' and 'href' in a:self.hrefs.append(a['href'])
  if t=='script':self.scripts.append([a,'']);self.in_script=True
 def handle_endtag(self,t):
  if t=='script':self.in_script=False
 def handle_data(self,d):
  if self.in_script:self.scripts[-1][1]+=d
page=Page();page.feed((p/'index.html').read_text())
assert not [k for k,v in Counter(page.ids).items() if v>1]
assert {'priority27','scope27','bands','hero','kp','mask','companion-files'}<=set(page.ids)
assets=json.loads(next(s for a,s in page.scripts if a.get('id')=='companion-files'))
for k,v in assets.items():
 b=base64.b64decode(v['base64']);assert b==(p/k).read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256']
for h in page.hrefs:
 if not h.startswith(('#','http','mailto:')):assert h in assets and (p/h).exists(),h
script=(p/'app.js').read_text()
for key,name in [( '__PHOTO_RECOGNITION__','recognition-concept.webp'),('__PHOTO_WRITING__','report-concept.webp')]:
 script=script.replace(key,'data:image/webp;base64,'+base64.b64encode((p/name).read_bytes()).decode())
assert next(s for a,s in page.scripts if 'const PIECES=' in s)==script+(p/'asset-handler.js').read_text()
assert '__PHOTO_' not in script
d=json.loads((p/'sample-data.json').read_text())
s=(p/'app.js').read_text();assert json.loads(re.search(r'^const D=(\{.*\});$',s,re.M)[1])==d
f=d['funds'];o=d['obligations'];r=d['recognition'];fm={x['id']:x for x in f}
for g in d:
 assert len(d[g])==len(set(x.get('id',x.get('month')) for x in d[g]))
left=lambda x:x['carry']+x['distribution']+x['gifts']-x['spend']-x['reserved']
err=lambda x:x['agreement']!='verified' or x['gl_spend']!=x['spend'] or left(x)<0
held=[x for x in o if err(fm[x['fund']]) or not all(x[k] for k in ['content','finance','consent','editor','gift_officer'])]
sent=[x for x in o if x['status']=='Released'];ready=[x for x in o if x not in sent and x not in held]
assert [len(sent),len(ready),len(held)]==[3,9,12];assert len([x for x in ready if x['due']<'2026-12-26'])==2
assert sum(left(x) for x in f)==169000;assert [x['id'] for x in f if err(x)]==['F06','F07','F08']
assert sum(x['budget'] for x in r)==17250;assert sum(x['forecast'] for x in r)==18205
assert fm['F06']['gl_spend']-fm['F06']['spend']==2500
a,b=[json.loads((p/'tests'/f'{x}.json').read_text()) for x in ['original','revised']]
assert set(a['popups']['routes'])<=set(b['popups']['routes']);assert set(x['k'] for x in a['index'])<=set(x['k'] for x in b['index'])
assert not b['popups']['failed'] and not b['popups']['warnings']
assert len(list(csv.DictReader(open(p/'JD-coverage.csv'))))==19
assert sum(x['t']=='Duty' for x in b['index'])==19
assert len(b['baseline']['mail'])==18
assert b['baseline']['mail']==json.loads((p/'mail-content.json').read_text())
assert 'HKS_Stewardship_Intro.mp4' not in script and '<video' not in script and 'Original transcript preserved' in script
old=json.loads((p/'tests/v28-baseline.json').read_text());assert set(old['popups']['routes'])<=set(b['popups']['routes']);assert set(x['k'] for x in old['index'])<=set(x['k'] for x in b['index'])
with zipfile.ZipFile(p/'HKS_Stewardship_Records.xlsx') as z:
 assert not z.testzip()
 ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 for name,cells in [('xl/worksheets/sheet1.xml',{'B14':955,'B17':16}),('xl/worksheets/sheet2.xml',{'J5':12000,'K10':2500}),('xl/worksheets/sheet6.xml',{'B10':132,'B11':116,'B12':16})]:
  root=ET.fromstring(z.read(name))
  for addr,v in cells.items():
   c=root.find(f'.//m:c[@r="{addr}"]/m:v',ns);assert c is not None and float(c.text)==v,(name,addr)
# Contrast of new visual text against its known backgrounds (not a computed browser audit)
def lum(t):
 rgb=[int(t[i:i+2],16)/255 for i in (1,3,5)]
 return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,w in zip(rgb,[.2126,.7152,.0722]))
pairs=[('#175860','#ffffff'),('#a51c30','#ffffff'),('#13243b','#ffffff'),('#46506a','#ffffff'),('#175860','#e3f0f1'),('#7f1424','#fbeef0'),('#ffffff','#a51c30')]
contrast=[round((max(lum(a),lum(b))+.05)/(min(lum(a),lum(b))+.05),2) for a,b in pairs];assert min(contrast)>=4.5
print(json.dumps({'status':'PASS','embedded_assets':list(assets),'duplicate_static_ids':0,'all_static_companion_links':'PASS','original_index_entries':a['indexCount'],'revised_index_entries':b['indexCount'],'original_popup_routes':a['popups']['attempted'],'revised_popup_routes':b['popups']['attempted'],'original_routes_lost':0,'JD_duties':19,'baseline':{'sent':3,'ready':9,'hold':12,'available':169000,'fund_exceptions':['F06','F07','F08'],'recognition_budget':17250,'recognition_forecast':18205},'new_color_pairs_contrast':dict(zip([x[0]+' / '+x[1] for x in pairs],contrast)), 'workbook_cached_formula_checks':'PASS'},indent=2))
