"""Install reviewed cels; hold neighboring whole poses over bad optical-flow ghosts."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
DESIGN=ROOT/'design/wardrobe-v3/limb-audit-v2'
STAGE=Path('D:/CodexAssetArchive/boksilboksil/bird-struggle-v2')
# Visual review: these interpolated cels contain a detached/third foot fragment.
# Reuse a complete adjacent cel; never mask or reconstruct individual limbs.
REJECT={
    'owl/vest':[11,12,18,40,41,48],
    'owl/knit':[11,12,18,40,41,48],
    'owl/apron':[11,12,18,40,41,48],
    'penguin/vest':[3,4,54,55,57],
    'penguin/knit':[11,12,18,26,27,40,41,48],
    'penguin/apron':[11,12,18,26,27,40,41,48],
}
for species in ['owl','penguin']:
    folder=ROOT/'assets/wardrobe-motion-v3'/species/'adult'
    backup=DESIGN/f'{species}-manifest-before.json'
    if not backup.exists():shutil.copy2(folder/'manifest.json',backup)
    manifest=json.loads((folder/'manifest.json').read_text())
    for style in ['vest','knit','apron']:
        stage=STAGE/species/style;atlas=Image.open(stage/'struggle.png').convert('RGBA')
        frames=[atlas.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
        # The soft fragment persists on the immediately adjacent flow samples.
        rejected=sorted({(i+d)%60 for i in REJECT[f'{species}/{style}'] for d in [-1,0,1]}-{0,15,30,45})
        approved=[i for i in range(60) if i not in rejected]
        mapping=[i if i in approved else min(approved,key=lambda j:min(abs(j-i),60-abs(j-i))) for i in range(60)]
        result=Image.new('RGBA',(2048,2048));review=Image.new('RGB',(1280,768),'#fff8ed')
        for i,j in enumerate(mapping):
            im=frames[j];box=im.getbbox();assert box and min(box[:2])>0 and max(box[2:])<256
            result.paste(im,(i%8*256,i//8*256));thumb=im.resize((128,128));review.paste(thumb,(i%10*128,i//10*128),thumb)
        target=folder/f'{style}-clean-feet-v2';target.mkdir(exist_ok=True)
        result.save(target/'struggle.png');review.save(stage/'reviewed-60.png')
        manifest['styles'][style]['struggle']={
            'file':f'{target.name}/struggle.png','count':60,'columns':8,'cell_size':256,
            'padding':[0,0],'clipped_frames':0,'source_key_count':8,'held_bad_flow_cels':rejected,
            'revision':'two-feet-v2','sha256':hashlib.sha256(result.tobytes()).hexdigest()}
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Installed owl/penguin three struggle outfits each; rejected flow cels held as whole poses')
