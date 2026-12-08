from pathlib import Path
import importlib.util,tempfile,unittest,unittest.mock as m,hashlib,json,subprocess,sys
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('install15',P/'install_prepared15.py');m15=importlib.util.module_from_spec(spec);spec.loader.exec_module(m15)
class InstallTests(unittest.TestCase):
 def test_real_preflight_passes_verified_baseline_exceptions(self):
  m15.preflight()
 def test_process_scope(self):
  def response(path,name):return subprocess.CompletedProcess([],0,json.dumps([{'Id':12,'Path':path,'ProcessName':name}]).encode(),b'')
  with m.patch.object(m15.subprocess,'run',return_value=response('C:\\v2\\DesktopFriends.exe','DesktopFriends')):m15.stopped()
  with m.patch.object(m15.subprocess,'run',return_value=response(str(m15.INSTALL).replace('/','\\')+'\\DesktopFriends.exe','DesktopFriends')):
   with self.assertRaises(RuntimeError):m15.stopped()
  with m.patch.object(m15.subprocess,'run',return_value=response('C:\\tools\\Godot.exe','Godot')):
   with self.assertRaises(RuntimeError):m15.stopped()
 def simulate(self,fail):
  with tempfile.TemporaryDirectory(dir=P/'build') as td:
   d=Path(td);inst=d/'v1';inst.mkdir();pack=inst/'DesktopFriends.pck';pack.write_bytes(b'original');candidate=d/'candidate15.pck';candidate.write_bytes(b'candidate');out=d/'output';before=m15.sha(pack);after=m15.sha(candidate);latest=inst/'LATEST-RUNTIME.json';latest.write_text('{"previous":"keep"}')
   audit={'candidate_sha256':after,'resource_sha256':{}};q={}
   result=subprocess.CompletedProcess([],1 if fail else 0,b'PASS',b'')
   with m.patch.multiple(m15,INSTALL=inst,PACK=pack,OUTPUT=out,BEFORE=before),m.patch.object(m15,'preflight',return_value=(audit,q,candidate)),m.patch.object(m15,'stopped'),m.patch.object(m15.subprocess,'run',return_value=result),m.patch.object(sys,'argv',['install','--apply']):
    if fail:
     with self.assertRaises(AssertionError):m15.main()
     self.assertEqual(pack.read_bytes(),b'original');self.assertEqual(json.loads(latest.read_text()),{'previous':'keep'})
    else:
     m15.main();self.assertEqual(pack.read_bytes(),b'candidate');self.assertEqual(json.loads(latest.read_text())['pck_sha256'],after)
   self.assertEqual((out/'DesktopFriends.before.pck').read_bytes(),b'original')
   rollback=(out/'rollback.ps1').read_text(encoding='utf-8-sig');self.assertIn('StartsWith',rollback);self.assertNotIn("-match 'Godot|DesktopFriends|Boksil'",rollback)
 def test_install_record(self):self.simulate(False)
 def test_failed_post_test_rolls_back(self):self.simulate(True)
if __name__=='__main__':unittest.main()
