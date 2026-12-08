"""Install only puppy locomotion, leaving all other action banks and saves intact."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
stage=Path('D:/CodexAssetArchive/boksilboksil/puppy-grounded-walk-v1')
design=ROOT/'design/puppy-grounded-walk-v1'
runtime=ROOT/'assets/walk-v14/puppy'
clothes=ROOT/'assets/wardrobe-motion-v3/puppy/adult'
for folder,name in [(runtime,'base'),(clothes,'wardrobe')]:
    backup=design/f'{name}-manifest-before.json'
    if not backup.exists(): shutil.copy2(folder/'manifest.json',backup)
base=json.loads((runtime/'manifest.json').read_text())
wardrobe=json.loads((clothes/'manifest.json').read_text())
for label in ['adult','baby','vest','knit','apron']:
    spec=json.loads((stage/label/'spec.json').read_text())
    assert spec['count']==60 and spec['source_key_count']==8
    atlas=Image.open(stage/label/'walk.png')
    for i in range(60):
        cel=atlas.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
        box=cel.getbbox()
        assert box and min(box[:2])>0 and max(box[2:])<256
    if label in ['adult','baby']:
        shutil.copy2(stage/label/'walk.png',runtime/spec['file'])
        base['stages'][label]=spec
    else:
        target=clothes/f'{label}-grounded-v1';target.mkdir(exist_ok=True)
        shutil.copy2(stage/label/'walk.png',target/'walk.png')
        wardrobe['styles'][label]['walk']={
            'file':f'{target.name}/walk.png','count':60,'columns':8,
            'cell_size':256,'padding':[0,0],'clipped_frames':0,
            'sha256':hashlib.sha256(atlas.tobytes()).hexdigest()}
(runtime/'manifest.json').write_text(json.dumps(base,indent=2)+'\n')
(clothes/'manifest.json').write_text(json.dumps(wardrobe,indent=2)+'\n')
print('Installed puppy: adult + baby + three adult outfits, 60 frames each')
