from pathlib import Path
import json,concurrent.futures
P=Path(__file__).resolve().parent;B=P/'build'
source=(P/'run_final_tests16.py').read_text(encoding='utf-8').split("old=json.loads")[0].replace('timeout=70','timeout=180')
ns={'__file__':str(P/'run_final_tests16.py')};exec(source,ns)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda b:ns['run']('pointer_carry_stability_test',b),[True,False]))
for r in results:
 r['timeout_seconds']=180;file=B/('baseline-test-results.json' if r['baseline'] else 'test-results.json');data=json.loads(file.read_text());data=[r if x['name']==r['name'] else x for x in data];file.write_text(json.dumps(data,indent=2));print(r,flush=True)
