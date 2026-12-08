from prepare17 import *
import shutil
sys.path.insert(0,str(ROOT/'tools'));import bake_wardrobe_v3 as bake
src=ast.parse((ROOT/'design/fennec-v1/actions/build_actions11.py').read_text(encoding='utf-8-sig'))
exec(compile(ast.Module(body=[n for n in src.body if isinstance(n,ast.FunctionDef) and n.name in ['digest','ghost','unmatte','interpolate_clean','atlas','strip']],type_ignores=[]),'<RIFE helpers>','exec'))
KEY=B/'keys';OUT=B/'banks';OUT.mkdir(exist_ok=True)
def key(n,i):return Image.open(KEY/(n+'-'+str(i)+'.png')).convert('RGBA')
idle=key('idlejump_1',0)
def build(name,poses,count,loop=False):
 folder=OUT/name;folder.mkdir(exist_ok=True);signature=hashlib.sha256(b''.join(x.tobytes() for x in poses)+str((count,loop)).encode()).hexdigest();stamp=folder/'source.sha256'
 if stamp.exists() and stamp.read_text()==signature:return
 ends=poses+[poses[0]] if loop else poses;marks=np.rint(np.linspace(0,count if loop else count-1,len(ends))).astype(int).tolist();frames=[];records=[]
 for j in range(len(ends)-1):
  print('RIFE17',name,j,flush=True);cc,rr=interpolate_clean(ends[j],ends[j+1],marks[j+1]-marks[j],B/'rife'/name/str(j),name,j);frames+=cc;records+=rr
 if not loop:frames.append(ends[-1]);records.append({'source_index':0,'ghost':ghost(ends[-1])})
 assert len(frames)==count
 for i,im in enumerate(frames):im.save(folder/(str(i)+'.png'))
 review=Image.new('RGB',(256*8,280*((count+7)//8)),'#fff8ee');d=ImageDraw.Draw(review)
 for i,im in enumerate(frames):
  x=i%8*256;y=i//8*280;review.paste(im,(x,y+20),im);d.text((x+3,y+2),str(i),fill='black');d.line((x,y+252,x+255,y+252),fill='#8a9b81')
 review.save(B/('review_'+name+'.png'));(folder/'frames.json').write_text(json.dumps({'marks':marks,'frames':records},indent=2));stamp.write_text(signature)
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'all'
 if mode in ['all','walk']:build('walk',[key('keys_4',i) for i in range(4)],60,True)
 if mode=='walk':sys.exit(0)
 build('idle',[idle,key('idlejump_1',1),idle],16)
 build('jump',[key('idlejump_1',i) for i in range(4)]+[key('idlejump_2',i) for i in range(4)],16)
 for action in ['eat','drink','pet','carry','look','sniff','wave','stretch','groom','rub','toy']:
  poses=[key(action+'_1',i) for i in range(4)]
  if (KEY/(action+'_2-0.png')).exists():poses += [key(action+'_2',i) for i in range(4)]
  build(action,[idle]+poses+[idle],16)
 build('struggle',[key('struggle_'+str(j),i) for j in [1,2] for i in range(4)],60,True)
 for action in ['stumble','sneeze']:build(action,[idle]+[key(action+'_1',i) for i in range(4)]+[idle],60)
 import build_hold_transitions as hold
 poses={'idle':idle,'carry':key('carry_1',1),**{'kick'+str(i):Image.open(OUT/'struggle'/(str(i*15)+'.png')).convert('RGBA') for i in range(4)},'dizzy0':key('stumble_1',1),'dizzy3':key('idlejump_2',3)}
 for name,(a,b) in hold.PAIRS.items():
  bridge=[poses[a],key('struggle_2',3),key('stumble_1',0),poses[b]] if name.startswith('release') else [poses[a],poses[b]]
  build('hold-'+name,bridge,17)
 print('BANKS17 COMPLETE',flush=True)
