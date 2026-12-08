from inspect16 import P,B,ROOT
import os,subprocess
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
env=os.environ.copy();env['APPDATA']=str(B/'isolated/color-test');env['LOCALAPPDATA']=env['APPDATA']
for script in [P/'color16_test.gd',ROOT/'design/fennec-v1/walk5/speed15/speed15_test.gd']:
 r=subprocess.run([G,'--headless','--path',str(ROOT),'--main-pack',str(P/'candidate16.pck'),'--script',str(script),'--','--animal-pack-dir='+str(B/'animal-packs')],env=env,capture_output=True,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
 t=(r.stdout+r.stderr).decode('utf-8','replace');(B/(script.stem+'.log')).write_text(t,encoding='utf-8');print(t);assert r.returncode==0 and 'SCRIPT ERROR' not in t and 'PASS' in t
