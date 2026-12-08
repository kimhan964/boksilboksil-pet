from inspect17 import INSTALL,P,B
import shutil
p=B/'animal-packs';p.mkdir(exist_ok=True)
for f in (INSTALL/'animal-packs').glob('*.pck'):
 dst=p/f.name
 if f.name=='pet-cat.pck':shutil.copy2(P/f.name,dst)
 elif not dst.exists():shutil.copy2(f,dst)
print('PACK COPIES READY')
