from pathlib import Path
import subprocess,os,json,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build';D=B/'deployment13';PACK=D/'DesktopFriends.candidate13.pck'
GODOT='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
ANIMALS='C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA'];Path(env['APPDATA']).mkdir(exist_ok=True);(B/'frames').mkdir(exist_ok=True);(B/'short_frames').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for name,script,marker,gpu in [('short',ROOT/'tests/fennec_short13_test.gd','SHORT13_TEST PASS',False),('short-render',P/'render_short13.gd','SHORT13_RENDER PASS',True),('outfits',ROOT/'tests/fennec_outfits13_test.gd','OUTFITS13_TEST PASS',False),('render',P/'render_outfits13.gd','OUTFITS13_RENDER PASS',True),('home12',ROOT/'tests/fennec_actions12_test.gd','ACTIONS12_HOME PASS',False),('previous',ROOT/'tests/fennec_actions12_previous_test.gd','ACTIONS12_PREVIOUS_TEST PASS',False),('hold',ROOT/'tests/fennec_actions11_hold_test.gd','ACTIONS11_HOLD_TEST PASS',False),('boundaries',ROOT/'tests/fennec_actions10_boundaries_test.gd','FENNEC_BOUNDARIES_TEST',False),('walk',ROOT/'tests/walk_gait_v1_test.gd','WALK_GAIT_V1 PASS',False)]:
 cmd=[GODOT,'--path',str(ROOT),'--main-pack',str(PACK),'--script',str(script)]
 cmd+=['--rendering-method','gl_compatibility','--rendering-driver','opengl3'] if gpu else ['--headless']
 cmd+=['--','--animal-pack-dir='+ANIMALS,'--render-output='+str(B)]
 try:
  logpath=B/(name+'-test.log')
  with logpath.open('w',encoding='utf-8') as log:r=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=100,creationflags=subprocess.CREATE_NO_WINDOW)
  text=logpath.read_text(encoding='utf-8');ok=r.returncode==0 and marker in text and 'SCRIPT ERROR' not in text and 'Parse Error' not in text
 except subprocess.TimeoutExpired as e:text=str(e);ok=False
 (B/(name+'-test.log')).write_text(text,encoding='utf-8');results.append({'name':name,'passed':ok});print(name,ok,text[-1500:],flush=True)
 if not ok:break
(B/'test-results.json').write_text(json.dumps(results,indent=2))
