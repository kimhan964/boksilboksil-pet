from pathlib import Path
import importlib.util,numpy as np,json,subprocess,sys
from PIL import Image
D=Path('C:/Users/rlagk/Documents/\ubc14\ud0d5\ud654\uba74 \uce5c\uad6c/design/fox-jump-settle-v1');spec=importlib.util.spec_from_file_location('build_settle',D/'build_settle.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);V=D/'validation';V.mkdir(exist_ok=True)
for name in ['adult_original14.png','adult_idle.png']:print(name,'eyes',m.eyes(m.rgba(D/name)).tolist())
for file,ref,size,scale,shift in [('key_a_wide.png','adult_original14.png',(1024,512),2.0,0),('key_b_wrapped.png','adult_idle.png',(1024,1024),3.5,430)]:
 im=m.rgba(D/ref);im=im.crop(m.bbox(im,13));im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS);bg=Image.new('RGB',size,(255,0,255));bg.paste(im,((size[0]-im.width)//2,size[1]-80-im.height),im);a=np.roll(np.array(bg),shift,axis=1);Image.fromarray(a).save(V/file)
for label,inputs in [('one_key',[V/'key_a_wide.png']),('two_keys',[V/'key_a_wide.png',V/'key_b_wrapped.png'])]:
 cmd=[sys.executable,'-B',str(D/'build_settle.py'),*[str(p) for p in inputs],'--out','validation/'+label];p=subprocess.run(cmd,capture_output=True,timeout=90);(V/(label+'.log')).write_bytes(p.stdout+p.stderr);print(label,p.returncode,p.stdout.decode('utf8',errors='replace')[-1200:],p.stderr.decode('utf8',errors='replace')[-1200:],flush=True)
 assert p.returncode in [0,2] and (V/label/'candidate.json').exists()
