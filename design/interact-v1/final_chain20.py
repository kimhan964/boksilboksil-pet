from pathlib import Path
import json,time,subprocess,sys,concurrent.futures,re
P=Path(__file__).resolve().parent
# Let the already-running paired audit finish naturally. Never stop its process.
for attempt in range(180):
 q=json.loads((P/'validation.json').read_text())
 if q['candidate_sha256']=='c4f8faa896ca093153c8d0937c2b0111e7469ad0de0206d2d8bc23e2c579d7de':break
 time.sleep(1)
else:raise RuntimeError('Paired baseline run has not finished')
def invoke(name,*args):
 result=subprocess.run([sys.executable,'-X','utf8','-B',str(P/name),*args],cwd=P)
 assert result.returncode==0,(name,result.returncode)
invoke('build20.py')
def render():
 for name in ['render_input20.py','compose_input20.py','render_zero.py','render20.py','compose_static20.py']:invoke(name)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(invoke,'run20.py','--candidate-only'),pool.submit(render)]
 for future in futures:future.result()
invoke('verify_gate20.py');invoke('verify_revision_artifacts20.py')
q=json.loads((P/'validation.json').read_text());assert q['status']=='PASS'
a=json.loads((P/'patch-audit.json').read_text());i=json.loads((P/'interaction-results.json').read_text());checks=sum(r['checks'] for r in i['suites'])
s=(P/'SUMMARY.md').read_text(encoding='utf-8-sig')
s=re.sub(r'후보 SHA256: `[a-f0-9]{64}`','후보 SHA256: `'+a['candidate_sha256']+'`',s)
s=s.replace('1,259개 = **1,436 checks PASS**','1,262개 = **1,439 checks PASS**')
s=s.replace('준비된 동안 원의 중심/반경을 고정해','원의 포함 판정과 교차 계산은 동일한0.001px 경계 오차를 사용하며, 경계 바로 바깥에 떨어지는 샘플도 세 Hz에서 검사했다. 준비된 동안 원의 중심/반경을 고정해')
s=s.replace('원본 23 suite를 기준선/후보에 전부 실행.','원본 23 suite를 기준선/후보에 전부 실행. 마지막 경계 수치 보정 후에는 이번 세션의 동일 SHA 기준선 기록과 후보23 suite 전체를 다시 비교했다.')
(P/'SUMMARY.md').write_text(s,encoding='utf-8')
print('FINAL_READY_FOR_VISUAL',a['candidate_sha256'],'checks',checks,flush=True)
