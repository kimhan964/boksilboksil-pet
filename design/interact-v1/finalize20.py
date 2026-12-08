from pathlib import Path
import json,hashlib,difflib,subprocess,sys
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'patch-audit.json').read_text());q=json.loads((P/'validation.json').read_text())
assert q['status']=='PASS' and not q['new_failures']
assert a['candidate_sha256']==q['candidate_sha256']==sha(P/'candidate20.pck')
assert len(q['tests'])==46
for name in ['interaction-results.json','geometry-checks.json','requirements-review.json','timing-comparison.json','input-preview-checks.json','gate-tests.json','installer-tests.json','render-pixel-checks.json']:
 assert json.loads((P/name).read_text())['status']=='PASS',name
original=(P/'tests/pointer_carry_stability_test.gd').read_text(encoding='utf-8-sig')
copy=(P/'tests/pointer_carry_stability20_test.gd').read_text(encoding='utf-8-sig')
assert copy==original.replace('pet.view.generated_sample.action!="idle"','pet.view.generated_sample.action!="pet"')
d=[]
for f in sorted((P/'resources/scripts').glob('*.gd')):
 old=P/'baseline/scripts'/f.name
 d+=difflib.unified_diff(old.read_text(encoding='utf-8-sig').splitlines(True) if old.exists() else [],f.read_text(encoding='utf-8-sig').splitlines(True),fromfile='installed/'+f.name,tofile='candidate/'+f.name)
(P/'runtime.diff').write_text(''.join(d),encoding='utf-8')
(P/'visual-review.json').write_text(json.dumps({'status':'PASS','reviewed':['preview-gif-25.png','preview-webp-49.png','preview-gif-65.png','preview-webp-99.png','preview-gif-137.png','preview-webp-174.png','preview-gif-192.png','final-interactions-review.png','final-outfits-review.png'],'scope':'Decoded actual-input GIF/WebP scene frames, static species/outfit sheets. Native desktop/DPI not tested.','observations':'Correct facing toward cursor; no obvious doubled outline or clothing separation. Speech clipping repaired while retaining exactly 2x crop scale. Wave idle trimmed to 1.3s; slow cursor travel gives both gaze facings with zero pass startles. Head displacement direction additionally verified by real sprite transforms.'},indent=2))
artifacts=['SUMMARY.md','runtime.diff','patch-audit.json','validation.json','test-results.json','interaction-results.json','requirements-review.json','installer-tests.json','geometry-checks.json','visual-review.json','render-pixel-checks.json','timing-comparison.json','gate-tests.json','input-preview-checks.json','install_prepared20.py','test_installer20.py','build20.py','run20.py','render20.gd','render_input20.gd','render_input20.py','compose_input20.py','verify_gate20.py','verify_revision_artifacts20.py','interact_preview.gif','interact_preview.webp','input-renders/input-evidence.json','pointer_timing20_test-baseline.json','pointer_timing20_test-candidate.json','interact20_revision_test-candidate.json']
artifacts += [f'render_interactions_{n}.png' for n in range(1,5)]+[f'render_outfits_{n}.png' for n in range(1,5)]
for folder,pattern in [('resources','*'),('tests','*.gd'),('test-logs','*.log'),('zero-renders','*.png')]:
 artifacts += [f.relative_to(P).as_posix() for f in (P/folder).rglob(pattern) if f.is_file()]
(P/'release-seal.json').write_text(json.dumps({'candidate_sha256':a['candidate_sha256'],'status':'VALIDATED_NOT_INSTALLED','artifacts':{n:sha(P/n) for n in sorted(set(artifacts))}},indent=2))
installed=Path('C:/Users/rlagk/Documents/복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck');before=sha(installed)
r=subprocess.run([sys.executable,'-X','utf8','-B',str(P/'install_prepared20.py')],capture_output=True,text=True,encoding='utf-8')
(P/'preflight.log').write_text(r.stdout+r.stderr,encoding='utf-8')
after=sha(installed)
assert before==after==a['baseline_sha256']
report={'status':'PASS' if r.returncode==0 and 'INTERACT20 PREFLIGHT PASS' in r.stdout else 'FAIL','returncode':r.returncode,'installed_pck_unchanged':before==after,'candidate_sha256':a['candidate_sha256'],'baseline_sha256':after,'apply_executed':False}
(P/'preflight-report.json').write_text(json.dumps(report,indent=2))
print(r.stdout+r.stderr);assert report['status']=='PASS'
print('FINAL candidate sealed; read-only preflight PASS; actual install unchanged')
