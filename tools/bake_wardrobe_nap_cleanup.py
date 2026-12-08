"""Replace only the visibly rejected sleep inbetweens using 16 clean full poses."""
import json,shutil
import bake_wardrobe_v3 as bake
from bake_wardrobe_actions import keys
bake.WORK=bake.ROOT/'design/wardrobe-v3/actions/rabbit/adult'
bake.DEST=bake.ROOT/'builds/wardrobe-actions/rabbit/adult'
runtime=bake.ROOT/'assets/wardrobe-motion-v3/rabbit/adult'
manifest=json.loads((bake.DEST/'manifest.json').read_text())
phases=[0,4,7,8,9,11,15,23,30,37,45,49,50,51,53,59]
for style in ['vest','knit','apron']:
    poses=keys(bake.WORK/f'{style}-nap-dense-generated.png',320);frames=[]
    for i in range(15):frames+=bake.interpolate(poses[i],poses[i+1],phases[i+1]-phases[i],bake.WORK/'nap-clean-flow'/style/str(i))
    frames.append(poses[-1]);spec=bake.pack(frames,style,'home-nap')
    spec.update(padding=[0,0],reference_height=200,anchor=[160,276],source_key_count=16,key_phases=phases)
    manifest['styles'][style]['home-nap']=spec
    shutil.copy2(bake.DEST/spec['file'],runtime/spec['file'])
    print(style,'sleep cleaned: 16 full poses / 60 playback cels',flush=True)
for directory in [bake.DEST,runtime]:(directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
