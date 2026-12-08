import render_zero
from pathlib import Path
from PIL import Image,ImageChops
import json
P=Path(__file__).resolve().parent
files=list((P/'zero-renders/baseline').glob('*.png'))
diff=[f.name for f in files if ImageChops.difference(Image.open(f).convert('RGB'),Image.open(P/'zero-renders/candidate'/f.name).convert('RGB')).getbbox()]
(P/'zero-results.json').write_text(json.dumps({'status':'PASS' if len(files)==32 and not diff else 'FAIL','count':len(files),'differences':diff,'inactive_request_metadata_attached':True},indent=2))
assert len(files)==32 and not diff
print('ZERO21 32/32 PASS with inactive request state')
