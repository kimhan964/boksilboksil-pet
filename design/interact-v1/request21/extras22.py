from pathlib import Path
import json,subprocess,os,statistics
from PIL import Image,ImageChops
import validate22 as v
P=v.P;E=v.E
def main(reuse21=None):
    old=None if reuse21 is None else json.loads(reuse21.read_text())
    results=[v.run('equivalence22',n) if n==22 or old is None else next(r for r in old['tests'] if r['name']=='equivalence22' and r['version']==21) for n in [21,22]]
    traces=[json.loads((E/f'equivalence22-{n}.json').read_text()) for n in [21,22]]
    different=[i for i,(a,b) in enumerate(zip(*traces)) if a!=b]
    zero=[]
    for n in [21,22]:
        out=E/f'zero-{n}';out.mkdir(exist_ok=True)
        zero.append(v.run('zero',n,script=P/'render_zero.gd',render=True,out=out) if n==22 or old is None else next(r for r in old['tests'] if r['name']=='zero' and r['version']==21))
    files=list((E/'zero-21').glob('*.png'))
    pixels=[f.name for f in files if ImageChops.difference(Image.open(f).convert('RGBA'),Image.open(E/'zero-22'/f.name).convert('RGBA')).convert('RGB').getbbox()]
    same_diagnostics=results[0]['diagnostics']==results[1]['diagnostics'] and zero[0]['diagnostics']==zero[1]['diagnostics']
    report=dict(status='PASS' if all(r['passed'] for r in results+zero) and same_diagnostics and not different and len(traces[0])==len(traces[1])==768 and len(files)==32 and not pixels else 'FAIL',identical_diagnostics=same_diagnostics,trace_rows=len(traces[0]),trace_frames=sum(r['frames'] for r in traces[0]),different_trace_rows=different,zero_frames=len(files),pixel_differences=pixels,tests=results+zero)
    (E/'equivalence.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    # Sequential alternating runs avoid concurrent test load in the measurement.
    measurements={21:[],22:[]}
    for repeat in range(4):
        for n in ([21,22] if repeat%2==0 else [22,21]):
            profile=E/'profiles'/f'bench-{n}-{repeat}';profile.mkdir(parents=True,exist_ok=True)
            env=os.environ.copy();env.update(APPDATA=str(profile),LOCALAPPDATA=str(profile))
            out=E/f'bench-{n}-{repeat}.json'
            cmd=[v.run20.G,'--headless','--path',str(P),'--main-pack',str(P/f'candidate{n}.pck'),'--script',str(P/'tests/equivalence22.gd'),'--quit-after','600','--','--bench','--animal-pack-dir='+str(v.run20.INSTALL/'animal-packs'),'--out='+str(out)]
            with (E/f'bench-{n}-{repeat}.log').open('w',encoding='utf-8') as log:
                code=subprocess.Popen(cmd,cwd=P,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
            assert code==0
            measurements[n].extend(json.loads(out.read_text()))
    summary=[]
    for mode in ['inactive','blocked_hover','stroke','five']:
        medians={n:statistics.median(t for row in measurements[n] if row['mode']==mode for t in row['usec_per_step']) for n in [21,22]}
        summary.append(dict(mode=mode,candidate21_usec=medians[21],candidate22_usec=medians[22],improvement_percent=(1-medians[22]/medians[21])*100))
    (E/'benchmark.json').write_text(json.dumps(dict(scope='interaction/request hooks only; excludes motion.advance and rendering; 4 alternating runs, 7 measured batches of 10000 steps each',results=summary),indent=2))
    print(json.dumps(report));print(json.dumps(summary))
if __name__=='__main__':main()
