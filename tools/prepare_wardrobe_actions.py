"""Stage complete character poses, never separate limbs, for outfit edits."""
import json
from pathlib import Path
from PIL import Image
from bake_wardrobe_v3 import ROOT, matte

def prepare(species='rabbit'):
    dest=ROOT/f'design/wardrobe-v3/actions/{species}/adult'
    dest.mkdir(parents=True,exist_ok=True)
    home=json.loads((ROOT/f'assets/home-v2/{species}/manifest.json').read_text())['stages']['adult']
    poses=[]; mapping=[]
    for kind, seq in home['sequences'].items():
        spec=home.get('overrides',{}).get(kind,home)
        atlas=Image.open(ROOT/f'assets/home-v2/{species}'/spec['file']).convert('RGBA')
        for i,p in enumerate(seq):
            x,y,w,h=p['rect']; im=atlas.crop((x,y,x+w,y+h)); scale=200/spec['reference_height']
            im=im.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
            canvas=Image.new('RGBA',(320,320))
            canvas.alpha_composite(im,(round(160-p['anchor'][0]*scale),round(276-p['anchor'][1]*scale)))
            poses.append(canvas); mapping.append({'bank':'home-'+kind,'index':i})
    for group in range(3):
        sheet=Image.new('RGB',(2048,2048),(255,0,255))
        for cell in range(16):
            index=min(group*16+cell,len(poses)-1)
            sheet.paste(matte(poses[index]).resize((512,512)),(cell%4*512,cell//4*512))
        sheet.save(dest/f'home{group}-source.png')
    original=Image.open(ROOT/f'assets/struggle-v1/{species}/adult.png').convert('RGBA')
    phases=[0,4,8,11,15,19,22,26,30,34,38,41,45,49,52,56]
    sheet=Image.new('RGB',(2048,2048),(255,0,255))
    for cell,i in enumerate(phases):
        im=original.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
        sheet.paste(matte(im).resize((512,512)),(cell%4*512,cell//4*512))
    sheet.save(dest/'struggle-source.png')
    wardrobe=json.loads((ROOT/f'assets/wardrobe-motion-v3/{species}/adult/manifest.json').read_text())
    for style in wardrobe['styles']:
        spec=wardrobe['styles'][style]['walk'];im=Image.open(ROOT/f'assets/wardrobe-motion-v3/{species}/adult'/spec['file']).crop((0,0,256,256))
        matte(im).resize((768,768)).save(dest/f'{style}-reference.png')
    (dest/'source-map.json').write_text(json.dumps({'species':species,'home':mapping,'home_reference_height':200,'home_anchor':[160,276],'struggle_phases':phases},indent=2))
    print(dest)
if __name__=='__main__':prepare()
