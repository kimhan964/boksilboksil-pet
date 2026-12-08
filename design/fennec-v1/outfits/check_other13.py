from pathlib import Path
import subprocess,os,json,hashlib
from PIL import Image
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';D=B/'deployment13'
GODOT='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
for tag,pack in [('before',D/'DesktopFriends.before.pck'),('candidate',D/'DesktopFriends.candidate13.pck')]:
 out=B/('other-'+tag);out.mkdir(exist_ok=True);env=os.environ.copy();env['APPDATA']=str(out/'isolated');env['LOCALAPPDATA']=env['APPDATA']
 with (out/'render.log').open('w',encoding='utf-8') as log:
  r=subprocess.run([GODOT,'--path',str(ROOT),'--main-pack',str(pack),'--script',str(P/'render_other13.gd'),'--rendering-method','gl_compatibility','--rendering-driver','opengl3','--','--animal-pack-dir=C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/animal-packs','--render-output='+str(out)],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
 text=(out/'render.log').read_text(encoding='utf-8');assert r.returncode==0 and 'OUTFITS13_OTHER PASS' in text and 'SCRIPT ERROR' not in text,text
files=list((B/'other-before').glob('*.png'));assert len(files)==48
for f in files:assert Image.open(f).tobytes()==Image.open(B/'other-candidate'/f.name).tobytes(),f.name
(B/'other-species.json').write_text(json.dumps({'status':'PASS','species':['raccoon','bear'],'images':48,'pixel_exact':True,'candidate_sha256':hashlib.sha256((D/'DesktopFriends.candidate13.pck').read_bytes()).hexdigest()},indent=2))
print('OTHER SPECIES PIXEL EXACT PASS 48')
