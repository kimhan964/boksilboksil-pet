from pathlib import Path
import json,subprocess,os,concurrent.futures,re,sys,hashlib,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[2];INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
prior=['fennec_short13_test','fennec_outfits13_test','fennec_actions12_test','fennec_actions12_previous_test','fennec_actions11_hold_test','fennec_actions10_boundaries_test','walk_gait_v1_test']
existing=['commerce_access_test','cozy_furniture_test','furniture_drop_test','furniture_placement_test','furniture_styles_test','home_progression_test','living_space_test','toy_play_test','unlock_progression_test','context_reactions_test','pointer_carry_stability_test','outfit_current_test','package_config_test','menu_organization_test']
def prepare():
 t=P/'tests';t.mkdir(exist_ok=True)
 for n in prior+existing+['smooth18_test']:
  src=ROOT/'tests'/(n+'.gd') if n in prior else P/'baseline/tests'/(n+'.gd')
  if n=='smooth18_test':src=ROOT/'design/fennec-v1/walk6/smooth18/smooth18_test.gd'
  text=src.read_text(encoding='utf-8-sig')
  if n in existing:
   i=text.find('func _initialize(');end=text.find('\n',i);line=text[i:end];body=line.split('-> void:',1)[-1] if '-> void:' in line else line.split('):',1)[-1]
   signature=line[:len(line)-len(body)]
   inject='\n\tif not preload("res://tests/pack_fixture.gd").mount():quit(1);return\n\tProjectSettings.set_setting("commerce/enabled",false)\n'
   if body.strip():inject+='\t'+body.strip()+'\n'
   text=text[:i]+signature+inject+text[end+1:]
  (t/(n+'.gd')).write_text(text,encoding='utf-8')
def run(n,baseline=False,pack_override=None):
 tag=n+('-baseline' if baseline else '-candidate')
 logs=P/'test-logs';logs.mkdir(exist_ok=True)
 profile=P/'profile'/tag;profile.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile);env['GODOT_SILENCE_ROOT_WARNING']='1'
 pack=Path(pack_override) if pack_override else (INSTALL/'DesktopFriends.pck' if baseline else P/'candidate19.pck')
 script=P/(n+'.gd') if n=='idle19_test' else P/'tests'/(n+'.gd')
 cmd=[G,'--headless','--path',str(P),'--main-pack',str(pack),'--script',str(script),'--quit-after','600','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(P/(tag+'.json'))]
 with (logs/(tag+'.log')).open('w',encoding='utf-8') as log:
  proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  # No timeout/terminate/kill: Godot exits itself after tests (or --quit-after).
  code=proc.wait()
 txt=(logs/(tag+'.log')).read_text(encoding='utf-8')
 passed=code==0 and not any(s in txt for s in ['SCRIPT ERROR','Parse Error','Assertion failed']) and not re.search(r'failures=[1-9]',txt)
 passed=passed and bool('PASS' in txt or 'pass=true' in txt or re.search(r'failures=(0|\[\])',txt))
 if n=='idle19_test':passed=passed and 'IDLE19_TEST PASS' in txt
 result=dict(name=n,baseline=baseline,passed=passed,returncode=code,timed_out=False,log=tag+'.log')
 print(json.dumps(result),flush=True);return result
def signature(r):
 txt=(P/'test-logs'/r['log']).read_text(encoding='utf-8')
 lines=[l.strip() for l in txt.splitlines() if (l.startswith(('SCRIPT ERROR:','ERROR:')) and not any(s in l for s in ['root certificate store','Failed to load script'])) or ('failures=' in l and not re.search(r'failures=(0|\\[\\])',l))]
 return sorted(lines)+['EXIT:'+str(r['returncode'])]
def main():
 prepare()
 if '--smoke' in sys.argv:
  print(run('idle19_test'));return
 jobs=[(n,b) for n in prior+existing+['smooth18_test','idle19_test'] for b in [True,False]]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(lambda a:run(*a),jobs))
 (P/'test-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 before={r['name']:r for r in results if r['baseline']};regressions=[];accepted=[]
 for r in results:
  if r['baseline'] or r['passed']:continue
  b=before[r['name']]
  if b['passed'] or signature(r)!=signature(b):regressions.append(r['name'])
  else:accepted.append({'name':r['name'],'signature':signature(r)})
 a=json.loads((P/'idle19_test-baseline.json').read_text());b=json.loads((P/'idle19_test-candidate.json').read_text())
 differences=[]
 for k,row in a['species'].items():
  if row['first_sha256']!=b['species'][k]['first_sha256']:differences.append(k+'/first')
  if row['actions']!=b['species'][k]['actions']:differences.append(k+'/actions')
 q={'status':'PASS' if not regressions and not differences else 'FAIL','new_failures':regressions,'baseline_identical_failures':accepted,'nonidle_or_frame0_differences':differences,'tests':results,'candidate_sha256':hashlib.sha256((P/'candidate19.pck').read_bytes()).hexdigest()}
 (P/'validation.json').write_text(json.dumps(q,indent=2),encoding='utf-8');print('GATE',q['status'],regressions,differences,flush=True)
if __name__=='__main__':main()
