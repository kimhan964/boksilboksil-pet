from pathlib import Path
import subprocess,os,json
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build3';D=B/'deployment11'
GODOT='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
ANIMALS='C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA']
results=json.loads((B/'test-results.json').read_text());quality=json.loads((B/'validation.json').read_text())
for name,marker in [('previous','ACTIONS11_PREVIOUS_TEST PASS'),('hold','ACTIONS11_HOLD_TEST PASS'),('boundaries','FENNEC_BOUNDARIES_TEST')]:
 log=B/(name+'-test.log')
 with log.open('w',encoding='utf-8') as f:r=subprocess.run([GODOT,'--headless','--path',str(ROOT),'--main-pack',str(D/'DesktopFriends.candidate11.pck'),'--script',str(ROOT/(f'tests/fennec_actions11_{name}_test.gd' if name!='boundaries' else 'tests/fennec_actions10_boundaries_test.gd')),'--','--animal-pack-dir='+ANIMALS],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=110,creationflags=subprocess.CREATE_NO_WINDOW)
 text=log.read_text(encoding='utf-8');ok=r.returncode==0 and marker in text and 'SCRIPT ERROR' not in text and ('failures=0' in text if name=='boundaries' else True)
 results.append({'name':name,'passed':ok});print(name,ok,text[-3000:],flush=True)
quality['tests']=results;(B/'test-results.json').write_text(json.dumps(results,indent=2));(B/'validation.json').write_text(json.dumps(quality,indent=2))
