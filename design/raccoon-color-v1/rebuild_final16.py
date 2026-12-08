from inspect16 import P,B
import subprocess,sys,shutil,json
for step in range(2):
 r=subprocess.run([sys.executable,'-B',str(P/'build16.py')],capture_output=True);(B/('final-build-'+str(step)+'.log')).write_bytes(r.stdout+r.stderr);assert r.returncode==0
 shutil.copy2(P/'pet-raccoon.pck',B/'animal-packs/pet-raccoon.pck')
 if step==0:
  r=subprocess.run([sys.executable,'-B',str(P/'signature16.py')],capture_output=True);assert r.returncode==0
  sig=json.loads((B/'signatures.json').read_text());f=P/'resources/main/assets/species-v3/raccoon/jump-settle.json';m=json.loads(f.read_text())
  for age in ['adult','baby']:
   v=next(v for v in m['stages'][age]['variants'] if 'installed' in v['file']);v['signature']=sig['4/'+age]['signature']
  f.write_text(json.dumps(m,indent=2))
print('FINAL16 BUILD READY')
