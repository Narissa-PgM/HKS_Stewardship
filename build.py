from pathlib import Path
import json,base64,hashlib
p=Path(__file__).parent
src=(p/'source-baseline.html' if (p/'source-baseline.html').exists() else p.parent/'upload/index(4).html').read_text()
styles=(p/'style27.css').read_text()+(p/'style28.css').read_text()+(p/'style29.css').read_text()
s=src.replace('</style></head>',styles+'\n</style></head>',1)
s=s.replace('Version 3.0 · December 27, 2026','Version 2.9 · December 27, 2026')
s=s.replace('<h2 class="sh9">Four measures to report every month</h2><div class="kp" id="kp"></div>','<h2 class="sh9">Four measures to report every month</h2><p id="scope27" class="scope27"></p><div class="kp" id="kp"></div><details class="decision28"><summary>Decision register · owners, deadlines and next actions</summary><div id="priority27"></div><button class="lk" data-pop="priority27">Open full decision register ›</button></details>')
s=s.replace('<span class="pl on" aria-current="page">Visual brief</span>','<span class="pl on" aria-current="page">Visual brief</span><button class="pl" data-pop="institution27">HKS context</button>')
s=s.replace('PDF ↓</a>','Executive brief PDF ↓</a>').replace('Career profile ↗','Career profile ↓')
s=s.replace('id="mask" role="dialog"','id="mask" aria-hidden="true" role="dialog"')
s=s.replace('Every donor, fund, story and figure is invented · As of December 26, 2026','Every donor, fund, story and figure in the sample is invented · Proposed, not approved · As of December 26, 2026')
s=s.replace('12 sample reports, one format','12 sample reports, one format')
mapblock='<h2 class="sh9">The posting’s 19 duties, in its order. Choose one to see the work.</h2><div id="dmap"></div>'
assert mapblock in s
s=s.replace(mapblock,'',1).replace('<div id="pix"></div></div>', '<div id="pix"></div>'+mapblock+'</div>',1)
s=s.replace('<button class="pl" data-pop="piece:impact">Writing samples</button>','<button class="pl" data-pop="piece:impact">Writing samples</button><button class="pl" data-pop="emails">✉ Email workbench</button>')
s=s.replace('<div id="pix"></div>', '<h2 class="sh9">Stewardship process &amp; SOP control map</h2><div id="process29"></div><div id="pix"></div>',1)
s=s.replace('<button class="pl" data-pop="emails">✉ Email workbench</button>','<button class="pl" data-pop="emails">✉ Email workbench</button><button class="pl" data-pop="process29">Process &amp; SOP</button>')
s=s.replace('Watch the intro, 1 minute 20 seconds','Open seven-chapter introduction')
files=['HKS_Stewardship_Records.xlsx','HKS_Stewardship_Brief.pdf','career-profile.html','sample-leadership-reports.pdf','HKS_Stewardship_Email_Playbook.md']
mime=['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','application/pdf','text/html','application/pdf','text/markdown']
assets={}
for n,m in zip(files,mime):
 b=(p/n).read_bytes();assets[n]={'mime':m,'sha256':hashlib.sha256(b).hexdigest(),'base64':base64.b64encode(b).decode()}
script=(p/'app.js').read_text()
for tag,name in [('__PHOTO_RECOGNITION__','recognition-concept.webp'),('__PHOTO_WRITING__','report-concept.webp')]:
 script=script.replace(tag,'data:image/webp;base64,'+base64.b64encode((p/name).read_bytes()).decode())
# standalone companion downloads and explicit label; run after all declarations
assetjs="""
document.addEventListener('click',e=>{
 const a=e.target.closest('a[href]');if(!a)return;
 const name=a.getAttribute('href'),raw=document.getElementById('companion-files');
 if(!raw)return;const files=JSON.parse(raw.textContent),spec=files[name];if(!Object.prototype.hasOwnProperty.call(files,name)||!spec)return;
 e.preventDefault();const data=Uint8Array.from(atob(spec.base64),c=>c.charCodeAt(0));
 const url=URL.createObjectURL(new Blob([data],{type:spec.mime})),link=document.createElement('a');link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),2000);toast('Download prepared: '+name);
});
"""
start=s.index('<script>');end=s.index('</script>',start)
s=s[:start]+'<script type="application/json" id="companion-files">'+json.dumps(assets,separators=(',',':'))+'</script>\n<script>'+script+assetjs+'</script>'+s[end+len('</script>'):]
(p/'index.html').write_text(s);(p/'asset-handler.js').write_text(assetjs)