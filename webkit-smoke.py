"""Real WebKitGTK browser smoke test. Uses a GTK display and local file only.
Run: DISPLAY=<authenticated X display> python tests/webkit-smoke.py
"""
import ctypes as C,ctypes.util,time,sys,json,hashlib,subprocess,traceback,csv
from pathlib import Path
P=C.c_void_p; I=C.c_int; S=C.c_char_p
def lib(n):return C.CDLL(ctypes.util.find_library(n))
gtk=lib('gtk-3');w=lib('webkit2gtk-4.1');g=lib('glib-2.0');obj=lib('gobject-2.0');js=lib('javascriptcoregtk-4.1');cairo=lib('cairo')
def f(l,n,r,a):
 v=getattr(l,n);v.restype=r;v.argtypes=a;return v
base=Path(__file__).resolve().parent.parent;out=base/'tests'; downloads=out/'downloads';downloads.mkdir(exist_ok=True)
res={'engine':'WebKitGTK 4.1','launch':'not attempted','tests':[]}
def add(name,ok,detail=''):
 res['tests'].append({'test':name,'status':'PASS' if ok else 'FAIL',**({'detail':str(detail)[:600]} if detail else {})})
 if not ok:print('FAIL',name,detail,flush=True)
def check(name,fn):
 try:assert fn() is not False;add(name,True)
 except Exception as e:add(name,False,str(e) or traceback.format_exc().splitlines()[-1])
def require(v,d='assertion failed'):
 if not v:raise AssertionError(d)
def save(): (out/'browser-smoke.json').write_text(json.dumps(res,indent=2))
loop=f(g,'g_main_context_iteration',I,[P,I]);free=f(g,'g_free',None,[P]);unref=f(obj,'g_object_unref',None,[P])
def wait(fn,timeout=20):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  while loop(None,0):pass
  if fn():return
  time.sleep(.006)
 raise TimeoutError('browser callback timed out')
def pause(t=.08):
 end=time.monotonic()+t
 while time.monotonic()<end:
  while loop(None,0):pass
  time.sleep(.004)
CB=C.CFUNCTYPE(None,P,P,P)
evaljs=f(w,'webkit_web_view_evaluate_javascript',None,[P,S,C.c_ssize_t,S,S,P,CB,P]);finish=f(w,'webkit_web_view_evaluate_javascript_finish',P,[P,P,C.POINTER(P)]);to_s=f(js,'jsc_value_to_string',P,[P])
class GError(C.Structure):_fields_=[('domain',C.c_uint),('code',I),('message',S)]
def estr(err):
 if not err:return 'no result'
 a=C.cast(err,C.POINTER(GError)).contents.message.decode();f(g,'g_error_free',None,[P])(err);return a
callbacks=[]
def signal(o,name,rest,args,fn):
 cb=C.CFUNCTYPE(rest,*args)(fn);callbacks.append(cb);f(obj,'g_signal_connect_data',C.c_ulong,[P,S,P,P,P,I])(o,name.encode(),C.cast(cb,P),None,None,0)
downloaded=[];download_errors=[]
def started(ctx,d,data):
 def dest(d,name,data):
  n=Path(name.decode()).name;path=downloads/n
  f(w,'webkit_download_set_allow_overwrite',None,[P,I])(d,1)
  f(w,'webkit_download_set_destination',None,[P,S])(d,path.as_uri().encode());return 1
 def done(d,data):
  n=f(w,'webkit_download_get_destination',S,[P])(d).decode();downloaded.append(n)
 def fail(d,error,data):
  download_errors.append(C.cast(error,C.POINTER(GError)).contents.message.decode())
 signal(d,'decide-destination',I,[P,S,P],dest);signal(d,'finished',None,[P,P],done);signal(d,'failed',None,[P,P,P],fail)
