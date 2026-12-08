from pathlib import Path
import subprocess,sys,time,hashlib
P=Path(__file__).resolve().parent
while hashlib.sha256((P/'candidate21.pck').read_bytes()).hexdigest()!='baf87745290538891cd20d8660d2ae0812e2795263b5a504433965a27abb1798':time.sleep(1)
for name in ['render_requests21.py','compose21.py']:
 with (P/(name+'.chain.log')).open('w',encoding='utf-8') as log:
  code=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/name)],cwd=P,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
 assert code==0,name
print('FINAL PREVIEW READY')
