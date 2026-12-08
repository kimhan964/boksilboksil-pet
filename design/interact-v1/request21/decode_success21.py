from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parent
targets={'pet':3666,'more':8500,'hug':14916,'five':20666,'watch':27750,'peace':32500}
result={}
for ext in ['gif','webp']:
 im=Image.open(P/f'request_preview.{ext}');elapsed=0;saved=set()
 for n in range(im.n_frames):
  im.seek(n);frame=im.convert('RGB');duration=im.info.get('duration',83)
  if n in [240,246]:frame.save(P/f'final-{ext}-frame{n}.png')
  for label,at in targets.items():
   if elapsed<=at<elapsed+duration and label not in saved:frame.save(P/f'final-{ext}-{label}.png');saved.add(label)
  elapsed+=duration
 assert len(saved)==6 and abs(elapsed-36000)<200
 result[ext]={'frames':im.n_frames,'duration_ms':elapsed,'success_scenes':sorted(saved)}
(P/'decoded-preview.json').write_text(json.dumps(result,indent=2));print(result)
