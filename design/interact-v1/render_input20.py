from pathlib import Path
import os,subprocess
from run20 import P,INSTALL,G
out=P/'input-renders';out.mkdir(exist_ok=True)
profile=P/'profile/render';profile.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile)
cmd=[G,'--path',str(P),'--main-pack',str(P/'candidate20.pck'),'--rendering-method','gl_compatibility','--audio-driver','Dummy','--script',str(P/'render_input20.gd'),'--quit-after','10000','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(out)]
with (P/'render_input20.log').open('w',encoding='utf-8') as log:
 code=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
t=(P/'render_input20.log').read_text(encoding='utf-8');print('render',code,t[-1000:]);assert code==0 and 'INPUT_PREVIEW20 PASS' in t and 'SCRIPT ERROR' not in t
