"""Fresh candidate21/candidate22 gates, isolated profiles and separate evidence."""
from pathlib import Path
import os,subprocess,json,re,concurrent.futures,hashlib
import run20
P=Path(__file__).resolve().parent
E=P/'evidence22'
def run(name,version,script=None,render=False,out=None):
    tag=f'{name}-{version}'
    profile=E/'profiles'/tag
    profile.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy();env.update(APPDATA=str(profile),LOCALAPPDATA=str(profile),GODOT_SILENCE_ROOT_WARNING='1')
    target=out or E/(tag+'.json')
    script=script or (P/'idle19_test.gd' if name=='idle19_test' else P/'tests'/(name+'.gd'))
    cmd=[run20.G,'--path',str(P),'--main-pack',str(P/f'candidate{version}.pck'),'--script',str(script),'--quit-after','12000' if render else '600']
    cmd+=['--rendering-method','gl_compatibility','--audio-driver','Dummy'] if render else ['--headless']
    cmd+=['--','--animal-pack-dir='+str(run20.INSTALL/'animal-packs'),'--out='+str(target)]
    log=E/(tag+'.log')
    with log.open('w',encoding='utf-8') as stream:
        code=subprocess.Popen(cmd,cwd=P,env=env,stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
    txt=log.read_text(encoding='utf-8')
    diagnostics=sorted(l.strip() for l in txt.splitlines() if l.startswith(('ERROR:','SCRIPT ERROR:','WARNING:')) and 'root certificate store' not in l)
    summaries=[l.strip() for l in txt.splitlines() if 'PASS' in l or 'failures=' in l or 'pass=true' in l]
    passed=code==0 and not any(s in txt for s in ['SCRIPT ERROR','Parse Error','Assertion failed']) and not re.search(r'failures=[1-9]',txt) and bool(summaries)
    result=dict(name=name,version=version,returncode=code,passed=passed,diagnostics=diagnostics,summaries=summaries,log=log.name)
    print(tag,code,passed,flush=True)
    return result
def main(reuse21=None):
    names=run20.prior+run20.existing+['smooth18_test','idle19_test','interact20_test','interact20_revision_test','pointer_carry_stability20_test','pointer_timing20_test','request21_test','request21_policy_test']
    baseline=[] if reuse21 is None else [r for r in json.loads(reuse21.read_text())['tests'] if r['version']==21]
    if reuse21 is not None:assert {r['name'] for r in baseline}==set(names)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results=baseline+list(pool.map(lambda job:run(*job),[(n,v) for n in names for v in ([21,22] if reuse21 is None else [22])]))
    comparisons=[]
    for n in names:
        a,b=[r for r in results if r['name']==n]
        equal=all(a[k]==b[k] for k in ['returncode','diagnostics','summaries','passed'])
        files=[E/f'{n}-{v}.json' for v in [21,22]]
        json_equal=None
        if all(f.exists() for f in files):
            values=[json.loads(f.read_text(encoding='utf-8')) for f in files]
            json_equal=values[0]==values[1]
            equal=equal and json_equal
        comparisons.append(dict(name=n,equivalent=equal,json_equal=json_equal))
    audit=json.loads((E/'patch-audit.json').read_text())
    preserved=all(hashlib.sha256((P/n).read_bytes()).hexdigest()==s for n,s in audit['protected'].items())
    report=dict(status='PASS' if all(r['equivalent'] for r in comparisons) and preserved else 'FAIL',protected_preserved=preserved,comparisons=comparisons,tests=results)
    (E/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('GATE22',report['status'],flush=True)
if __name__=='__main__':main()
