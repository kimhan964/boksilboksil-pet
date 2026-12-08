"""Read-only contact sheets of current runtime cels and bank inventory."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('D:/CodexAssetArchive/boksilboksil/wardrobe-audit-20261009')
OUT.mkdir(parents=True,exist_ok=True)
species=['rabbit','otter','squirrel','hedgehog','raccoon','fox','bear','owl','cat','puppy','hamster','panda','red_panda','lamb','koala','penguin']
rows=[]
for group in range(4):
    sheet=Image.new('RGB',(1440,880),'#fff8ef'); draw=ImageDraw.Draw(sheet)
    for row,name in enumerate(species[group*4:group*4+4]):
        root=ROOT/f'assets/wardrobe-motion-v3/{name}/adult'
        manifest=json.loads((root/'manifest.json').read_text())
        draw.text((4,row*220+2),name,fill='#45372e')
        for s,style in enumerate(['vest','knit','apron']):
            banks=manifest['styles'][style]
            rows.append({'species':name,'style':style,'banks':list(banks)})
            for col,(bank,index) in enumerate([('walk',0),('walk',20),('struggle',30)]):
                spec=banks[bank]; side=spec['cell_size']; cols=spec['columns']
                atlas=Image.open(root/spec['file']).convert('RGBA')
                cel=atlas.crop((index%cols*side,index//cols*side,index%cols*side+side,index//cols*side+side))
                cel.thumbnail((156,182))
                x=s*480+col*160;y=row*220+25
                sheet.paste(cel,(x,y),cel)
                draw.text((x+3,row*220+205),f'{style} {bank}:{index}',fill='#45372e')
    sheet.save(OUT/f'group-{group}.png')
(OUT/'inventory.json').write_text(json.dumps(rows,indent=2))
print(OUT)
