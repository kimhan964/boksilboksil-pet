from pathlib import Path
import runpy,json,sys,hashlib,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[3];B=P/'build';S=P/'resources'
ns=runpy.run_path(str(P/'fit15.py'));meta=ns['original'];np=ns['np'];selection={}
for age,r in ns['report'].items():
 trial=r['trials'][0];travel,slip=ns['fit'](trial['stride_px'],np.array(ns['points'])*r['scale'],6.5)
 m=meta['stages'][age];m['stride']=trial['stride_px']/r['scale'];m['travel_curve']=(travel/trial['stride_px']).tolist();m['mean_speed_px_s']=r['target_px_s']
 assert m['travel_curve'][0]==0 and abs(m['travel_curve'][-1]-1)<1e-6
 selection[age]={'speed_px_s':r['target_px_s'],'cycle_s':trial['cycle_s'],'stride_px':trial['stride_px'],'projected_slip_px':slip,'max_cel_step_px':float(max(np.diff(travel))),'method':'same cadence; refit travel against unchanged grounded paw landmarks','cap_to_mean':6.5}
meta['method']='speed15: fixed 1.4667s cadence; age-specific peer median stride; measured monotone stance travel'
name='design/fennec-v1/walk5/build/manifest.json';target=S/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(meta,indent=2))
(B/'selection.json').write_text(json.dumps(selection,indent=2))
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
pack=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck');before='4e1771daf27401cf47db62285b097758935bb9f8b4c05b364431b023e7a7d110'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(pack)==before
candidate=P/'candidate15.pck'
if candidate.exists():
 n=len(list(B.glob('candidate15-r*.pck')))+1;candidate.rename(B/f'candidate15-r{n}.pck')
 j=P/'candidate15.pck.speed15-20261123-journal.json'
 if j.exists():j.rename(B/f'candidate15-r{n}-journal.json')
shutil.copy2(pack,candidate);hotpatch_pack.SOURCE=S;hotpatch_pack.patch(candidate,[name],'speed15-20261123')
a=index(pack);b=index(candidate);changed=[n for n in a if a[n]!=b.get(n)];assert changed==[name] and set(a)==set(b)
audit={'before_sha256':before,'candidate_sha256':sha(candidate),'changed':changed,'added':[],'resource_sha256':{name:b[name]},'all_other_resources_unchanged':True,'other_species_resource_changes':0,'ui14_unchanged':True}
(B/'patch-audit.json').write_text(json.dumps(audit,indent=2));print(selection)
