"""Run after initial validation/extras exit; retain failed first-attempt evidence."""
from pathlib import Path
import shutil,json
import build22,validate22 as v
P=v.P;E=v.E;F=E/'final'
assert (E/'benchmark.json').exists() and (E/'validation.json').exists()
assert not F.exists()
F.mkdir()
for name in ['candidate22.pck','candidate22.pck.optimize22-journal.json']:
    src=(P/name).resolve();dst=(E/('attempt1-'+name)).resolve()
    assert src.is_relative_to(P) and dst.is_relative_to(P) and not dst.exists()
    shutil.move(src,dst)
shutil.copy2(E/'patch-audit.json',E/'attempt1-patch-audit.json')
build22.main()
shutil.copy2(E/'patch-audit.json',F/'patch-audit.json')
# Baseline21 was freshly run in this same session; source/pack are unchanged.
for f in E.glob('*-21.*'):
    if f.is_file():shutil.copy2(f,F/f.name)
shutil.copytree(E/'zero-21',F/'zero-21')
v.E=F
v.main(reuse21=E/'validation.json')
import extras22 as extra
extra.main()
assert json.loads((F/'validation.json').read_text())['status']=='PASS'
assert json.loads((F/'equivalence.json').read_text())['status']=='PASS'
print('FINAL22 PASS',flush=True)
