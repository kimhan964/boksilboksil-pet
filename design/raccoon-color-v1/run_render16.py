from pathlib import Path
import os,subprocess,sys,json,hashlib
from inspect16 import INSTALL,ROOT,P,B
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
tag=sys.argv[1];folder=B/('render-'+tag);folder.mkdir(exist_ok=True);pack=INSTALL/'DesktopFriends.pck' if tag=='before' else P/'candidate16.pck';packs=INSTALL/'animal-packs' if tag=='before' else B/'animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated'/tag);env['LOCALAPPDATA']=env['APPDATA']
with (B/('render-'+tag+'.log')).open('w',encoding='utf-8') as f:r=subprocess.run([G,'--path',str(ROOT),'--main-pack',str(pack),'--script',str(P/'render16.gd'),'--rendering-method','gl_compatibility','--rendering-driver','opengl3','--','--animal-pack-dir='+str(packs),'--out='+str(folder)],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
t=(B/('render-'+tag+'.log')).read_text(encoding='utf-8');print(t);assert r.returncode==0 and 'SCRIPT ERROR' not in t and 'RENDER16 PASS' in t
(B/('render-'+tag+'-provenance.json')).write_text(json.dumps({'main_sha256':hashlib.sha256(pack.read_bytes()).hexdigest(),'raccoon_sha256':hashlib.sha256((packs/'pet-raccoon.pck').read_bytes()).hexdigest()},indent=2))
