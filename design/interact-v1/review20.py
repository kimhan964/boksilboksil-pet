from pathlib import Path
import json,difflib,hashlib
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=[]
for f in sorted((P/'resources/scripts').glob('*.gd')):
 old=P/'baseline/scripts'/f.name
 d+=difflib.unified_diff(old.read_text(encoding='utf-8-sig').splitlines(True) if old.exists() else [],f.read_text(encoding='utf-8-sig').splitlines(True),fromfile='installed/'+f.name,tofile='candidate/'+f.name)
(P/'runtime.diff').write_text(''.join(d),encoding='utf-8')
(P/'visual-review.json').write_text(json.dumps({'status':'PASS','scope':'static raster QA only; not native mouse or DPI verification','reviewed':['render_interactions_1.png','render_interactions_2.png','render_interactions_3.png','render_interactions_4.png','render_outfits_1.png','render_outfits_2.png','render_outfits_3.png','render_outfits_4.png','preview-review-gif.png','preview-review-webp.png'],'observations':'No obvious doubled silhouette or separated clothing. Existing cel proportions and fitting retained. Preview state sequences are pose fixtures, not live mouse recordings.'},indent=2))
print('review and diff saved')
