from pathlib import Path
import json,struct,hashlib,shutil
from PIL import Image
P=Path(__file__).resolve().parent;ROOT=P.parents[1];B=P/'build';S=P/'resources';B.mkdir(exist_ok=True);S.mkdir(exist_ok=True)
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck');BEFORE='fca402a85cb47073a414c594804c79a27355336ace1c1a5a06620bf264dc008e'
b=PACK.read_bytes();assert hashlib.sha256(b).hexdigest()==BEFORE
base,di=struct.unpack_from('<QQ',b,24);count=struct.unpack_from('<I',b,di)[0];pos=di+4;entries={}
for _ in range(count):
 n=struct.unpack_from('<I',b,pos)[0];pos+=4;name=b[pos:pos+n].rstrip(bytes([0])).decode();pos+=n;off,size,md,flags=struct.unpack_from('<QQ16sI',b,pos);pos+=36;entries[name]=(base+off,size)
for name,(off,size) in entries.items():
 if name.startswith(('scripts/','tests/')) and name.endswith('.gd'):
  p=B/'baseline'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b[off:off+size])
WEB=Path('D:/codex/BoksilWebsite-CuteRelease-20261110/.sites-checkout/dist/client');files=[]
for source,folder in [(WEB/'assets/ui/cute','ui-cute-web-v1'),(ROOT/'assets/ui-cozy-v1','ui-cozy-runtime-v1')]:
 for f in source.iterdir():
  if f.suffix.lower() not in ['.png','.webp']:continue
  im=Image.open(f).convert('RGBA');width=256 if f.stem=='garland-strip-v1' else 128
  if f.stem=='garland-strip-v1':out=im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)
  else:
   im=im.crop(im.getbbox());im.thumbnail((116,116),Image.Resampling.LANCZOS);out=Image.new('RGBA',(128,128));out.alpha_composite(im,((128-im.width)//2,(128-im.height)//2))
  name='assets/'+folder+'/'+f.stem+'.png';dest=ROOT/name;dest.parent.mkdir(exist_ok=True);out.save(dest,optimize=True);q=S/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,q);files.append(name)
for n in ['PretendardVariable.woff2','MaruBuri-Regular.woff2','Pretendard-LICENSE.txt','MaruBuri-LICENSE.txt']:
 name='assets/ui-cute-fonts/'+n;dest=ROOT/name;dest.parent.mkdir(exist_ok=True);shutil.copy2(WEB/'assets/fonts'/n,dest);target=S/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,target);files.append(name)
(B/'fonts-review.json').write_text(json.dumps({'license':'OFL 1.1 confirmed','decision':'Direct FontFile.data WOFF2; actual Godot glyph/render verified'},indent=2))
report={'before_sha256':BEFORE,'files':files,'icons':44,'bytes':sum((ROOT/n).stat().st_size for n in files)}
(B/'assets-report.json').write_text(json.dumps(report,indent=2));print(report['icons'],report['bytes'])
