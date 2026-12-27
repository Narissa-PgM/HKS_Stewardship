from pathlib import Path
import json,subprocess,re,hashlib
# Reuse actual WebKit browser methods, avoiding re-running the full suite.
source=(Path(__file__).parent/'webkit-smoke.py').read_text().split("routes=json.loads",1)[0]
exec(compile(source,str(Path(__file__).parent/'webkit-smoke.py'),'exec'))
require(f(gtk,'gtk_init_check',I,[P,P])(None,None),'GTK initialization')
b=Browser(1440,960)
b.act('window.dispatchEvent(new Event("beforeprint"))')
require(b.val('document.querySelectorAll(".dp").length===19'))
p=b.print_pdf('browser-print.pdf')
b.act('window.dispatchEvent(new Event("afterprint"))')
require(b.val('document.querySelectorAll(".dp").length===4'))
b.route('sop:6')
m=b.print_pdf('browser-modal-print.pdf');b.close()
# Test distinct numbered duty labels and process/decision content, not hard-wrap order.
t=subprocess.check_output(['pdftotext',str(p),'-']).decode()
mt=subprocess.check_output(['pdftotext',str(m),'-']).decode()
require('Stewardship process' in t and 'Matching funds to the ledger' in mt)
ids=[f'{i}.{j}' for i,n in [(1,6),(2,5),(3,3),(4,5)] for j in range(1,n+1)]
require(all(re.search(r'(?<!\d)'+re.escape(i)+r'(?!\d)',t) for i in ids),'missing duty numbers')
r={'status':'PASS','engine':b.val('navigator.userAgent'),'actual_duty_panels':19,'printed_duty_numbers':ids,'screen_restored_panels':4,'full_pdf_pages':int(re.search(r'Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(p)]).decode())[1]),'modal_pdf_pages':int(re.search(r'Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(m)]).decode())[1]),'html_sha256':hashlib.sha256((base/'index.html').read_bytes()).hexdigest()}
(out/'print-retest.json').write_text(json.dumps(r,indent=2))
b.destroy();print(json.dumps(r,indent=2))
