from pathlib import Path
import os,subprocess,sys,json,hashlib
from inspect17 import P,B,ROOT,INSTALL
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
tag,script=sys.argv[1:3];before=tag.startswith('before');pack=INSTALL/'DesktopFriends.pck' if before else P/'candidate17.pck';packs=INSTALL/'animal-packs' if before else B/'animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated'/tag);env['LOCALAPPDATA']=env['APPDATA'];args=[G,'--path',str(ROOT),'--main-pack',str(pack),'--script',str(P/script)]
args+=['--rendering-method','gl_compatibility','--rendering-driver','opengl3'] if script.startswith('render') else ['--headless']
args+=['--','--animal-pack-dir='+str(packs),'--out='+str(B/(tag+'.json'))]
with (B/(tag+'.log')).open('w',encoding='utf-8') as log:r=subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240,creationflags=subprocess.CREATE_NO_WINDOW)
t=(B/(tag+'.log')).read_text(encoding='utf-8');print(t[-3000:]);assert r.returncode==0 and 'SCRIPT ERROR' not in t
(B/(tag+'-provenance.json')).write_text(json.dumps({'main_sha256':hashlib.sha256(pack.read_bytes()).hexdigest(),'cat_sha256':hashlib.sha256((packs/'pet-cat.pck').read_bytes()).hexdigest()},indent=2))
