"""Bake reviewed full-body activity edits into staged runtime banks."""
import argparse,json,shutil
from PIL import Image
import bake_wardrobe_v3 as bake
from bake_wardrobe_extras import PAIRS

TRACKS={'rest':[0,1,2,3,4,3,4,3,2,1,0],'tea':[0,1,2,3,2,3,2,4,5,0],'read':[0,1,2,3,4,2,3,4,5,0],'nap':[0,1,2,3,4,3,4,3,4,2,5,0],'groom':[0,1,2,1,3,4,3,5,0],'music':[0,1,2,0,3,4,3,0,1,2,0],'play':[0,1,2,3,4,5,4,0]}

def keys(path,side):
    im=Image.open(path);w,h=im.size
    return [bake.key_generated(im.crop((round(i%4*w/4),round(i//4*h/4),round((i%4+1)*w/4),round((i//4+1)*h/4)))).resize((side,side),Image.Resampling.LANCZOS) for i in range(16)]

def cel(root,spec,index=0):
    side=spec.get('cell_size',256);cols=spec['columns']
    return Image.open(root/spec['file']).convert('RGBA').crop((index%cols*side,index//cols*side,index%cols*side+side,index//cols*side+side))

def build(species,styles):
    bake.WORK=bake.ROOT/f'design/wardrobe-v3/actions/{species}/adult'
    runtime=bake.ROOT/f'assets/wardrobe-motion-v3/{species}/adult'
    bake.DEST=bake.ROOT/f'builds/wardrobe-actions/{species}/adult'
    bake.DEST.mkdir(parents=True,exist_ok=True)
    source=json.loads((bake.WORK/'source-map.json').read_text())
    manifest=json.loads(((bake.DEST/'manifest.json') if (bake.DEST/'manifest.json').exists() else (runtime/'manifest.json')).read_text())
    meta=json.loads((bake.ROOT/f'design/hold-transitions-v1/{species}/adult/poses.json').read_text())
    for style in styles:
        spec=manifest['styles'][style]
        # Retain a stable, complete candidate beside the current runtime.
        for name,entry in spec.items():
            target=bake.DEST/entry['file'];target.parent.mkdir(parents=True,exist_ok=True)
            if (runtime/entry['file']).exists(): shutil.copy2(runtime/entry['file'],target)
        kicks=keys(bake.WORK/f'{style}-struggle-generated.png',256)
        if style=='apron' and species=='rabbit':
            # New small kick artwork uses a tighter camera than the old atlas.
            # One measured whole-sheet registration; never fit individual cels.
            registered=[];scale=203/235
            for im in kicks:
                im=im.resize((round(256*scale),round(256*scale)),Image.Resampling.LANCZOS)
                canvas=Image.new('RGBA',(256,256))
                canvas.alpha_composite(im,(round(128-136.5*scale),round(232-251*scale)))
                registered.append(canvas)
            kicks=registered
        phases=source['struggle_phases']+[60];frames=[]
        for i in range(16):frames+=bake.interpolate(kicks[i],kicks[(i+1)%16],phases[i+1]-phases[i],bake.WORK/'flow'/style/'struggle'/str(i))
        spec['struggle']=bake.pack(frames,style,'struggle')
        spec['struggle']['source_key_count']=16
        # Rebuild all affected bridge endpoints from the new kick drawings.
        idle=cel(runtime,spec['idle']);extras_path=bake.ROOT/f'design/wardrobe-v3/motion/{species}/adult/{style}-extras-generated.png'
        extra=keys(extras_path,256)
        poses={'idle':idle,'carry':extra[0],'dizzy0':extra[1],'dizzy3':extra[4],**{f'kick{i}':kicks[i*4] for i in range(4)}}
        for name,im in poses.items():
            c=meta[name];sx,sy=[200/c['height']*v for v in c['scale']]
            out=Image.new('RGBA',(320,320));im=im.resize((round(256*sx),round(256*sy)),Image.Resampling.LANCZOS)
            out.alpha_composite(im,(32+round(128-c['anchor'][0]*sx),32+round(232-c['anchor'][1]*sy)));poses[name]=out
        for name,(a,b) in PAIRS.items():
            frames=bake.interpolate(poses[a],poses[b],16,bake.WORK/'flow'/style/('hold-'+name),endpoint=True)
            spec['hold-'+name]=bake.pack(frames,style,'hold-'+name)
            spec['hold-'+name].update(first_exact=True,last_exact=True)
        homekeys=sum([keys(bake.WORK/f'{style}-home{i}-generated.png',320) for i in range(3)],[])
        banks={}
        for i,m in enumerate(source['home']):banks.setdefault(m['bank'],[]).append(homekeys[i])
        for bank,poses in banks.items():
            track=TRACKS[bank.removeprefix('home-')];frames=[];phases=[round(i*59/(len(track)-1)) for i in range(len(track))]
            for i in range(len(track)-1):
                frames+=bake.interpolate(poses[track[i]],poses[track[i+1]],phases[i+1]-phases[i],bake.WORK/'flow'/style/bank/str(i))
            frames.append(poses[track[-1]])
            spec[bank]=bake.pack(frames,style,bank)
            spec[bank].update(padding=[0,0],reference_height=200,anchor=[160,276],source_key_count=6,track=track)
            print(species,style,bank,'60 cels staged',flush=True)
    (bake.DEST/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--species',default='rabbit');p.add_argument('--styles',nargs='+',default=['vest','knit','apron']);a=p.parse_args();build(a.species,a.styles)
