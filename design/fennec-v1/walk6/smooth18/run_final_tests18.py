from pathlib import Path
import json,subprocess,os,concurrent.futures,re
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build';G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe';INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview')
prior=['fennec_short13_test','fennec_outfits13_test','fennec_actions12_test','fennec_actions12_previous_test','fennec_actions11_hold_test','fennec_actions10_boundaries_test','walk_gait_v1_test']
existing=['commerce_access_test','cozy_furniture_test','furniture_drop_test','furniture_placement_test','furniture_styles_test','home_progression_test','living_space_test','toy_play_test','unlock_progression_test','context_reactions_test','pointer_carry_stability_test','outfit_current_test','package_config_test','menu_organization_test']
T=B/'tests';T.mkdir(exist_ok=True)
for n in existing:
 text=(B/'baseline/main/tests'/(n+'.gd')).read_text(encoding='utf-8-sig')
 # Run the installed test code with packs pre-mounted, isolated writes, and offline app mode.
 i=text.find('func _initialize(');end=text.find('\n',i);line=text[i:end];body=line.split('-> void:',1)[-1] if '-> void:' in line else line.split('):',1)[-1]
 signature=line[:len(line)-len(body)]
 inject='\n\tif not preload("res://tests/pack_fixture.gd").mount():quit(1);return\n\tProjectSettings.set_setting("commerce/enabled",false)\n'
 if body.strip():inject+='\t'+body.strip()+'\n'
 text=text[:i]+signature+inject+text[end+1:];(T/(n+'.gd')).write_text(text,encoding='utf-8')
def run(n,baseline=False):
 out=B/'test-logs';out.mkdir(exist_ok=True);tag=n+('-baseline' if baseline else '');env=os.environ.copy();env['APPDATA']=str(B/'test-data'/tag);env['LOCALAPPDATA']=env['APPDATA'];script=ROOT/'tests'/(n+'.gd') if n in prior and n!='walk_gait_v1_test' else T/(n+'.gd');pack=INSTALL/'DesktopFriends.pck' if baseline else P/'candidate18.pck'
 timed_out=False;returncode=None
 try:
  with (out/(tag+'.log')).open('w',encoding='utf-8') as log:r=subprocess.run([G,'--headless','--path',str(ROOT),'--main-pack',str(pack),'--script',str(script),'--','--animal-pack-dir='+str(INSTALL/'animal-packs' if baseline else INSTALL/'animal-packs')],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180 if n=='pointer_carry_stability_test' else 70,creationflags=subprocess.CREATE_NO_WINDOW)
  returncode=r.returncode;txt=(out/(tag+'.log')).read_text(encoding='utf-8');ok=r.returncode==0 and 'SCRIPT ERROR' not in txt and 'Parse Error' not in txt and not re.search(r'failures=[1-9]',txt)
 except subprocess.TimeoutExpired:ok=False;timed_out=True
 return {'name':n,'passed':ok,'baseline':baseline,'log':tag+'.log','timed_out':timed_out,'returncode':returncode,'timeout_seconds':180 if n=='pointer_carry_stability_test' else 70}
import hashlib
run_sha=hashlib.sha256((P/'candidate18.pck').read_bytes()).hexdigest()
old=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(run,prior+existing))
for r in results:
 print(r,flush=True)
(B/'test-results.json').write_text(json.dumps(results,indent=2));print('FINAL TESTS',sum(r['passed'] for r in results),'/',len(results),flush=True)

assert hashlib.sha256((P/'candidate18.pck').read_bytes()).hexdigest()==run_sha
(B/'test-provenance.json').write_text(json.dumps({'main_sha256':run_sha},indent=2))
