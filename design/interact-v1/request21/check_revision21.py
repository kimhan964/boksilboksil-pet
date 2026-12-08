from run20 import run,P
import json
r=run('request21_test');assert r['passed']
q=json.loads((P/'request-results.json').read_text());q['tests']=[r if x['name']==r['name'] else x for x in q['tests']]
(P/'request-results.json').write_text(json.dumps(q,indent=2))
