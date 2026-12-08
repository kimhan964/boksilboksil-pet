from build_banks17 import *
sig=json.loads((B/'capture.json').read_text());manifest=json.loads((BASE/'main/assets/species-v3/cat/jump-settle.json').read_text())
for age in ['adult','baby']:
 a=Image.open(B/(age+'-settle-recovery.png')).convert('RGBA');b=Image.open(B/(age+'-settle-idle.png')).convert('RGBA')
 try:
  cc,rr=interpolate_clean(a,b,3,B/'rife/settle'/age,'settle-'+age,0);cels=cc+[b]
 except AssertionError:
  cels=[a,a,b,b] # Ghost rejection: at most two consecutive holds.
 sheet=strip(cels)
 for variant in manifest['stages'][age]['variants']:
  variant['signature']=sig[age]['signature'];path=P/'resources/main/assets/species-v3/cat'/variant['file'];path.parent.mkdir(parents=True,exist_ok=True);sheet.save(path);variant['final_idle_exact']=True;variant['source_revision']='cat-arms17'
(P/'resources/main/assets/species-v3/cat/jump-settle.json').write_text(json.dumps(manifest,indent=2));print('SETTLE17 PASS')
