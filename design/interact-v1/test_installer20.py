from pathlib import Path
import sys,unittest,json,hashlib,ast
from unittest.mock import patch
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
import install_prepared20 as I
class Safety(unittest.TestCase):
 def proc(self,command,name='Godot.exe',exe='C:/else/Godot.exe'):
  return {'Name':name,'ExecutablePath':exe,'CommandLine':command,'ProcessId':123}
 def test_scope(self):
  root=str(I.ROOT);inst=str(I.INSTALL)
  cases=[
   (self.proc('Godot.exe --path "'+root+'"'),True),
   (self.proc('Godot.exe --path "'+root+'/games/typing-pet-haru"'),False),
   (self.proc('Godot.exe --path "'+root+'/design/idle-v1/install19"'),False),
   (self.proc('Godot.exe --path "'+root+'2"'),False),
   (self.proc('Godot.exe --main-pack "'+inst+'/DesktopFriends.pck"'),True),
   (self.proc('other',name='DesktopFriends.exe',exe=inst+'/DesktopFriends.exe'),True),
   (self.proc('Godot.exe --path=C:/other'),False),
   (self.proc('Godot.exe --path="'+root+'"'),True)]
  for obj,expected in cases:self.assertEqual(bool(I.blocked([obj])),expected,obj)
 def test_existing_backup_refused_before_read(self):
  with patch.object(Path,'exists',return_value=True):
   with self.assertRaisesRegex(RuntimeError,'already exists'):I.preflight()
 def test_baseline_mismatch_refused(self):
  with patch.object(Path,'exists',return_value=False),patch.object(I,'load',return_value={'baseline_sha256':I.BASELINE}),patch.object(I,'sha',return_value='wrong'):
   with self.assertRaisesRegex(AssertionError,'baseline SHA mismatch'):I.preflight()
 def test_default_is_readonly(self):
  tree=ast.parse((P/'install_prepared20.py').read_text(encoding='utf-8'))
  funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
  source=ast.get_source_segment((P/'install_prepared20.py').read_text(encoding='utf-8'),funcs['preflight'])
  for forbidden in ['mkdir(','.write_', 'copy2(', 'Popen(', 'isolated_test(']:self.assertNotIn(forbidden,source)
 def test_wmi_denial_uses_readonly_native_fallback(self):
  other=self.proc('Godot.exe --path "'+str(I.ROOT)+'/games/typing-pet-haru"')
  with patch.object(I.subprocess,'run',side_effect=I.subprocess.CalledProcessError(1,'query')),patch.object(I,'native_processes',return_value=[other]) as native:
   I.stopped();native.assert_called_once()
 def test_no_termination(self):
  text=(P/'install_prepared20.py').read_text(encoding='utf-8')
  for forbidden in ['.kill(','.terminate(','taskkill','Stop-Process','--import']:self.assertNotIn(forbidden,text)
 def test_rollback_conflict_and_restore(self):
  sandbox=P/'installer-sandbox';sandbox.mkdir(exist_ok=True)
  install=sandbox/'install';backup=sandbox/'backup';install.mkdir(exist_ok=True);backup.mkdir(exist_ok=True)
  old=b'baseline fixture';new=b'candidate fixture'
  (backup/'DesktopFriends.pck').write_bytes(old);(install/'DesktopFriends.pck').write_bytes(new)
  (backup/'LATEST-RUNTIME.json').write_text('{"old":true}')
  (install/'LATEST-RUNTIME.json').write_text('{"old":false}')
  h=lambda b:hashlib.sha256(b).hexdigest()
  with patch.object(I,'INSTALL',install),patch.object(I,'BASELINE',h(old)):
   with self.assertRaisesRegex(AssertionError,'unrelated'):I.rollback(backup,'wrong')
   self.assertEqual((install/'DesktopFriends.pck').read_bytes(),new)
   I.rollback(backup,h(new))
   self.assertEqual((install/'DesktopFriends.pck').read_bytes(),old)
   self.assertEqual(json.loads((install/'LATEST-RUNTIME.json').read_text()),{'old':True})
 def test_automatic_rollback_simulated_transaction(self):
  # Not a real --apply run: all paths and process/test boundaries are replaced.
  sandbox=P/'installer-sandbox'/('transaction-'+str(__import__('time').time_ns()))
  prep=sandbox/'prepare';install=sandbox/'install';out=sandbox/'output'
  prep.mkdir(parents=True);install.mkdir()
  old=b'old fixture';new=b'new fixture'
  (prep/'candidate20.pck').write_bytes(new);(install/'DesktopFriends.pck').write_bytes(old)
  (install/'LATEST-RUNTIME.json').write_text('{"retained":"yes"}')
  h=lambda v:hashlib.sha256(v).hexdigest()
  a={'candidate_sha256':h(new)}
  with patch.object(I,'P',prep),patch.object(I,'INSTALL',install),patch.object(I,'OUTPUT',out),patch.object(I,'BASELINE',h(old)),patch.object(I,'preflight',return_value=(a,{})),patch.object(I.subprocess,'run',return_value=__import__('types').SimpleNamespace(stdout=b'[]')),patch.object(I,'isolated_test',side_effect=RuntimeError('simulated test failure')):
   with self.assertRaisesRegex(RuntimeError,'simulated test failure'):I.apply()
  self.assertEqual((install/'DesktopFriends.pck').read_bytes(),old)
  self.assertEqual(json.loads((install/'LATEST-RUNTIME.json').read_text()),{'retained':'yes'})
  self.assertTrue((out/'rollback.py').is_file())
  self.assertEqual((out/'backup/DesktopFriends.pck').read_bytes(),old)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Safety))
 (P/'installer-tests.json').write_text(json.dumps({'status':'PASS' if result.wasSuccessful() else 'FAIL','tests':result.testsRun,'real_apply_called':False},indent=2))
 sys.exit(0 if result.wasSuccessful() else 1)
