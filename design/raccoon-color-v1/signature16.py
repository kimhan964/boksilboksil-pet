from inspect16 import ROOT,P,B
import subprocess,os
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe';env=os.environ.copy();env['APPDATA']=str(B/'isolated/signature');env['LOCALAPPDATA']=env['APPDATA']
r=subprocess.run([G,'--headless','--path',str(ROOT),'--main-pack',str(P/'candidate16.pck'),'--script',str(P/'signature16.gd'),'--','--animal-pack-dir='+str(B/'animal-packs'),'--out='+str(B/'signatures.json')],env=env,capture_output=True,timeout=80,creationflags=subprocess.CREATE_NO_WINDOW);(B/'signatures.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
