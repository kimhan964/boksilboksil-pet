from pathlib import Path
import subprocess,os,json,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build2';D=B/'deployment10';PACK=D/'DesktopFriends.candidate10.pck'
GODOT='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
ANIMALS='C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA'];Path(env['APPDATA']).mkdir(exist_ok=True);(B/'frames').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for name,script,marker,gpu in [('actions10',ROOT/'tests/fennec_actions10_test.gd','ACTIONS10_TEST PASS',False),('render',P/'render_actions10.gd','ACTIONS10_RENDER PASS',True),('walk',ROOT/'tests/walk_gait_v1_test.gd','WALK_GAIT_V1 PASS',False)]:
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
if all(r['passed'] for r in results) and len(results)==3:
 records=json.loads((B/'render-records.json').read_text(encoding='utf-8'))
 for action in ['carry','struggle','dizzy','scenario']:
  out=Image.new('RGB',(9*320,4*284),'#fff8ed');draw=ImageDraw.Draw(out)
  for row,age in enumerate(['adult','baby']):
   for j,i in enumerate([round(k*(len(records[age+'/'+action])-1)/16) for k in range(17)]):
    rec=records[age+'/'+action][i];im=Image.open(B/rec['file']).convert('RGBA');x=j%9*320;y=(row*2+j//9)*284;out.paste(im,(x,y+24),im);draw.text((x+5,y+5),f'{age} t={rec["t"]:.2f} cel={rec["index"]}',fill='black');draw.line((x,y+246,x+319,y+246),fill='#789b83')
  out.save(B/('render_'+action+'.png'))
 report={'status':'PENDING_VISUAL_REVIEW','candidate_sha256':sha(PACK),'tests':results,'gpu':records['metadata'],'source_build_sha256':sha(B/'build-report.json')}
 (B/'validation.json').write_text(json.dumps(report,indent=2))

if all(r["passed"] for r in results) and len(results)==3:
 subprocess.run([__import__("sys").executable,str(P/"compose_render10.py")],check=True)
