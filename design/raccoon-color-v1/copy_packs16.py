from pathlib import Path
import shutil
from inspect16 import INSTALL,B
p=B/'animal-packs';p.mkdir(exist_ok=True)
for f in (INSTALL/'animal-packs').glob('*.pck'):
 if f.name!='pet-raccoon.pck':shutil.copy2(f,p/f.name)
print('PACK COPIES READY')