class Browser:
 def __init__(self,x,y):
  self.win=f(gtk,'gtk_window_new',P,[I])(0);f(gtk,'gtk_window_set_default_size',None,[P,I,I])(self.win,x,y)
  self.view=f(w,'webkit_web_view_new',P,[])()
  mgr=f(w,'webkit_web_view_get_user_content_manager',P,[P])(self.view)
  # Inject listeners at document start before any application JavaScript.
  script=f(w,'webkit_user_script_new',P,[S,I,I,P,P])(b"window.__errors=[];addEventListener('error',e=>{if(e.message)window.__errors.push(e.message);else if(e.target&&e.target.tagName==='IMG')window.__errors.push('Image failed: '+e.target.alt)},true);addEventListener('unhandledrejection',e=>window.__errors.push(String(e.reason)));",0,0,None,None)
  f(w,'webkit_user_content_manager_add_script',None,[P,P])(mgr,script);f(w,'webkit_user_script_unref',None,[P])(script)
  f(gtk,'gtk_container_add',None,[P,P])(self.win,self.view);f(gtk,'gtk_widget_show_all',None,[P])(self.win)
  self.load()
 def load(self):
  f(w,'webkit_web_view_load_uri',None,[P,S])(self.view,(base/'index.html').as_uri().encode());pause(.2)
  wait(lambda:not f(w,'webkit_web_view_is_loading',I,[P])(self.view));pause(.15)
 def js(self,src):
  done=[]
  @CB
  def cb(a,b,c):
   err=P();v=finish(a,b,C.byref(err))
   if v:
    k=to_s(v);done.append((True,C.string_at(k).decode()));free(k);unref(v)
   else:done.append((False,estr(err)))
  evaljs(self.view,src.encode(),-1,None,None,None,cb,None);wait(lambda:done,40)
  if not done[0][0]:raise RuntimeError(done[0][1])
  return done[0][1]
 def val(self,src):return json.loads(self.js('JSON.stringify('+src+')'))
 def act(self,src):return self.js('(()=>{'+src+';return "ok"})()')
 def click(self,selector):
  return self.act('document.querySelector('+json.dumps(selector)+').click()')
 def key(self,key,shift=False):
  # Dispatch the browser's actual DOM keyboard event, and independently exercise native GTK below.
  self.act("document.dispatchEvent(new KeyboardEvent('keydown',{key:"+json.dumps(key)+",shiftKey:"+str(shift).lower()+",bubbles:true,cancelable:true}))")
 def route(self,k):
  self.act('location.hash='+json.dumps('see='+k));pause(.035)
  condition="document.querySelector('#mask').classList.contains('on')&&location.hash==="+json.dumps('#see='+k)+"&&CUR==="+json.dumps(k)
  try:wait(lambda:self.val(condition),8)
  except TimeoutError:raise AssertionError(k+" hash transition timed out: "+str(self.val("[location.hash,CUR,document.querySelector('#mask').classList.contains('on')]")))
  require(self.val("document.querySelector('#mtt').innerText.trim()!=='Unknown exhibit'&&!!document.querySelector('#mbb').innerText.trim()"),'empty/unknown route '+k)
  require(self.val("(()=>{const r=document.querySelector('.md').getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1})()"),'modal exceeds viewport')
 def close(self):
  self.key('Escape');require(self.val("!document.querySelector('#mask').classList.contains('on')"),'Escape did not close')
 def snap(self,name,full=False):
  done=[]
  @CB
  def cb(a,b,c):
   err=P();surface=f(w,'webkit_web_view_get_snapshot_finish',P,[P,P,C.POINTER(P)])(a,b,C.byref(err))
   if surface:
    status=f(cairo,'cairo_surface_write_to_png',I,[P,S])(surface,str(out/name).encode());f(cairo,'cairo_surface_destroy',None,[P])(surface);done.append(status==0)
   else:done.append(False)
  f(w,'webkit_web_view_get_snapshot',None,[P,I,I,P,CB,P])(self.view,int(full),0,None,cb,None);wait(lambda:done);require(done[0],name)
 def print_pdf(self,name):
  target=out/name;target.unlink(missing_ok=True);done=[]
  op=f(w,'webkit_print_operation_new',P,[P])(self.view)
  settings=f(gtk,'gtk_print_settings_new',P,[])()
  for k,v in [('printer','Print to File'),('output-file-format','pdf'),('output-uri',target.as_uri()),('print-backgrounds','true')]:f(gtk,'gtk_print_settings_set',None,[P,S,S])(settings,k.encode(),v.encode())
  f(w,'webkit_print_operation_set_print_settings',None,[P,P])(op,settings)
  setup=f(gtk,'gtk_page_setup_new',P,[])();paper=f(gtk,'gtk_paper_size_new',P,[S])(b'na_letter');f(gtk,'gtk_page_setup_set_paper_size',None,[P,P])(setup,paper)
  f(w,'webkit_print_operation_set_page_setup',None,[P,P])(op,setup)
  def ok(a,b):done.append('done')
  def fail(a,e,b):done.append(C.cast(e,C.POINTER(GError)).contents.message.decode())
  signal(op,'finished',None,[P,P],ok);signal(op,'failed',None,[P,P,P],fail)
  f(w,'webkit_print_operation_print',None,[P])(op);wait(lambda:done,90);require(done[0]=='done',done)
  require(target.exists() and target.stat().st_size>10000,'PDF missing/too short');return target
 def destroy(self):f(gtk,'gtk_widget_destroy',None,[P])(self.win);pause(.1)
