from pathlib import Path
import subprocess,sys,json
D=Path('C:/Users/rlagk/Documents/\ubc14\ud0d5\ud654\uba74 \uce5c\uad6c/design/fox-jump-settle-v1');O=D/'model_evaluation';O.mkdir(exist_ok=True);cases=[(f'A{i}_B{j}',[f'keyA_{i}.png',f'keyB_{j}.png']) for i in range(2) for j in range(2)]+[(f'{kind}{i}_only',[f'key{kind}_{i}.png']) for kind in ['A','B'] for i in range(2)];results=[]
for name,files in cases:
 cmd=[sys.executable,'-B',str(D/'build_settle.py'),*[str(D/'varco'/f) for f in files],'--out',str(O/name)];p=subprocess.run(cmd,capture_output=True,timeout=120);(O/(name+'.log')).write_bytes(p.stdout+p.stderr);results.append({'case':name,'inputs':files,'exit_code':p.returncode});print(name,p.returncode,(p.stdout+p.stderr).decode('utf8',errors='replace')[-650:],flush=True)
(O/'runs.json').write_text(json.dumps(results,indent=2),encoding='utf8')
