from pathlib import Path
import os,subprocess,json,sys
P=Path(__file__).resolve().parent;ROOT=P.parents[2];INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
G='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
for baseline in [True,False]:
 tag='baseline' if baseline else 'candidate';out=P/'zero-renders'/tag;out.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy();env['APPDATA']=str(P/'profile'/('render-'+tag));env['LOCALAPPDATA']=env['APPDATA']
 Path(env['APPDATA']).mkdir(parents=True,exist_ok=True)
 pack=INSTALL/'DesktopFriends.pck' if baseline else P/'candidate21.pck'
 cmd=[G,'--path',str(P),'--main-pack',str(pack),'--rendering-method','gl_compatibility','--audio-driver','Dummy','--script',str(P/'render_zero.gd'),'--quit-after','12000','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(out)]
 with (P/('zero-'+tag+'.log')).open('w',encoding='utf-8') as log:
  proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);code=proc.wait()
 print(tag,code,flush=True)
 txt=(P/('zero-'+tag+'.log')).read_text(encoding='utf-8')
 assert code==0 and 'IDLE19_RENDER PASS' in txt and 'SCRIPT ERROR' not in txt and 'SHADER ERROR' not in txt,txt[-3000:]
