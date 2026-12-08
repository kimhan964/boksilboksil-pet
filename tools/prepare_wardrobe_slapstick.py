"""Extract whole pose references, preserving the existing floor registration."""
import json
from PIL import Image
from bake_wardrobe_v3 import ROOT,matte
species='hedgehog'
root=ROOT/f'assets/slapstick-varco-v1/{species}'
out=ROOT/f'design/wardrobe-v3/actions/{species}/adult'
phases=[0,8,16,25,34,43,52,59]
sheet=Image.new('RGB',(2048,2048),(255,0,255))
for action,kind in enumerate(['stumble','sneeze']):
    atlas=Image.open(root/f'adult-{kind}.png').convert('RGBA')
    for k,frame in enumerate(phases):
        cel=atlas.crop((frame%8*256,frame//8*256,frame%8*256+256,frame//8*256+256))
        index=action*8+k
        sheet.paste(matte(cel).resize((512,512)),(index%4*512,index//4*512))
sheet.save(out/'slapstick-source.png')
(out/'slapstick-source.json').write_text(json.dumps({'phases':phases,'kinds':['stumble','sneeze'],'metadata':json.loads((root/'adult.json').read_text())},indent=2))
