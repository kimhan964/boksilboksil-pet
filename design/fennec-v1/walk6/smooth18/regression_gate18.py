"""Only the seven explicitly approved, diagnostically identical baseline failures are accepted."""
from pathlib import Path
import hashlib,json,re
APPROVED={
'furniture_placement_test':'window_seat fixture lookup',
'home_progression_test':'retired OpenFurniture button expectation',
'living_space_test':'furniture ground / original layout lost',
'toy_play_test':'mouse pursuit / interaction stuck',
'unlock_progression_test':'removed ACTION_ROUTES member',
'pointer_carry_stability_test':'headless carry test / deferred UI cleanup',
'menu_organization_test':'pre-album section button count/index expectation'}
def signature(result,log_dir):
 text=(Path(log_dir)/result['log']).read_text(encoding='utf-8')
 lines=[]
 for line in text.splitlines():
  if line.startswith(('SCRIPT ERROR:','ERROR:')) and 'root certificate store' not in line and 'Failed to load script' not in line:
   lines.append(line.strip())
  elif 'failures=' in line and not re.search(r'failures=(0|\[\])',line):lines.append(line.strip())
 if result.get('timed_out'):lines.append('TIMEOUT:'+str(result.get('timeout_seconds',70)))
 else:lines.append('EXIT:'+str(result.get('returncode','MISSING')))
 return sorted(lines)
def evaluate(tests,baseline,log_dir):
 originals={r['name']:r for r in baseline};accepted=[];regressions=[]
 for result in tests:
  if result['passed']:continue
  name=result['name'];old=originals.get(name)
  if name not in APPROVED or not old or old['passed']:
   regressions.append(name+': not an approved failing baseline');continue
  a=signature(old,log_dir);b=signature(result,log_dir)
  if not a or a!=b:regressions.append(name+': failure signature changed');continue
  accepted.append({'name':name,'status':'baseline_identical_failure','cause':APPROVED[name],'signature':a,'baseline_log':old['log'],'candidate_log':result['log']})
 return {'accepted':accepted,'new_failures':regressions}
def assert_gate(q,baseline,log_dir):
 assert len(q['tests'])>=21,'Regression suite incomplete'
 evaluated=evaluate(q['tests'],baseline,log_dir)
 assert not evaluated['new_failures'],'New regression: '+str(evaluated['new_failures'])
 assert q.get('baseline_identical_failures')==evaluated['accepted'],'Baseline proof changed'
 return evaluated
