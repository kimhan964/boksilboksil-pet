from pathlib import Path
import json
p=Path(__file__).resolve().parent;old=p/'build_adult.py';src=old.read_text();exec(src[:src.index("names=['idle'")])
paths=[KEYS/(n+'.png') for n in ['idle','walk_00','walk_15','jump_1_anticip','jump_2_takeoff','jump_4_land']]+list((KEYS/'regen').glob('*.png'));paths=[x for x in paths if x.stem!='regen_sheet'];reg={};info={}
idle,ii=key(KEYS/'idle.png');base=175/(ii['bbox'][3]-ii['bbox'][1]);target=(ii['eyes'][1][0]-ii['eyes'][0][0])*base
for path in paths:
 im=Image.open(path);print(path.name,im.mode,flush=True);im,r=key(path);eyes=np.array(r['eyes']);sc=target/(eyes[1,0]-eyes[0,0]);rs=im.resize((round(im.width*sc),round(im.height*sc)),Image.Resampling.LANCZOS);b=box(rs);c=Image.new('RGBA',(256,256));c.paste(rs,(round(144-eyes[:,0].mean()*sc),233-(b[3]-1)));reg[path.stem]=c;r.update(scale=sc,registered_bbox=box(c));info[path.stem]=r
exec(src[src.index('def paws(im):'):src.index('ks=[reg[n]')])
for n,c in reg.items():
 r=info[n];r['paws']=paws(c) if n.startswith('walk') else None;a=np.array(c);m=a[:,:,3]>=128;r['height']=box(c)[3]-box(c)[1];r['lower_mask_iou_vs_00']=None
 if n.startswith('walk'):
  ref=np.array(reg['walk_00'])[:,:,3]>=128;ref[:200]=False;mm=m.copy();mm[:200]=False;r['lower_mask_iou_vs_00']=float((ref&mm).sum()/max(1,(ref|mm).sum()))
 c.save(p/(n+'-registered.png'))
(p/'key_comparison.json').write_text(json.dumps(info,indent=2));sheet=Image.new('RGB',(5*256,3*280),'white');d=ImageDraw.Draw(sheet)
for i,(n,c) in enumerate(reg.items()):x=i%5*256;y=i//5*280;sheet.paste(c,(x,y+24),c);d.text((x+5,y+5),n,fill='black')
sheet.save(p/'candidate_keys.png');print(json.dumps({n:{k:v for k,v in r.items() if k in ['mode','roll','paws','height','lower_mask_iou_vs_00']} for n,r in info.items()},indent=2))
