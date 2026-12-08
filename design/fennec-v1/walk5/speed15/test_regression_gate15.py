from pathlib import Path
import tempfile,unittest
from regression_gate15 import evaluate
class GateTests(unittest.TestCase):
 def check_case(self,new_name=None,extra='',timeout=False,old_timeout=False,baseline_passed=False):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'old.log').write_text('ERROR: same reason\n');(p/'new.log').write_text('ERROR: same reason\n'+extra)
   base={'name':'home_progression_test','passed':baseline_passed,'log':'old.log','returncode':1,'timed_out':old_timeout}
   new={'name':new_name or base['name'],'passed':False,'log':'new.log','returncode':1,'timed_out':timeout}
   return evaluate([new],[base],p)
 def test_identical_failure_allowed(self):self.assertEqual(len(self.check_case()['accepted']),1)
 def test_changed_diagnostic_rejected(self):self.assertTrue(self.check_case(extra='SCRIPT ERROR: new defect')['new_failures'])
 def test_extra_duplicate_failure_rejected(self):self.assertTrue(self.check_case(extra="ERROR: same reason\n")["new_failures"])
 def test_unapproved_name_rejected(self):self.assertTrue(self.check_case(new_name='new_test')['new_failures'])
 def test_previously_passing_rejected(self):self.assertTrue(self.check_case(baseline_passed=True)['new_failures'])
 def test_new_timeout_rejected(self):self.assertTrue(self.check_case(timeout=True)['new_failures'])
if __name__=='__main__':unittest.main()
