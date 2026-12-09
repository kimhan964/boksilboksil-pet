from pathlib import Path
import os,subprocess,json
from PIL import Image,ImageOps
from run20 import G,INSTALL
P=Path(__file__).resolve().parent
out=P/'dance-renders';out.mkdir(exist_ok=True)
profile=P/'evidence23/profiles/render';profile.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env.update(APPDATA=str(profile),LOCALAPPDATA=str(profile))
cmd=[G,'--path',str(P),'--main-pack',str(P/'candidate23.pck'),'--rendering-method','gl_compatibility','--audio-driver','Dummy','--script',str(P/'render_dance23.gd'),'--quit-after','15000','--','--animal-pack-dir='+str(INSTALL/'animal-packs'),'--out='+str(out)]
with (P/'evidence23/render.log').open('w',encoding='utf-8') as log:code=subprocess.Popen(cmd,cwd=P,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
t=(P/'evidence23/render.log').read_text(encoding='utf-8');print(code,t[-2000:]);assert code==0 and 'DANCE23_PREVIEW PASS' in t and 'SCRIPT ERROR' not in t
frames=[Image.open(p).convert('RGB') for p in sorted(out.glob('dance-*.png'))]
frames[0].save(P/'dance23_preview.webp',save_all=True,append_images=frames[1:],duration=[63,62]*64,loop=0,quality=85,method=5)
palette=frames[16].quantize(colors=256)
gif=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
gif[0].save(P/'dance23_preview.gif',save_all=True,append_images=gif[1:],duration=[60,60,60,70]*32,loop=0,optimize=True,disposal=1)
assert (P/'dance23_preview.gif').stat().st_size<=30*1024*1024
contact=Image.new('RGB',(2560,1648),'#faf8f3')
for i,n in enumerate([16,44,80,108]):contact.paste(frames[n],((i%2)*1280,(i//2)*824))
contact.save(P/'dance23_contact.png')
report={name:(P/name).stat().st_size for name in ['dance23_preview.gif','dance23_preview.webp','dance23_contact.png']}
decoded={}
for name in ['dance23_preview.gif','dance23_preview.webp']:
 with Image.open(P/name) as im:
  total=0
  for n in range(im.n_frames):im.seek(n);im.load();total+=im.info.get('duration',0)
  assert im.n_frames>=110 and total==8000,(name,im.n_frames,total)
  decoded[name]=dict(frames=im.n_frames,duration_ms=total)
  im.seek(80);im.convert('RGB').save(P/('decoded-'+name.rsplit('.',1)[1]+'.png'))
(P/'evidence23/preview.json').write_text(json.dumps(dict(status='PASS',rendered_frames=128,pets=32,sizes=report,decoded=decoded),indent=2),encoding='utf-8');print(report)
