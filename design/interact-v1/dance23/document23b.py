from pathlib import Path
import json
P=Path(__file__).resolve().parent
load=lambda n:json.loads((P/n).read_text(encoding='utf-8'))
v=load('evidence23b/validation.json');d=load('evidence23b/dance23_test-23b.json');a=load('evidence23b/patch-audit.json')
assert v['status']=='PASS' and d['status']=='PASS'
raw=sum(r['passed'] for r in v['tests'] if r['version']=='23b')
pf=load('evidence23b/preflight-report.json') if (P/'evidence23b/preflight-report.json').exists() else {}
preflight=('파일·봉인·검증 게이트·디스크 PASS. 실행 중인 v1/Godot 프로세스 감지에서만 중단(프로세스 종료 없음).' if pf.get('process_blocked') and pf.get('nonprocess_checks_passed') else '전체 preflight PASS.' if pf.get('status')=='PASS' else '읽기 전용 preflight 결과는 evidence23b/preflight-report.json 및 preflight.log 참조.')
text=f'''# candidate23b · 가만히 있을 때 무작위 춤 (최신)

## 결론
- candidate22 기반 `candidate23b.pck` 생성. **이 작업에서는 미설치·미배포, --apply 미실행**. 설치는 사용자 지정 담당자가 수행한다.
- 기존 candidate23.pck는 보존했다. 최신 설치 준비 파일은 `install_prepared23b.py`이다. 기존 23 설치 스크립트/봉인은 갱신하지 않았으며 현재 변경된 소스에는 23b 봉인을 사용한다.
- 자발 춤은 기분·교감·커서 이동·request_frequency와 무관하게 항상 켜져 있다. 새 세이브 필드나 보상은 없다.

## 변경 동작
- 시작 시 다음 대기 간격을 **60–180초 균등 무작위**로 뽑는다. 초기 실행 시에도 같은 범위로 초기화한다. 각 연속 idle 진입 때 필요한 idle 시간을 **8–20초 균등 무작위**로 뽑고 두 조건을 모두 충족해야 시작한다.
- 걷기/look/상호작용/요구 등으로 idle이 끊기면 연속 idle 누적을 버리고, 다음 idle에서 새 8–20초 조건을 뽑는다. 60–180초는 최소 대기 조건이며 금지 상태나 idle 확보 때문에 실제 시작은 늦어질 수 있다.
- 기존 자동 행동의 idle은 보통 1–2초이므로 대기 간격이 지난 다음 idle에서 일반 자동 행동 선택만 잠시 보류한다. 필요·요구·입력·휴식이 들어오면 보류를 풀고 우선 처리한다. `rest_left`나 autonomy 설정을 덮어쓰지 않는다.
- 자발 실행은 **4개 루틴 중 하나**를 균등 선택하며 직전 자발 루틴을 제외한다. 선택한 루틴을 116BPM·7.241379초 동안 수행하고 idle로 돌아온다. 메뉴 `춤추기`는 기존처럼 4구간 연결 안무를 실행한다.
- 필요 저하, 요구/요구 대기, 들기/포인터, 걷기, 쓰다듬기·기존 반응, 수면·휴식, 집/가구 활동, 메뉴·꾸미기·공·성격/사회 행동은 시작을 막거나 진행 중 춤에 우선한다.
- request_frequency off는 **요구만 끈다**. 춤 스케줄러에는 빈도 설정/커서 활동/기분 조건이 없다. 요구가 실제로 가능한 시점에만 요구 우선권 검사를 사용한다.
- 기존 Godot RandomNumberGenerator의 seed/randf_range/randi_range 방식을 사용한다. 춤용 스트림은 `motion.rng.seed ^ 0x23b116`에서 초기화하므로 기존 행동 RNG 소비 순서는 보존되고 고정 seed 재현이 가능하다.
- delta 누적과 기존 절대시간 안무를 사용한다. 발 기준선, shear ≤0.0698·눌림 ≤4%, 작은 아기/성체 홉, 화면 경계 보정, outfit의 전체 sprite.transform 추종은 유지한다.

## 검증
- `evidence23b/validation.json`: **29/29 suite 동등성 PASS**. candidate22는 이번 세션의 새 격리 실행 29개 기준선을 사용하고, 수정 완료한 candidate23b 29개 전체를 새 격리 프로필에서 재실행했다. 종료코드·진단·요약·출력 JSON 동일. raw PASS는 기존과 동일한 {raw}/29이며 기존 실패를 통과로 표시하지 않았다.
- 첫 시도는 가구 fixture의 기존 오류 종료 때 RNG 객체 때문에 ObjectDB 진단이 36→37로 늘어 엄격 동등성에서 탈락했다. RNG를 실제 스케줄러 사용 시 초기화하도록 고친 후 최종 전체 게이트와 춤 검사를 재실행했다. 첫 PCK/로그/프로필은 `revisions/23b-attempt1/`에 보존했고 최종 승인 근거로 사용하지 않았다.
- `evidence23b/dance23_test-23b.json`: **{d['checks']:,} checks, 실패 0**. 16종 × 2연령 × 30/60/144Hz × (메뉴 연결 안무 + 4개 단독 루틴) = **480개 전체 재생 시퀀스**.
- 모든 시퀀스의 실제 sprite transform, 발/화면 경계, shear/squash/홉, idle/방향 복귀, outfit 텍스처·변환 추종, 보상·기존 RNG 보존을 검사했다.
- 스케줄러: 3개 Hz의 동일 seed 12회 연속 시작 비교, 난수 간격/idle 범위, 120회 선택의 4루틴 분포와 직전 반복 회피, 연속 idle 중단/초기화, AFK/off/낮은 교감에서도 시작 검사.
- 금지 상태의 자발 시작 거부와 진행 중 중단, 요구/쓰다듬기/이동/수면 이벤트, 실제 `advance_frame`+autonomy=true의 짧은 idle 보류→8–20초 후 춤 시작, 필요 발생 시 보류 해제를 검사했다.
- `evidence23b/patch-audit.json`: candidate22 대비 GDScript 4개만 변경, 추가 항목 0, 나머지 **952개 PCK 항목 동일**. candidate23 대비 실제 변경 소스는 desktop_pet.gd와 desktop_pet_motion.gd뿐이다.
- `evidence23b/preservation.json`: request21 원본 **4,618개** 및 candidate22/23·기존 봉인/설치 준비 파일·미리보기 7개 해시 보존. 설치본 candidate22 SHA도 그대로다.
- 미리보기는 요청에 따라 재렌더하지 않았다. 기존 GIF/WebP/contact PNG는 **candidate23의 연결 안무 미리보기**이며 23b 무작위 스케줄러의 실제 촬영으로 표시하지 않는다.

## 설치 준비와 재현
- 설치 스크립트: `C:\\Users\\rlagk\\Documents\\바탕화면 친구\\design\\interact-v1\\dance23\\install_prepared23b.py`
- 기준선: 현재 설치본 candidate22, SHA256 `{a['baseline_sha256']}`.
- 후보: candidate23b, SHA256 `{a['candidate_sha256']}`.
- OUTPUT: `C:\\Users\\rlagk\\Documents\\복슬복슬펫\\output\\v1-dance23b-20261209` (이 작업에서 설치용 OUTPUT 생성 안 함).
- preflight: **{preflight}** 실제 결과는 `evidence23b/preflight-report.json`과 `preflight.log`. 프로세스 검사는 생략하지 않는다.
- `build23b.py`는 candidate22 사본에 기존 append hotpatch를 사용하며 이미 존재하는 candidate23b를 덮어쓰지 않는다. `validate23b.py`, `test_dance23b.py`, `seal23b.py`, `preflight23b.py`가 전용 검증/봉인/읽기 전용 실행 경로다.
- 모든 Godot 실행은 dance23를 --path로, APPDATA/LOCALAPPDATA는 evidence23b의 격리 프로필로 사용했다. 동물팩은 설치 폴더를 읽기 전용 참조. --apply/프로세스 종료/실세이브/저장소 루트 import/git/외부 전송 없음.
- 기존 SUMMARY23.md와 수정 전 소스/테스트는 `evidence23b/original/`에 보존했다. 이번 변경 파일: resources/scripts/desktop_pet.gd, desktop_pet_motion.gd, tests/dance23_test.gd, SUMMARY23.md. 추가 파일: *23b.py 빌드·검증·설치 준비 도구, candidate23b.pck 및 journal, evidence23b, release-seal23b.json.

## 미검사
- 실제 설치/rollback/설치 장애 주입·배포, 실세이브 플레이, 실마우스·다중 모니터·DPI 수동 검사, 장시간 실사용/CPU·GPU 성능, 새 미리보기 재렌더는 하지 않았다.
'''
(P/'SUMMARY23.md').write_text(text,encoding='utf-8');print('SUMMARY23 updated for candidate23b')
