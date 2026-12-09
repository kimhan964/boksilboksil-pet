from pathlib import Path
import json
P=Path(__file__).resolve().parent
old=(P/'install_prepared22.py').read_text(encoding='utf-8')
prefix=old[:old.index('GATES=')].replace('candidate22','candidate23').replace('request21 as --path','dance23 as --path').replace('v1-optimize22-20261208','v1-dance23-20261209').replace('e9578f81dad6d8ed9077523f399d4d480652e845ebc5d3961c846966b5fa79bc','a7a8265aeb5e8dda7c5a4b131a6995b993b8d06391f8e4e47f842cd6f08fca46')
candidate=json.loads((P/'evidence23/patch-audit.json').read_text())['candidate_sha256']
body='''
CANDIDATE=__CANDIDATE__
GATES=('request21_test','request21_policy_test','interact20_test','idle19_test','smooth18_test','commerce_access_test','walk_gait_v1_test','dance23_test')

def signature(text):
 return dict(diagnostics=sorted(l.strip() for l in text.splitlines() if l.startswith(('ERROR:','SCRIPT ERROR:','WARNING:')) and 'root certificate store' not in l),summaries=[l.strip() for l in text.splitlines() if 'PASS' in l or 'failures=' in l or 'pass=true' in l])

def preflight(check_processes=True):
 if not __debug__:raise RuntimeError('Do not disable safety assertions')
 if OUTPUT.exists():raise RuntimeError('Backup/output folder already exists')
 a=load(P/'evidence23/patch-audit.json');q=load(P/'evidence23/validation.json');seal=load(P/'release-seal23.json')
 assert sha(INSTALL/'DesktopFriends.pck')==sha(P/'candidate22.pck')==BASELINE==a['baseline_sha256']==seal['baseline_sha256']
 assert sha(P/'candidate23.pck')==CANDIDATE==a['candidate_sha256']==seal['candidate_sha256']
 assert GODOT.is_file() and sha(GODOT)==seal['godot_sha256']
 assert shutil.disk_usage(INSTALL).free>2*(P/'candidate23.pck').stat().st_size+64*1024*1024
 for name,expected in seal['artifacts'].items():
  target=(P/name).resolve();assert target.is_relative_to(P)
  assert sha(target)==expected,'Changed artifact: '+name
 assert q['status']=='PASS' and len(q['comparisons'])==29 and all(r['equivalent'] for r in q['comparisons'])
 assert len(q['tests'])==58 and len({(r['name'],r['version']) for r in q['tests']})==58
 for comparison in q['comparisons']:
  rows=[next(r for r in q['tests'] if r['name']==comparison['name'] and r['version']==v) for v in (22,23)]
  assert all(rows[0][k]==rows[1][k] for k in ('returncode','diagnostics','summaries','passed'))
  files=[P/'evidence23'/f"{comparison['name']}-{v}.json" for v in (22,23)]
  if all(f.exists() for f in files):assert load(files[0])==load(files[1])
 dance=load(P/'evidence23/dance23_test-23.json')
 assert dance['status']=='PASS' and not dance['failures'] and dance['sequences']==96 and dance['checks']>=277676
 assert load(P/'evidence23/preservation.json')['status']=='PASS'
 assert load(P/'evidence23/preview.json')['status']=='PASS'
 from pck19 import index
 before=index(INSTALL/'DesktopFriends.pck');after=index(P/'candidate23.pck')
 assert set(before)==set(after)
 assert sorted(n for n in before if before[n]!=after[n])==a['changed']==['scripts/desktop_pet.gd','scripts/desktop_pet_motion.gd','scripts/desktop_pet_view.gd','scripts/friend_menu.gd']
 assert a['added']==[] and a['unchanged_entries']==952
 for name,expected in a['resources'].items():assert after[name]==expected==sha(P/'resources'/name)
 for name,expected in seal['animal_packs'].items():assert sha(INSTALL/'animal-packs'/name)==expected
 if check_processes:stopped()
 print('DANCE23 PREFLIGHT PASS - read only; installation unchanged')
 return a,q

def isolated_test(pack,output):
 profile=output/'profile';profile.mkdir(parents=True,exist_ok=False)
 env=os.environ.copy();env.update(APPDATA=str(profile),LOCALAPPDATA=str(profile))
 results=load(P/'evidence23/validation.json')['tests']
 for name in GATES:
  script=P/'idle19_test.gd' if name=='idle19_test' else P/'tests'/(name+'.gd')
  cmd=[str(GODOT),'--headless','--path',str(P),'--main-pack',str(pack),'--script',str(script),'--quit-after','600','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(output/(name+'.json'))]
  with (output/(name+'.log')).open('w',encoding='utf-8') as log:
   code=subprocess.Popen(cmd,cwd=P,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
  text=(output/(name+'.log')).read_text(encoding='utf-8')
  assert code==0 and 'SCRIPT ERROR' not in text and not re.search(r'failures=[1-9]',text),name
  if name=='dance23_test':assert load(output/(name+'.json'))['status']=='PASS'
  else:
   row=next(r for r in results if r['name']==name and r['version']==23)
   assert row['passed'] and signature(text)=={k:row[k] for k in ('diagnostics','summaries')}
 (output/'gate-report.json').write_text(json.dumps({'status':'PASS','tests':list(GATES),'baseline_sha256':BASELINE}),encoding='utf-8')
'''.replace('__CANDIDATE__',repr(candidate))
rollback=old[old.index('def rollback('):old.index('def isolated_test(')]
tail=old[old.index('def write_rollback('):]
tail=tail.replace('22','23').replace('OPTIMIZE','DANCE').replace('optimization_version','dance_version').replace("'patch-audit23.json'","'evidence23/patch-audit.json'").replace("P/'evidence23/final'","P/'evidence23'").replace("'evidence23-final'","'evidence23'")
# Flat filenames in installation records; avoid recreating a nested filename under OUTPUT.
tail=tail.replace('shutil.copy2(P/name,OUTPUT/name)','shutil.copy2(P/name,OUTPUT/Path(name).name)').replace('optimize23_hotpatches','dance23_hotpatches')
(P/'install_prepared23.py').write_text(prefix+body+'\n'+rollback+'\n'+tail,encoding='utf-8')
print('prepared installer23; no installation performed')
