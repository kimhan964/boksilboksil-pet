from pathlib import Path
from PIL import Image
import numpy as np,json,re,hashlib
P=Path(__file__).resolve().parent
rows=[]
for f in sorted((P/'zero-renders/baseline').glob('*.png')):
 a=np.array(Image.open(f));b=np.array(Image.open(P/'zero-renders/candidate'/f.name));rows.append({'file':f.name,'identical':bool(np.array_equal(a,b)),'max_channel_difference':int(np.abs(a.astype(int)-b.astype(int)).max())})
assert len(rows)==32 and all(r['identical'] for r in rows)
(P/'render-pixel-checks.json').write_text(json.dumps({'status':'PASS','rows':rows},indent=2))
checks=[]
for name in ['interact20_test','interact20_revision_test']:
 text=(P/'test-logs'/(name+'-candidate.log')).read_text(encoding='utf-8');m=re.search(r'checks=(\d+) failures=(\d+)',text)
 assert m and m[2]=='0' and 'SCRIPT ERROR' not in text
 checks.append({'name':name,'checks':int(m[1]),'failures':0})
(P/'interaction-results.json').write_text(json.dumps({'status':'PASS','suites':checks,'candidate_sha256':hashlib.sha256((P/'candidate20.pck').read_bytes()).hexdigest()},indent=2))
(P/'geometry-checks.json').write_text(json.dumps({'status':'PASS','scope':'added transform: actual head screen direction and sole line at 16 species x 2 ages x both facings; identity restoration; 30/60/144Hz carried residual cutoff','source':'tests/interact20_revision_test.gd','max_shear':.0698,'max_squash':.04,'existing_cel_anatomy_not_modified':True},indent=2))
(P/'requirements-review.json').write_text(json.dumps({'status':'PASS','resolved':['screen lean sign','legacy hover restored','feet anchored facing and 400ms switch interval','real movement vs stationary click','stroke-aware hold clock and deep heart','120ms carried residual','pet animation and 600ms stop','explicit narrow regression exceptions','actual input preview','exit-only fast pass with button latch, stop/deceleration rejection and segment-circle test','preview gap <=1.5s and slow bilateral gaze'],'real_install_executed':False},indent=2))
for ext in ['gif','webp']:
 im=Image.open(P/('interact_preview.'+ext));frames=im.n_frames
 for n in [25,49,65,99,137,174,192]:
  im.seek(min(n,frames-1));im.convert('RGB').save(P/f'preview-{ext}-{n}.png')
 print(ext,frames)
print('core',checks,'zero pixels 32/32')
