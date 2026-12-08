from pathlib import Path
import unittest,unittest.mock as mock,tempfile,json,subprocess,sys,ast
import install_prepared18 as m
class InstallerTests(unittest.TestCase):
 def test_process_scope(self):
  def p(name,exe,cmd):return {'Name':name,'ExecutablePath':exe,'CommandLine':cmd,'ProcessId':123}
  self.assertFalse(m.blocked([p('Godot.exe','C:/tools/Godot.exe','Godot --path D:/other'),p('DesktopFriends.exe','D:/v2/DesktopFriends.exe','v2')]))
  self.assertTrue(m.blocked([p('Godot.exe','C:/tools/Godot.exe','Godot --path "'+str(m.ROOT)+'"')]))
  self.assertTrue(m.blocked([p('Godot.exe','C:/tools/Godot.exe','Godot --main-pack "'+str(m.INSTALL/'DesktopFriends.pck')+'"')]))
  self.assertTrue(m.blocked([p('DesktopFriends.exe',str(m.INSTALL/'DesktopFriends.exe'),'')]))
  self.assertFalse(m.blocked([p('Godot.exe','C:/tools/Godot.exe',None)]))
  self.assertFalse(m.blocked([p('Godot.exe','C:/tools/Godot.exe','Godot --path "'+str(m.ROOT)+'-other"')]))
  self.assertFalse(m.blocked([p("Godot.exe","C:/tools/Godot.exe",'Godot --path "'+str(m.ROOT/"games/typing-pet-haru")+'" --editor')]))
 def simulate(self,fail):
  with tempfile.TemporaryDirectory(dir=m.B) as td:
   p=Path(td);inst=p/'install';inst.mkdir();(inst/'animal-packs').mkdir();b=p/'build';b.mkdir();(b/'test-logs').mkdir();audit={}
   for tag,(target,candidate) in m.FILES.items():
    (inst/target).write_bytes(('old-'+tag).encode());(p/candidate).write_bytes(('new-'+tag).encode());audit[tag]={'before_sha256':m.sha(inst/target),'candidate_sha256':m.sha(p/candidate)}
   (inst/'LATEST-RUNTIME.json').write_text('{"keep":true}')
   for n in ['SUMMARY.md','smooth18.png','install_prepared18.py','regression_gate18.py']:(p/n).write_text('test')
   for n in ['validation.json','patch-audit.json','baseline-failures.json','baseline-test-results.json']:(b/n).write_text('{}')
   with mock.patch.multiple(m,P=p,B=b,INSTALL=inst,OUTPUT=p/'output'),mock.patch.object(m,'preflight',return_value=(audit,{})),mock.patch.object(m,'stopped'),mock.patch.object(m.subprocess,'run',return_value=subprocess.CompletedProcess([],1 if fail else 0,b'PASS',b'')):
    if fail:
     with self.assertRaises(AssertionError):m.apply()
     self.assertEqual(json.loads((inst/'LATEST-RUNTIME.json').read_text()),{'keep':True})
    else:m.apply();self.assertEqual(json.loads((inst/'LATEST-RUNTIME.json').read_text())['pck_sha256'],audit['main']['candidate_sha256'])
   for tag,(target,_candidate) in m.FILES.items():
    self.assertEqual(m.sha(inst/target),audit[tag]['before_sha256' if fail else 'candidate_sha256']);self.assertEqual(m.sha(p/'output/backup'/target),audit[tag]['before_sha256'])
   rb=(p/'output/rollback.py').read_text(encoding='utf-8');ast.parse(rb);self.assertNotIn('from prepare_patch import index',rb);self.assertIn('CommandLine',rb)
 def test_two_file_install_and_record(self):self.simulate(False)
 def test_failed_install_restores_both_and_latest(self):self.simulate(True)
 def test_preflight(self):m.preflight()
if __name__=='__main__':unittest.main()
