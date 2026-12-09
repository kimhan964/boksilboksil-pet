from pathlib import Path
import concurrent.futures,json,hashlib
import validate22 as v
P=Path(__file__).resolve().parent
v.E=P/'evidence23'
def main():
 names=v.run20.prior+v.run20.existing+['smooth18_test','idle19_test','interact20_test','interact20_revision_test','pointer_carry_stability20_test','pointer_timing20_test','request21_test','request21_policy_test']
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  results=list(pool.map(lambda j:v.run(*j),[(n,version) for n in names for version in [22,23]]))
 comparisons=[]
 for n in names:
  a,b=[r for r in results if r['name']==n];equal=all(a[k]==b[k] for k in ['returncode','diagnostics','summaries','passed'])
  files=[v.E/f'{n}-{version}.json' for version in [22,23]];json_equal=None
  if all(f.exists() for f in files):json_equal=json.loads(files[0].read_text(encoding='utf-8'))==json.loads(files[1].read_text(encoding='utf-8'));equal=equal and json_equal
  comparisons.append(dict(name=n,equivalent=equal,json_equal=json_equal))
 report=dict(status='PASS' if all(c['equivalent'] for c in comparisons) else 'FAIL',comparisons=comparisons,tests=results)
 (v.E/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('GATE23',report['status'])
if __name__=='__main__':main()
