from run20 import P,G,INSTALL
import subprocess,os
out=P/'request-renders';out.mkdir(exist_ok=True)
profile=P/'profile/render21';profile.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env['APPDATA']=str(profile);env['LOCALAPPDATA']=str(profile)
cmd=[G,'--path',str(P),'--main-pack',str(P/'candidate21.pck'),'--rendering-method','gl_compatibility','--audio-driver','Dummy','--script',str(P/'render_requests21.gd'),'--quit-after','15000','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(out)]
with (P/'render_requests21.log').open('w',encoding='utf-8') as log:code=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
t=(P/'render_requests21.log').read_text(encoding='utf-8');print(code,t[-1400:]);assert code==0 and 'REQUEST_PREVIEW PASS' in t and 'SCRIPT ERROR' not in t
