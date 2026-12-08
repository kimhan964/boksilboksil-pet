from pathlib import Path
import os,subprocess,sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];B=P/'build';G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe';INSTALL=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview')
for tag,pack in [('before',INSTALL/'DesktopFriends.pck'),('after',P/'candidate14.pck')]:
 if len(sys.argv)>1 and tag!=sys.argv[1]:continue
 out=B/tag;out.mkdir(exist_ok=True);env=os.environ.copy();env['APPDATA']=str(out/'isolated');env['LOCALAPPDATA']=env['APPDATA']
 with (out/'render.log').open('w',encoding='utf-8') as log:r=subprocess.run([G,'--path',str(ROOT),'--main-pack',str(pack),'--script',str(P/'render_ui14.gd'),'--rendering-method','gl_compatibility','--rendering-driver','opengl3','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--render-output='+str(out)],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
 text=(out/'render.log').read_text(encoding='utf-8');print(tag,r.returncode,text[-3000:],flush=True)
 assert r.returncode==0 and 'UI14_RENDER PASS' in text and 'SCRIPT ERROR' not in text
