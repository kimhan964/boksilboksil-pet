from pathlib import Path
import json,hashlib,difflib
from pck19 import index
P=Path(__file__).resolve().parent;E=P/'evidence22';F=E/'final'
audit=json.loads((F/'patch-audit.json').read_text())
gate=json.loads((F/'validation.json').read_text())
equiv=json.loads((F/'equivalence.json').read_text())
bench=json.loads((F/'benchmark.json').read_text())
assert gate['status']==equiv['status']=='PASS'
assert hashlib.sha256((P/'candidate22.pck').read_bytes()).hexdigest()==audit['candidate_sha256']
assert all(hashlib.sha256((P/n).read_bytes()).hexdigest()==s for n,s in audit['protected'].items())
packed=index(P/'candidate22.pck')
for name in audit['changed']:
    assert hashlib.sha256((P/'resources'/name).read_bytes()).hexdigest()==packed[name],name
diff=[]
for name in ['player_interaction.gd','pet_requests.gd']:
    a=(E/'original'/name).read_text(encoding='utf-8-sig').splitlines(True)
    b=(P/'resources/scripts'/name).read_text(encoding='utf-8-sig').splitlines(True)
    diff.extend(difflib.unified_diff(a,b,fromfile='candidate21/'+name,tofile='candidate22/'+name))
