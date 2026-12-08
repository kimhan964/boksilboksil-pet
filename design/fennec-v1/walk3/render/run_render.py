from pathlib import Path
import subprocess,os,json,hashlib,sys
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
PACK=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck')
ANIMAL_PACKS=PACK.parent/'animal-packs'
if '--pack' in sys.argv:PACK=Path(sys.argv[sys.argv.index('--pack')+1]).resolve()
env=os.environ.copy();env['APPDATA']=str(OUT/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA'];Path(env['APPDATA']).mkdir(exist_ok=True)
command=['C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe','--path',str(ROOT),'--main-pack',str(PACK),'--rendering-method','gl_compatibility','--rendering-driver','opengl3','--resolution','320x224','--script',str(OUT/'render_walk.gd'),'--','--animal-pack-dir='+str(ANIMAL_PACKS),'--render-output='+str(OUT)]
digest=hashlib.sha256(PACK.read_bytes()).hexdigest()
with (OUT/'render.log').open('w',encoding='utf-8') as log:
 result=subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
text=(OUT/'render.log').read_text(encoding='utf-8')
assert result.returncode==0 and 'RENDER_WALK PASS' in text and 'SCRIPT ERROR' not in text,text[-5000:]
assert hashlib.sha256(PACK.read_bytes()).hexdigest()==digest
(OUT/'provenance.json').write_text(json.dumps(dict(pack=str(PACK),pack_kind='candidate' if '--pack' in sys.argv else 'installed',sha256=digest,command=command,appdata=env['APPDATA'],headless=False,pack_unchanged=True),ensure_ascii=False,indent=2),encoding='utf-8')
print(text)
