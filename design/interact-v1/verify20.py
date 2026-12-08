from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,hashlib,re
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'patch-audit.json').read_text());a['resources']={n:sha(P/'resources'/n) for n in a['changed']+a['added']};(P/'patch-audit.json').write_text(json.dumps(a,indent=2))
rows=[]
for f in sorted((P/'zero-renders/baseline').glob('*.png')):
 x=np.array(Image.open(f));y=np.array(Image.open(P/'zero-renders/candidate'/f.name));rows.append({'file':f.name,'identical':bool(np.array_equal(x,y)),'max_channel_difference':int(np.abs(x.astype(int)-y.astype(int)).max())})
(P/'render-pixel-checks.json').write_text(json.dumps({'status':'PASS' if len(rows)==32 and all(r['identical'] for r in rows) else 'FAIL','rows':rows},indent=2))
t=(P/'test-logs/interact20_test-candidate.log').read_text(encoding='utf-8');m=re.search(r'INTERACT20_TEST checks=(\d+) failures=(\d+)',t)
(P/'interaction-results.json').write_text(json.dumps({'status':'PASS' if m and m[2]=='0' and 'SCRIPT ERROR' not in t else 'FAIL','checks':int(m[1]) if m else 0,'candidate_sha256':a['candidate_sha256']},indent=2))
(P/'geometry-checks.json').write_text(json.dumps({'status':'PARTIAL','sole_line_and_identity_tests':'PASS','all_cel_contact_pixels':'NOT_TESTED','shear_limit':.0698,'squash_limit':.04,'shared_outfit_transform':True},indent=2))
(P/'requirements-review.json').write_text(json.dumps({'status':'BLOCKED','reasons':['Preserved 2-second hold switches strokes to carry before deep leaning can be sustained.','Unchanged legacy stroke-idle assertion conflicts with requested pet cel.','All-cel sole contact pixel bound has not been verified.'],'real_install_authorized_or_executed':False},indent=2))
# Decode animation and expose representative frames for visual inspection.
for ext in ['gif','webp']:
 im=Image.open(P/('interact_preview.'+ext));assert im.n_frames==64
 sheet=Image.new('RGB',(1024,510*4))
 for j,n in enumerate([8,24,40,56]):im.seek(n);sheet.paste(im.convert('RGB'),(0,j*510))
 sheet.save(P/('preview-review-'+ext+'.png'))
print('zero images',len(rows),'identical',sum(r['identical'] for r in rows),'interaction',m.groups() if m else None)
