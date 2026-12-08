from run20 import P,G,INSTALL
import subprocess,os
profile=P/'profile/menu';profile.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile)
cmd=[G,'--path',str(P),'--main-pack',str(P/'candidate21.pck'),'--rendering-method','gl_compatibility','--audio-driver','Dummy','--script',str(P/'render_menu21.gd'),'--quit-after','100','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(P/'request_menu.png')]
with (P/'menu.log').open('w',encoding='utf-8') as log:code=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
print(code,(P/'menu.log').read_text(encoding='utf-8')[-1600:])