routes=json.loads((out/'revised.json').read_text())['popups']['routes']
try:
 require(f(gtk,'gtk_init_check',I,[P,P])(None,None),'GTK initialization')
 b=Browser(1440,960);res['launch']='PASS';res['userAgent']=b.val('navigator.userAgent')
 print(res['userAgent'],flush=True)
 ctx=f(w,'webkit_web_view_get_context',P,[P])(b.view);signal(ctx,'download-started',None,[P,P,P],started)
 for x,y in [(1440,960),(1024,768),(768,1024),(390,844),(360,800)]:
  if x!=1440:b=Browser(x,y)
  print('viewport',x,y,b.val('[innerWidth,innerHeight]'),flush=True)
  check(f'{x} exact viewport',lambda:require(b.val('[innerWidth,innerHeight]')==[x,y]))
  check(f'{x} no document overflow',lambda:require(b.val('document.documentElement.scrollWidth<=innerWidth+1')))
  check(f'{x} six original sections',lambda:require(b.val('document.querySelectorAll("#top,#a1,#a2,#a3,#a4,#a5").length===6')))
  check(f'{x} seven process nodes and three cross-cutting branches',lambda:require(b.val('document.querySelectorAll("#process29 .p29-node").length===7&&document.querySelectorAll("#process29 .p29-branch button").length===3')))
  for i in range(6):
   def nav(i=i):
    b.click('#sb [data-go="'+str(i)+'"]');pause(.1);require(b.val('document.querySelector('+json.dumps('#sb [data-go="'+str(i)+'"]')+').getAttribute("aria-current")==="page"'))
   check(f'{x} section {i+1}',nav)
  for a,n in [('a1',6),('a2',5),('a3',3),('a4',5)]:
   for j in range(n):
    def duty(a=a,j=j):
     b.click('#sb [data-go="'+a[-1]+'"]');b.click('.db[data-du="'+a+':'+str(j)+'"]');pause(.06)
     require(b.val('document.querySelector('+json.dumps('.db[data-du="'+a+':'+str(j)+'"]')+').getAttribute("aria-current")==="true"'))
     require(b.val('(()=>{const e=document.querySelector("#p-'+a+'-'+str(j)+'");const r=e.getBoundingClientRect();return r.width>0&&r.left>=-1&&r.right<=innerWidth+1&&document.documentElement.scrollWidth<=innerWidth+1})()'),'duty panel overflow')
    check(f'{x} duty {a}:{j}',duty)
  # All real hash links on desktop; all new routes plus representative old ones on other widths.
  subset=routes if x==1440 else ['image28:recognition','image28:writing','intro','du:a1:0','priority27','index','signals','goal:0','emails','mail:0','cmail:O061','case:O011','fund:F06','rec:R02','budget','analytics27','resource27','weeks','s96','qual27','release27','ninety:0','process29','sopmap29',*[f'stage29:{i}' for i in range(7)],*[f'sop:{i}' for i in range(8)]]
  for ri,k in enumerate(subset):
   if ri%75==0:print("route progress",x,ri,"/",len(subset),flush=True)
   def visit(k=k):b.route(k);b.close();pause(.28)
   check(f'{x} deep link {k}',visit)
  def keyboard():
   b.click('header [data-pop="index"]');require(b.val('document.querySelector("#ixq")===document.activeElement'),'index search focus: '+b.val('document.activeElement.outerHTML.slice(0,150)'))
   b.act('window.__focusables=Array.from(document.querySelectorAll("#mask button:not([hidden]):not(:disabled),#mask a[href],#mask input,#mask textarea,#mask [tabindex]")).filter(x=>x.offsetParent&&x.tabIndex>=0);window.__focusables[0].focus()');b.key('Tab',True)
   require(b.val('document.activeElement===window.__focusables[window.__focusables.length-1]'),'reverse focus trap: '+b.val('document.activeElement.outerHTML.slice(0,150)'))
   b.key('Tab');require(b.val('document.activeElement===window.__focusables[0]'),'forward focus trap')
   b.close();require(b.val('document.activeElement.closest("header")!==null'),'focus restoration: '+b.val('document.activeElement.outerHTML.slice(0,150)'))
  check(f'{x} focus, Shift+Tab and Escape',keyboard)
  check(f'{x} no script or image errors',lambda:require(not b.val('window.__errors'),b.val('window.__errors')))
  b.load();b.snap(f'browser-{x}.png')
  b.act('document.querySelector("#process29").scrollIntoView({block:"start"})');pause(.1);b.snap(f'process-{x}.png')
  b.route('sopmap29');b.snap(f'sop-{x}.png');b.close()
  if x==1440:
   def images():
    b.route('intro')
    for i in range(7):
     b.click('[data-ch28="'+str(i)+'"]');pause(.05);require(b.val('document.querySelector("#story28").innerText.includes("Chapter '+str(i+1)+' of 7")&&document.querySelector("#story28 img").complete&&document.querySelector("#story28 img").naturalWidth===1536'))
    require(b.val('!document.querySelector("video,input[type=file]")'));b.close()
    for k in ['image28:recognition','image28:writing']:
     b.route(k);pause(.1);require(b.val('document.querySelector("#mbb img").naturalWidth===1536'));b.close()
    b.act('location.hash="strategy-6"');pause(.1);require(b.val('!!document.querySelector("#p-a1-5")'))
   check('seven chapters, no video, both concept photographs, duty hash',images)
   def process():
    b.click('#process29 [data-pop="stage29:0"]');require(b.val('document.querySelector("#mbb tbody").rows.length===24'));b.close()
    b.route('stage29:4');require(b.val('document.querySelector("#mbb tbody").rows.length===9'));b.close()
    b.route('sopmap29');require(b.val('document.querySelectorAll(".p29-sop-grid button").length===8'))
    b.click('.p29-sop-grid button[data-pop="sop:6"]');require(b.val('document.querySelectorAll(".p29-steps li").length>=3'));b.close()
   check('actual process and SOP clickable working records',process)
   def actions():
    b.route('case:O011');b.click('[data-send=O011]');require(b.val('!!document.querySelector("[data-undo=O011]")'));b.close()
    b.route('stage29:5');require(b.val('document.querySelector("#mbb tbody").rows.length===4'));b.close()
    b.route('release27');require(b.val('document.querySelector("#mbb").innerText.includes("O011")'));b.close()
    b.route('case:O011');b.click('[data-undo=O011]');b.close()
    b.click('[data-st=money]');b.route('case:O061');require(b.val('!document.querySelector("[data-send=O061]")'));b.close()
    b.route('fund:F06');b.click('[data-rcf]');require(b.val('document.querySelector("#mbb").innerText.includes("Take back finance")'));b.click('[data-rcf]');b.close()
    b.route('dec:0');b.click('[data-ns="0"]');b.close();b.route('rec:R02');require(b.val('document.querySelector("#mbb").innerText.toLowerCase().includes("recorded quote $10,400")'));b.click('[data-quote27=R02]');require(b.val('document.querySelector("#mbb").innerText.toLowerCase().includes("recorded quote $9,000")'));b.click('[data-quote27=R02]');b.close()
    b.route('cap');b.click('[data-cap="140,95,90"]');require(b.val('document.querySelector("#plr").innerText.includes("185")'));b.close()
   check('release, process refresh, undo, actual reconciliation, scenario, quote, capacity',actions)
   def filters():
    b.act('const q=document.querySelector("#vas");q.value="go1";q.dispatchEvent(new Event("change",{bubbles:true}))');pause(.1)
    b.route('list:all');require(b.val('document.querySelector("#mbb").innerText.includes("Gift officer 1")'));b.close()
    b.route('stage29:0');require(b.val('document.querySelector("#mbb tbody").rows.length===8'));b.close()
    b.route('signals');b.click('[data-vf27=o]');require(b.val('document.querySelector("[data-vf27=o]").getAttribute("aria-pressed")==="true"'));b.close()
    b.route('emails');b.click('[data-mfilter27="0"]');require(b.val('document.querySelectorAll(".m27-grid button").length===3'));b.close()
    b.route('index');b.act('const q=document.querySelector("#ixq");q.value="recognition";q.dispatchEvent(new Event("input",{bubbles:true}))');require(b.val('document.querySelector("#ixl").innerText.toLowerCase().includes("recognition")'));b.close()
   check('role, scoped process, VERITAS, email and index filters',filters)
   def download(selector,filename=None):
    before=len(downloaded);b.click(selector);wait(lambda:len(downloaded)>before,15);require(not download_errors,download_errors)
    new=next(p for p in downloads.iterdir() if p.as_uri()==downloaded[-1])
    if filename:require(new.name==filename and new.read_bytes()==(base/filename).read_bytes(),new.name+' byte mismatch')
    return new
   def csv_test():
    b.route('list:all');p=download('[data-e27="list:all"]');require(p.suffix=='.csv' and 'SYNTHETIC' in p.read_text(encoding='utf-8-sig'));rows=list(csv.reader(p.open(encoding='utf-8-sig')));require(len(rows)==9,'scoped report export expected 8 rows');b.close()
   check('native WebKit scoped CSV download',csv_test)
   b.load()
   for route,selector,needle in [
       ('goals','[data-xc="goals"]','Reports on time'),
       ('signals','[data-xc="signals"]','Report'),
       ('release27','[data-e27="releases"]','SYNTHETIC'),
       ('analytics27','[data-e27="analytics"]','Naive'),
       ('mail:0','[data-e27="mail:0"]','Not an official Harvard document'),
       ('cmail:O061','[data-e27="cmail:O061"]','Not an official Harvard document'),
       ('emails','[data-xc="mail"]','Subject')]:
    def exporttest(route=route,selector=selector,needle=needle):
     b.route(route);p=download(selector);require(needle.lower() in p.read_text(encoding='utf-8-sig').lower(),'missing expected export content '+needle);b.close()
    check('native export '+route,exporttest)
   for filename in ['HKS_Stewardship_Records.xlsx','HKS_Stewardship_Brief.pdf','career-profile.html','sample-leadership-reports.pdf','HKS_Stewardship_Email_Playbook.md']:
    def filetest(filename=filename):
     if not b.val('!!document.querySelector('+json.dumps('a[href="'+filename+'"]')+')'):
      b.route('emails' if filename.endswith('.md') else 'src')
     download('a[href="'+filename+'"]',filename)
     if b.val('document.querySelector("#mask").classList.contains("on")'):b.close()
    check('native file download '+filename,filetest)
   def pdf():
    if b.val('document.querySelector("#mask").classList.contains("on")'):b.close()
    b.act('window.dispatchEvent(new Event("beforeprint"))');require(b.val('document.querySelectorAll(".dp").length===19'))
    p=b.print_pdf('browser-print.pdf');s=subprocess.check_output(['pdftotext',str(p),'-']).decode();require('Stewardship process' in s or 'From gift purpose' in s,'process not printed')
    b.act('window.dispatchEvent(new Event("afterprint"))');require(b.val('document.querySelectorAll(".dp").length===4'))
   check('native browser PDF, all 19 panels and restored screen',pdf)
   def modalprint():
    b.route('sop:6');p=b.print_pdf('browser-modal-print.pdf');s=subprocess.check_output(['pdftotext',str(p),'-']).decode();require('Matching funds to ledger' in s or 'Matching funds to the ledger' in s,'SOP missing in print');b.close()
   check('native modal PDF',modalprint)
   check('no live interaction errors',lambda:require(not b.val('window.__errors'),b.val('window.__errors')))
  b.destroy();save()
except Exception as e:
 res['fatal']=traceback.format_exc();print(res['fatal'],flush=True)
finally:
 save();print(json.dumps({'launch':res['launch'],'pass':sum(t['status']=='PASS' for t in res['tests']),'fail':sum(t['status']=='FAIL' for t in res['tests']),'total':len(res['tests'])}),flush=True)
sys.exit(0 if res['launch']=='PASS' and not res.get('fatal') and res['tests'] and all(t['status']=='PASS' for t in res['tests']) else 1)
