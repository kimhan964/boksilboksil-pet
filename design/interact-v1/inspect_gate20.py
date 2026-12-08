from pathlib import Path
from collections import Counter
import json
from run20 import signature
P=Path(__file__).resolve().parent
q=json.loads((P/'validation.json').read_text())
for name in ['furniture_placement_test','pointer_carry_stability_test']:
 b=next(r for r in q['tests'] if r['name']==name and r['baseline']);c=next(r for r in q['tests'] if r['name']==name and not r['baseline'])
 print(name,'removed',Counter(signature(b))-Counter(signature(c)),'added',Counter(signature(c))-Counter(signature(b)))
