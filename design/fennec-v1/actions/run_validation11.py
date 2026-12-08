from pathlib import Path
import subprocess,os,json,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;ROOT=P.parents[2];B=P/'build3';D=B/'deployment11';PACK=D/'DesktopFriends.candidate11.pck'
GODOT='C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
ANIMALS='C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/animal-packs'
env=os.environ.copy();env['APPDATA']=str(B/'isolated-user-data');env['LOCALAPPDATA']=env['APPDATA'];Path(env['APPDATA']).mkdir(exist_ok=True);(B/'frames').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for name,script,marker,gpu in [('actions11',ROOT/'tests/fennec_actions11_test.gd','ACTIONS11_TEST PASS',False),('render',P/'render_actions11.gd','ACTIONS11_RENDER PASS',True),('walk',ROOT/'tests/walk_gait_v1_test.gd','WALK_GAIT_V1 PASS',False)]:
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
 out=Image.new('RGB',(8*320,10*284),'#fff8ed');draw=ImageDraw.Draw(out)
 for row,action in enumerate(['look','sniff','wave','stretch','groom','rub','toy','rest','stumble','sneeze']):
  for age_index,age in enumerate(['adult','baby']):
   for j,rec in enumerate(records[age+'/'+action][33:37]):
    im=Image.open(B/rec['file']).convert('RGBA');x=(age_index*4+j)*320;y=row*284;out.paste(im,(x,y+24),im);draw.text((x+5,y+5),f'{action} {age} cel={rec["index"]}',fill='black');draw.line((x,y+246,x+319,y+246),fill='#789b83')
 out.save(B/'render_all.png')
 report={'status':'PENDING_VISUAL_REVIEW','candidate_sha256':sha(PACK),'tests':results,'gpu':records['metadata'],'source_build_sha256':sha(B/'build-report.json')}
 (B/'validation.json').write_text(json.dumps(report,indent=2))
