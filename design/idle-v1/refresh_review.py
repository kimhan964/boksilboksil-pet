"""Refresh previews and accurate hold metadata from the saved verified PNGs."""
from pathlib import Path
import json,sys,numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_idle1 as b
out=b.OUT;allframes={};metas={};species={}
for s in b.IDS:
    path=out/'build'/s/'manifest.json';m=json.loads(path.read_text(encoding='utf-8'))
    for age in ['adult','baby']:
        if s=='rabbit' and age=='adult':
            im=Image.open(out/'sources/rabbit-adult.png').convert('RGBA')
            p=b.Pack(b.INSTALL/'DesktopFriends.pck');v=json.loads(p.get('assets/rabbit-frame-pilot-v9/manifest.json'))['stages']['adult']['sequences']['idle'];p.close()
            metas[s,age]=dict(existing=True,cycle_seconds=4.8,phases=v['phases'])
        else:
            im=Image.open(out/'build'/s/(age+'.png')).convert('RGBA')
            v=m['stages'][age];original=Image.open(out/'sources'/(s+'-'+age+'.png')).convert('RGBA')
            for i,e in enumerate(v['frames']):
                cel=im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
                e['original_hold']=cel.tobytes()==original.tobytes()
            v['original_hold_frames']=[e['index'] for e in v['frames'] if e['original_hold']]
            v['blink_status']='omitted: eye compression produced visible fur-color boundary / highlight residue in enlarged QA'
            v['donor_status']='No same-age donor was approved for face-angle/size match in this pass; donor search not exhaustive'
            metas[s,age]=v
        allframes[s,age]=[im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
    m['omissions'].append('New blink omitted after enlarged visual QA; see qa_rejected/ and qa_omit_blink.json.')
    path.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');species[s]=m
b.write_json(out/'manifest.json',dict(schema='idle-v1-study-1',runtime_modified=False,bank_count=31,frame_count=60,species=b.IDS,stages=species,premultiplied_alpha=True,inverse_warp=True,preview_seconds=7.2,preview_timing='0.4s initial hold, one native-duration cycle per pet, hold original through 7.2s; last/first preview frame identical'))
b.contacts(allframes,metas)
b.previews(allframes,metas)
print('Refreshed contacts and 7.2s preview with seamless outer loop')
