"""Read-only PNG audit for the 96 generated furniture assets; does not edit art."""
import hashlib
import json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
jobs = json.loads((root / 'design/signature-furniture-v1/mbti-jobs.json').read_text(encoding='utf-8-sig'))
rows, errors, digests = [], [], {}
for job in jobs:
    path = root / 'assets/furniture-signature-v1' / (job['id'] + '.png')
    try:
        with Image.open(path) as source:
            source.load()
            assert source.mode == 'RGBA', 'missing RGBA'
            alpha = source.getchannel('A')
            bounds = alpha.getbbox()
            solid = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
            assert bounds and solid, 'empty image'
            low, high = alpha.getextrema()
            assert low == 0 and high >= 250, 'missing transparent/near-opaque pixels'
            w, h = source.size
            assert solid[0] > 0 and solid[1] > 0 and solid[2] < w and solid[3] < h, 'solid silhouette touches canvas edge'
            digest = hashlib.sha256(source.tobytes()).hexdigest()
            assert digest not in digests, 'identical to ' + digests.get(digest, '')
            digests[digest] = job['id']
            rows.append(dict(id=job['id'], size=[w, h], alpha_bounds=bounds, solid_bounds=solid, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    except Exception as error:
        errors.append(dict(id=job['id'], error=str(error)))
report = dict(count=len(rows), expected=len(jobs), errors=errors, images=rows)
out = root / 'builds/signature-furniture-review/art-audit.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(dict(count=len(rows), expected=len(jobs), errors=errors)))
raise SystemExit(bool(errors))
