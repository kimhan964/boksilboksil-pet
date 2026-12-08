from pathlib import Path
import os,subprocess,sys,json,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build';INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview')
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
tag=sys.argv[1];script=sys.argv[2];pack=P/'candidate15.pck' if tag!='before' else INSTALL/'DesktopFriends.pck'
env=os.environ.copy();env['APPDATA']=str(B/'isolated'/tag);env['LOCALAPPDATA']=env['APPDATA']
args=[G,'--path',str(ROOT),'--main-pack',str(pack),'--script',str(P/script)]
args+=['--headless'] if not script.startswith('render') else ['--rendering-method','gl_compatibility','--rendering-driver','opengl3']
args+=['--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(B/(tag+'.json'))]
pack_sha=hashlib.sha256(pack.read_bytes()).hexdigest()
with (B/(tag+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=150,creationflags=subprocess.CREATE_NO_WINDOW)
txt=(B/(tag+'.log')).read_text(encoding='utf-8');print(txt[-3000:]);assert r.returncode==0 and 'SCRIPT ERROR' not in txt

assert hashlib.sha256(pack.read_bytes()).hexdigest()==pack_sha
(B/(tag+'-provenance.json')).write_text(json.dumps({'pack_sha256':pack_sha,'script_sha256':hashlib.sha256((P/script).read_bytes()).hexdigest(),'script':script,'returncode':r.returncode},indent=2))
