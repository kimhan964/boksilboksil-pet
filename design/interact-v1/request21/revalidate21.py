from pathlib import Path
import sys,subprocess,shutil,json,concurrent.futures
import run20
P=Path(__file__).resolve().parent
results=[run20.run(n,pack_override=P/'candidate21-revised.pck') for n in ['request21_test','request21_policy_test']]
(P/'request-results.json').write_text(json.dumps({'status':'PASS' if all(r['passed'] for r in results) else 'FAIL','tests':results},indent=2))
assert all(r['passed'] for r in results),results
shutil.copy2(P/'candidate21.pck',P/'revisions/candidate21-before-success-fix.pck')
shutil.copy2(P/'candidate21-revised.pck',P/'candidate21.pck')
def call(name,*args):
 with (P/(name+'.revision.log')).open('w',encoding='utf-8') as log:
  code=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/name),*args],cwd=P,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
 assert code==0,(name,code)
def preview():call('render_requests21.py');call('compose21.py')
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 jobs=[pool.submit(call,'run20.py','--candidate-only'),pool.submit(preview)]
 for job in jobs:job.result()
call('run_menu21.py');call('render_zero.py')
from PIL import Image,ImageChops
files=list((P/'zero-renders/baseline').glob('*.png'))
diff=[f.name for f in files if ImageChops.difference(Image.open(f).convert('RGB'),Image.open(P/'zero-renders/candidate'/f.name).convert('RGB')).getbbox()]
(P/'zero-results.json').write_text(json.dumps({'status':'PASS' if len(files)==32 and not diff else 'FAIL','count':len(files),'differences':diff},indent=2))
print('REVISION TESTS RENDERS COMPLETE')