(F/'source.diff').write_text(''.join(diff),encoding='utf-8')
raw=sum(r['passed'] for r in gate['tests'] if r['version']==22)
table='\n'.join(f"| {r['mode']} | {r['candidate21_usec']:.3f} | {r['candidate22_usec']:.3f} | {r['improvement_percent']:.1f}% |" for r in bench['results'])
text=f'''# candidate22 성능 최적화 검증

## 결론
- candidate22.pck 생성. candidate21 대비 기존 29개 suite의 종료코드·진단·요약·출력 JSON이 모두 동일하여 동등성 게이트 PASS.
- 원본 23개 suite + interact20 2개 + pointer 보완/타이밍 2개 + request21 2개를 실행했다. candidate21은 이번 세션에서 새로 실행한 결과이며, 최초 수정의 진단 문제를 고친 뒤 candidate22 29개 전체를 새 격리 프로필에서 다시 실행했다.
- raw PASS는 {raw}/29. 기존 실패를 통과로 바꾸지 않았다. 기존 cozy_ui lambda, 가구/메뉴/저장 fixture 진단 및 idle PNG 경고 등은 양쪽 동일하다. 세부 목록은 evidence22/final/validation.json.
- request21_test 66,567 checks / request21_policy_test 85 checks, interact20 177 + revision 1,262 checks, idle19 4,446 checks. 보완 pointer의 기존 진단은 그대로 유지한다.
- 추가 활성/비활성 동등성: 16종 × 2연령 × 30/60/144Hz × 8시나리오 = {equiv['trace_rows']}개 시퀀스, {equiv['trace_frames']:,}프레임의 상태·RNG·Sprite Transform·프레임 인덱스 해시가 완전 동일.
- 시나리오: 비활성, 차단 hover, pet/more/hug/five/watch/peace. 기존 zero OpenGL 렌더 {equiv['zero_frames']}/32 픽셀 동일. 활성 상태의 픽셀 비교 대신 실제 View.refresh 후 변환/인덱스를 프레임별 비교했다.

## 변경 범위와 보존
- resources/scripts/player_interaction.gd: 불변 phase 목록 상수화, 비활성 hover 경계 계산 생략(커서/시계/버튼 이력 유지), advance 내 allowed 중복 평가 제거, 정확한 평형 상태의 스프링 계산 생략, 동일 메타데이터 재등록 생략.
- resources/scripts/pet_requests.gd: 종/phase 목록 및 빈도 간격 사전 상수화, 빈 성공 문구 조기 반환, 동일 메타데이터 재등록 생략, high-five 캐시 키 문자열 연결을 Vector2i 값 키로 교체하고 stage_name 재조회 제거.
- stage_name은 기존 코드에서 baby/adult만 반환한다. 키는 매 호출 실제 종/성장을 반영하며 캐시는 인스턴스별이다. 메타데이터는 매번 현재 객체를 확인하므로 테스트/런타임의 모듈 교체에도 다시 연결한다.
- 타이밍·확률·보상·request_frequency 저장 코드·변환 수식은 변경하지 않았다. desktop_pet.gd / desktop_pet_view.gd / desktop_pet_motion.gd의 훅은 수정할 필요가 없어 보존했다. Label/StyleBox 재설정은 해당 두 모듈의 매 프레임 경로에 없으며, Sprite 변환은 View가 매 프레임 기저 pose를 복원하므로 생략하지 않았다.
- PCK 변경은 두 스크립트뿐. 나머지 {audit['unchanged_entries']}개 항목과 모든 PNG/애셋의 내용 해시 동일. candidate21.pck 및 candidate21-*.pck 전체 해시 보존.
- 저장소에 다수 기존 미커밋 변경이 있었고 request21 자체는 untracked다. 수정 전 두 소스를 evidence22/original에 보존하고 candidate21 PCK 내부 소스 해시와 일치함을 확인했다. 다른 기존 변경은 건드리지 않았다.

## 마이크로벤치
단위 µs/step, 작을수록 좋다. 21/22 순서를 번갈아 4회, 각 모드 10,000프레임 × 7개 측정 배치의 중앙값(첫 배치 예열 제외). 모든 회귀/렌더 프로세스가 자연 종료한 뒤 순차 실행했다.

| 상태 | candidate21 | candidate22 | 시간 감소율 |
|---|---:|---:|---:|
{table}

측정 범위는 requests.before / player_interaction.advance / requests.advance / update_hover 및 five의 wave_index다. 전체 motion.advance, GPU 렌더, OS 입력을 포함한 앱 전체 프레임 시간이나 FPS 향상을 뜻하지 않는다. 공유 PC에서의 대략적 수치이며 원시 배치값은 evidence22/final/bench-*.json에 있다.

## 빌드·재현·증거
- 기존 hotpatch_pack.patch 방식으로 candidate21의 사본에 두 파일만 append했다. 현재 설치본의 버전에 의존하는 build21.py와 candidate21을 교체하는 revalidate21.py는 실행하지 않았다.
- Python은 지정 실행 파일에 `-X utf8 -B`를 붙여 파일 스크립트로 실행. build22.py는 기존 candidate22가 있으면 덮어쓰지 않고 중단한다.
- validate22.py: 기존 29개 suite 양쪽 실행 및 동등성 비교. extras22.py: 추가 상태/변환 비교, zero 렌더, 순차 벤치. finalize22.py: 첫 시도 보관 후 수정본 전체 게이트 + 추가 비교 실행; report22.py: 봉인 해시 재확인 및 이 문서 생성.
- 첫 시도에서 `get_meta(key, null)`이 키 부재 진단을 남기는 것을 발견했다. has_meta 확인으로 수정했으며 최종 재실행은 신규 진단 0. 첫 시도 PCK/로그는 evidence22/attempt1-* 및 evidence22 루트에, 최종 결과는 evidence22/final에 보존했다. 최초 결과는 최종 승인 근거로 쓰지 않는다(동일 candidate21 기준선만 재사용).
- 모든 테스트는 request21을 --path로 사용하고 APPDATA/LOCALAPPDATA를 evidence22의 개별 profiles 아래로 격리했다. --import, 실제 설치/--apply, 프로세스 종료, 패키지 설치, 커밋/push/외부 전송은 실행하지 않았다.
- candidate21 SHA256: `{audit['baseline_sha256']}`
- candidate22 SHA256: `{audit['candidate_sha256']}`
- 핵심 증거: evidence22/final/patch-audit.json, validation.json, equivalence.json, benchmark.json, source.diff.

## 미검사
- 실제 설치·rollback·배포, 사용자 실저장 플레이, 실제 Windows 마우스/다중 모니터/DPI/창 경계·글꼴·배율의 수동 검수, 장시간 실사용, 전체 앱 CPU/GPU 프레임 벤치.
- 기존 설치 안전장치 장애 주입 및 gate 변조 시험은 이번 변경에서 재실행하지 않았다. 설치/게이트 허용 목록 코드는 변경하지 않았다.
'''
(P/'SUMMARY22.md').write_text(text,encoding='utf-8')
inputs=[P/'SUMMARY22.md',P/'build22.py',P/'validate22.py',P/'extras22.py',P/'finalize22.py',P/'report22.py',P/'tests/equivalence22.gd',P/'idle19_test.gd',P/'render_zero.gd']
inputs+=list((P/'tests').glob('*.gd'))+[P/'resources'/n for n in audit['changed']]
seal={str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
seal['candidate22.pck']=audit['candidate_sha256']
seal['candidate21.pck']=audit['baseline_sha256']
(F/'seal.json').write_text(json.dumps(seal,indent=2),encoding='utf-8')
print('SUMMARY22 written; final hashes verified')
