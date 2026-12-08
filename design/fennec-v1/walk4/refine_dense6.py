"""Repeat local whole-image RIFE refinement of the screened transition intervals."""
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent;W=P/'build'
ns={'__file__':str(P/'build_walk6.py')};exec((P/'build_walk6.py').read_text(encoding='utf-8').split('sheet=Image.open(P/')[0],ns)
for k,lo,hi in [(0,22,45),(1,26,42),(2,25,42),(3,15,32)]:
 def source(j):return ns['unmatte_v14'](Image.open(W/'rife'/str(k)/'out'/f'{j+1:08d}.png'))
 folder=W/'refine'/f'{k}_{lo}_{hi}';ns['bake'].interpolate(source(lo),source(hi),hi-lo,folder)
 dest=W/'refined'/str(k);dest.mkdir(parents=True,exist_ok=True)
 for j in range(lo+1,hi):ns['unmatte_v14'](Image.open(folder/'out'/f'{j-lo+1:08d}.png')).save(dest/f'{j:02d}.png')
