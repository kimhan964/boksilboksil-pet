from pathlib import Path
import subprocess,sys,json,time,shutil,concurrent.futures,hashlib
P=Path(__file__).resolve().parent
def call(name,*args):
 code=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/name),*args],cwd=P,creationflags=subprocess.CREATE_NO_WINDOW).wait()
 assert code==0,(name,code)
# Each launched test exits itself; no process control or installation.
import run20
results=[run20.run(n,pack_override=P/'candidate21-next3.pck') for n in ['request21_test','request21_policy_test']]
(P/'request-results.json').write_text(json.dumps({'status':'PASS' if all(r['passed'] for r in results) else 'FAIL','tests':results},indent=2))
assert all(r['passed'] for r in results),results
while not (P/'validation.json').exists():time.sleep(2)
shutil.copy2(P/'candidate21-next3.pck',P/'candidate21.pck')
call('run20.py','--candidate-only')
call('run_menu21.py')
call('render_zero.py')
from PIL import Image,ImageChops
old=P/'zero-renders/baseline';new=P/'zero-renders/candidate'
diff=[f.name for f in old.glob('*.png') if ImageChops.difference(Image.open(f).convert('RGBA'),Image.open(new/f.name).convert('RGBA')).getbbox()]
(P/'zero-results.json').write_text(json.dumps({'status':'PASS' if not diff and len(list(old.glob('*.png')))==32 else 'FAIL','count':len(list(old.glob('*.png'))),'differences':diff},indent=2))
print('FINAL21 TESTS AND ZERO DONE',flush=True)
