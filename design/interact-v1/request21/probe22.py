import os,subprocess,json
import validate22 as v
for n in [21,22]:
    profile=v.E/'profiles'/f'probe-{n}';profile.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy();env.update(APPDATA=str(profile),LOCALAPPDATA=str(profile))
    cmd=[v.run20.G,'--headless','--path',str(v.P),'--main-pack',str(v.P/f'candidate{n}.pck'),'--script',str(v.P/'tests/equivalence22.gd'),'--quit-after','600','--','--probe','--animal-pack-dir='+str(v.run20.INSTALL/'animal-packs'),'--out='+str(v.E/f'probe-{n}.json')]
    with (v.E/f'probe-{n}.log').open('w',encoding='utf-8') as log:assert subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()==0
a,b=[json.loads((v.E/f'probe-{n}.json').read_text()) for n in [21,22]]
for i,(x,y) in enumerate(zip(a,b)):
    if x!=y:
        print('FRAME',i)
        for j,(xx,yy) in enumerate(zip(x,y)):
            if xx!=yy:
                if isinstance(xx,dict):print(j,{k:(xx[k],yy[k]) for k in xx if xx[k]!=yy[k]})
                else:print(j,xx,yy)
        break
else:print('JSON STATE IDENTICAL')
