# 복슬복슬메이트 · Claude Code 인수인계

## 2026-11-11 변경

**이 절과 갱신된 ‘최종 사용자 결정’ 표가 현재 최종 상태다.** 아래 11월 10일·10월 기록은 당시 이력이며 ‘실행하지 않았다’ 등의 문장은 해당 날짜에만 적용한다. Windows 복슬복슬메이트(games/typing-pet)의 로컬 변경·검수이며 커밋·push·패키징·배포하지 않았다. 사용자 저장 초기화, 판매/구매 제한 수정, 자산 변경은 없다.

### 감사 수정 반영

- 저장 쓰기·임시 파일·교체 성공을 검사하고 마지막 정상본 .bak를 유지한다. 본 파일 로드 실패 시 백업을 시도하고 손상 파일은 .corrupt-<unix>로 보존한다. 양쪽 실패 시 save_blocked로 복구 전 덮어쓰기를 차단한다. dirty일 때만 자동 저장하며 설정 변경·종료 저장도 유지한다.
- tone.gdshader의 vertex COLOR를 varying으로 전달해 최종 색에 곱한다. 정점/modulate 알파를 보존하며 자세 전환은 중간 알파 크로스페이드 없이 항상 한 장을 불투명하게 표시한다.
- 위젯/포인터가 있는 화면의 사용 가능 영역으로 창을 제한한다. 보조 모니터 저장 위치는 유지하고 현재 화면과 겹치지 않는 저장 사각형은 기본 모니터로 복귀한다.
- 글씨 배율: footer 행 높이는 폰트/외곽선 실측, 1.0에서는 17px×2행=34px 유지. 선물 묶음 정렬과 리포트 글씨 배율·재생성·넘침 수정을 반영했다.
- 리포트는 자정/시각 경계의 부분 구간 누적을 바로잡고 날짜 변경 시 370일 보존 범위를 정리한다.
- 대기 성능: 숫자·타이머·차트·효과의 불필요한 redraw, 끝난 효과의 process, 무변경 저장을 줄였다. 새 입력/팝/효과 시 다시 갱신하고 타이머 감소는 부드럽게 유지한다. 장시간 실제 CPU 벤치마크 완료를 의미하지 않는다.

### 최종 동작·효과 — 2026-11-11 최종 사용자 결정

- **특수 자세 action0/1/2 모두 비활성. 누움/만세를 다시 켜지 않는다.** 만세 원본의 5종 눈웃음, 기본 그림과의 크기 차이, 추출 잔여 픽셀 때문에 사용자가 만세도 제거하기로 결정했다. 아래 과거 검수의 만세 관련 기록은 자산 이력이지 현재 동작이 아니다.
- 자세 PNG/코드는 보존하지만 widget의 runtime 선택 경로가 없고 action_frames는 비어 있으며 action_sprite.texture=null/숨김 상태다. 종 변경/시작 때 48개 자세 PNG를 읽지 않는다. 만세 대기/반복/교체 poof/fade도 없다.
- 모든 tier-up(30/90/180/300)은 기본 타자 그림의 **동일한 2px·320ms 홉**과 sparkle4개만 사용한다. 착지 스케일1.015/0.985, 회전 없음. 연속 입력으로 홉을 반복하지 않고 다음 tier 상승에서만 반응한다.
- 기본 상체 이동 ≤1.5px·회전 없음·모든 tier 동일, 단계 차이는 기존 cel cadence만이다. 홉 중 기본 리듬은 겹치지 않는다. 키보드 고정 body-only 변환과 경계/bounds를 유지한다. 핀은 항상 알파1로 보이며 몸을 따라간다. 이전 검수에서 확인된 pin.z_index=1 수정도 유지한다.
- 눈은 기본/비활성 자세 모두 eye_expression=Vector2.ZERO. 눈 변형 호출 없음, Catalog 앵커 데이터 보존. 이제 눈웃음이 포함된 자세 PNG 자체를 표시하지 않는다.
- tier burst는 작은 sparkle4개·0.5초. 양옆 입자는 각 최대1개, 폭14px·알파0.45·간격1.8초. 총 입자 상한12, effects-off 즉시 정리. poof 없음. GOOD/GREAT/PERFECT와 헤더 숫자 유지.
- footprint252×334, 투명 여백, 키보드/핀 위치를 유지하며 자산 삭제·판매 제한 수정·커밋·배포는 하지 않았다.

### 16종 최종 검수 및 과거 자산 차이

- tests/pose_species.gd는 VisualApp으로 저장/입력 도우미 없이 native D3D12에서 16종×3장(기본·tier1 홉 정점·tier4 홉 정점)을 출력한다. pose-motion-species.png 및 pose-motion-tier-effects.png를 최종 코드로 다시 렌더했다. 과거 pose-motion-cheer/recline 이미지는 역사 자료이며 현재 기능이 아니다.
- 종별 키보드 고정/baseline ≤1px, 불투명도1, bounds, 눈/얼굴 원본 렌더 비교(채널당 약1/255 오차), 리본 실제 표시·앵커, 모든 tier에서 자세 texture 미로드/비표시를 검사한다. 핀은 응원 fade 없이 항상 표시한다.
- 이전 만세 시트의 고슴도치·판다 크기 축소, 판다/레서판다 soft-v2와 action-v1 색/비율 차이, 판다·코알라 잔여 픽셀, 부엉이·고양이·강아지·햄스터·판다의 baked 눈웃음은 사용 중단 사유다. 원본 자산은 삭제/수정하지 않고 runtime에서 사용하지 않는다.
- 최종 headless combo_report, check, save_recovery, audit_fixes, pose_motion, actions 모두 exit0/PASS. pose_motion 308,174 checks, native 동작 315,675 checks/키보드124프레임, native 종별37,841 assertions/키보드160프레임 PASS. 모든 자세 비활성·미로드, 반복 입력/새 run에서도 미표시를 회귀 검사한다. 인증서/셰이더 캐시 진단 및 save_recovery 의도된 실패 fixture는 테스트 실패와 구분한다.
- 미검수: 물리 입력/마우스, 실제 DPI·다중 모니터, 장시간 CPU, 모든 액세서리의 native 픽셀 비교. 시트는 리본, headless bounds는 추가 모자를 포함한다. 커밋/배포 없음.

## 2026-11-10 시작 안내 — 당시 기록

대상은 **Windows 타자 게임 복슬복슬메이트**다. `복슬복슬펫` 작업공간의 말랑친구 v2, Android/iOS 타자 게임과 별도 프로젝트다. 아래 10월 기록은 변경 이력이며, 서로 다른 시점의 UI를 모두 현재 요구로 적용하지 않는다. 이번 요청은 문서화이며 게임 수정·실행·배포 지시가 아니다.

### 1. 작업 위치와 읽는 순서

1. Git 루트: `C:/Users/rlagk/Documents/바탕화면 친구`
2. 실제 Godot 프로젝트: `C:/Users/rlagk/Documents/바탕화면 친구/games/typing-pet`
3. 루트 `AGENTS.md` → `DESIGN.md` → 이 문서 → 수정 대상 파일을 읽는다. 11월 10일 확인 시 이 저장소 루트와 typing-pet 폴더에 `CLAUDE.md`는 없었다.
4. 통합 디자인: `C:/Users/rlagk/Documents/Codex/2026-09-23/mbti/release-footer-fix/DESIGN.md`
5. 통합 UI 인수인계: 같은 폴더의 `UI_HANDOFF.md`. 디자인 기준과 과거 배포 현황을 구분한다.
6. 판매 연동을 만질 때는 저장소의 `docs/PURCHASE-ACCESS-HANDOFF-2026-10-08.md`, `docs/PURCHASE-DOWNLOAD-HANDOFF-2026-10-09.md`도 확인한다.

현재 채팅 작업공간 `C:/Users/rlagk/Documents/복슬복슬펫` 자체를 이 게임의 Git 루트로 착각하지 않는다. 그 폴더의 `CLAUDE.md`는 기본적으로 말랑친구 v2 안내이며, 메이트 작업은 이 문서의 경로를 사용한다.

### 2. 오늘 직접 확인한 상태 / 과거 검증 구분

- 2026-11-10 로컬 브랜치: `update/animal-pets-2026-09-29`, HEAD `d4a89b2` (`Record published 16-species wardrobe preview and remaining scope`).
- 문서 수정 전 `git status --short`는 614행이었다. 이 중에는 다른 게임과 상대 에이전트의 작업도 있다. 전체 stage/reset/clean 금지. 수정 소유권은 diff로 다시 확인한다.
- 메이트 `project.godot`의 소스 버전은 여전히 `0.1.5`. 판매 패키징 코드에는 `0.1.7-commerce` 설정이 있다. 이것으로 현재 다운로드 버전을 판단하지 않는다.
- 현재 소스에서 5초 타이머, 노란 중간 게이지, 하단 묶음 정렬, 발 타자 제외 분기를 확인했다. 신규 자세 PNG 48개와 검수 이미지 경로가 존재한다.
- `main.gd`, `commerce_access.gd`, `runtime_usage.gd` 등에 판매/사용 연동 코드도 있다. 이 대화의 UI 변경만이라고 가정해 덮어쓰지 않는다.
- **오늘 테스트·빌드·실제 게임 실행·물리 마우스 조작·원격 사이트/GitHub 조회는 하지 않았다.** 아래 PASS와 캡처는 10월 작업 당시 기록이다. 과거 PID를 종료하거나 현재 프로세스라고 재사용하지 않는다.
- 이 대화의 콤보/UI 후속 변경은 당시 로컬 적용만 했다. 이후 다른 작업자의 배포 여부는 확인하지 않았다.

### 3. 최종 사용자 결정과 현재 코드

| 항목 | 유지할 최종 상태 |
| --- | --- |
| 이름 / 톤 | 복슬복슬메이트, 귀엽지만 과하게 유아틱하지 않은 저채도·크림·세이지 계열 |
| 설정 | 별도 설정 버튼 숨김. 동물/UI 우클릭으로 설정 열기 |
| 상단 | 작은 COMBO 캡션 → 큰 숫자 → 가는 타이머. 중앙 정렬, 큰 배경판 없음 |
| 숫자 | 기본 44–52px, 팝 최대 56px, 글씨 배율·긴 숫자 폭 제한. 최소 일반 글씨 12px |
| 게이지 | 남은 비율 65% 이상 초록, 30% 이상 65% 미만 노랑, 30% 미만 붉은색 |
| 하단 | 선물 왼쪽 + APM/활동 두 줄 오른쪽. **전체 묶음**을 중앙 정렬. 예전 동물 오른쪽/숫자 옆 선물 위치는 폐기 |
| 입력 표시 | 동물 아래 8개 키캡 14×12px. 키 입력에 눌림·점등·약 320ms 감쇠. 마우스만으로 점등하지 않음 |
| COMBO | 최근 60초 키 입력 집계, 5초 무입력 시 초기화. 단계 30/90/180/300. APM과 같은 계산이 아님 |
| 피드백 | GOOD/GREAT/PERFECT 제한 빈도 유지. tier-up sparkle4개/0.5초, 양옆 각 최대1개. 큰 head burst 제거, effects-off 유지 |
| 동작 | 기본3장·상체 ≤1.5px·회전/눈 변형 없음. 모든 tier-up은 기본 그림2px/320ms 홉만. action0/1/2 모두 비활성, 누움/만세 재활성화 금지(2026-11-11 사용자 결정). 핀 항상 표시·키보드 고정 |
| 신규 그림 | 기존48PNG 보존하되 runtime에서 로드/표시하지 않음. 만세의 baked 눈웃음5종·크기 차이·잔여 픽셀 때문에 모든 특수 자세 사용 중단. 신규 생성/자산 변경 없음 |
| 정렬/잘림 | 동물 캔버스 투명 여백 유지, native 실루엣 polygon 해제. 최종 기본 footprint 252×334. 배율 변경 시 각 창 위치 동기화 |

### 4. 파일 지도

아래 상대 경로는 모두 `C:/Users/rlagk/Documents/바탕화면 친구/games/typing-pet/` 기준이다.

| 경로 | 역할 |
| --- | --- |
| `project.godot`, `scripts/main.gd` | 실행 진입, 저장, 창 생성, 판매판 분기, 단일 실행 관리 |
| `scripts/widget.gd` | 상단/동물/하단/선물 native 창 배치, 우클릭, 키캡, 특수 자세. `align_footer()` 하단 묶음 정렬, `advance_action()` 자세 선택 |
| `scripts/combo_number.gd`, `combo_timer.gd` | 숫자 팝·글자 간격 / 초록·노랑·빨강 게이지 |
| `scripts/combo_fx.gd` | GOOD/GREAT/PERFECT, 입자·링, 빈도 제한 |
| `scripts/typing_report.gd`, `report_view.gd`, `report_chart.gd` | COMBO 집계·기록 / 오늘·주간 리포트 / 그래프 |
| `scripts/activity.gd`, `typing_input.gd` | 기존 APM·활동 / 입력 도우미 수신 |
| `addons/typing_input/TypingInput.cs`, `TypingInput.exe` | Windows 입력 집계 도우미. 전체입력과 키입력 구분. 배포 시 코드와 바이너리 일치 확인 |
| `scripts/catalog.gd`, `tone.gdshader`, `combo_actions.gd` | 16종 원본·색·눈 위치 / 런타임 변형 / 특수 자세 로딩 |
| `scripts/settings.gd`, `gift_button.gd`, `tutorial.gd` | 설정·선물·첫 도움말 |
| `scripts/native_mouse.gd`, `addons/windows_mouse_passthrough/` | Windows 투명 창 입력. 클릭 회귀가 잦았던 부분 |
| `scripts/commerce_access.gd`, `runtime_usage.gd` | 구매한 동물 접근·사용 연동. UI 작업으로 제한을 풀지 않기 |
| `assets/typing-rabbit-v1/`, `typing-animals-v1/`, `typing-soft-v2/` | 기본 타자 그림. 판다/레서판다는 soft-v2 사용 |
| `assets/combo-v2/` | 콤보 효과 원본·런타임 이미지와 `PROMPT.md` |
| `assets/combo-actions-v1/` | 원본 group0–3, 추출 PNG, `rows.json`, `PROMPTS.md`. 내장 image_gen 생성 기록 |
| `tests/import_actions.gd`, `import_combo.gd` | 기존 원본을 셀로 자르는 도구. 재실행하면 출력 PNG가 갱신되므로 검토 없이 실행하지 않기 |
| `tests/combo_report.gd`, `actions.gd`, `expressions.gd`, `check.gd` | 기능·렌더 검수. `visual_app.gd`는 저장/입력 시작을 비활성화한 테스트 앱 |
| `tests/package.gd` | PCK 패키징. 실행은 새 산출물 작성 작업이며 검수 명령이 아님 |
| `builds/review/actions-layout.png`, `combo-v2-super-header.png` | 당시 엔진 렌더 캡처. 현재 실시간 화면으로 표현하지 않기 |
| `builds/review/actions-48.png` | 파일명은48이지만 후속 검사에서 비활성 칸을 뺀32자세 렌더로 갱신됨 |

### 5. 실행·검수 명령

먼저 현재 diff와 테스트의 저장/판매 연동 여부를 읽는다. 다음은 Claude가 작업할 때 참고할 명령이며 이번 문서화에서 실행한 명령이 아니다.

```powershell
Set-Location -LiteralPath 'C:/Users/rlagk/Documents/바탕화면 친구'
git status --short
git diff -- games/typing-pet

$mateProject = 'C:/Users/rlagk/Documents/바탕화면 친구/games/typing-pet'
$godotConsole = 'C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe'
& $godotConsole --path $mateProject --script tests/combo_report.gd
& $godotConsole --path $mateProject --script tests/actions.gd
# 렌더 테스트는 native 창을 잠깐 열고 builds/review 이미지를 갱신한다.
```

실행이 요청된 경우 GUI 엔진 `C:/Users/rlagk/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe`에 `--path`와 위 프로젝트 경로를 넘긴다. 공백 있는 경로를 따옴표로 보호하고, Start-Process는 `-WindowStyle Hidden`을 사용한다. 단일 실행 포트는 `127.0.0.1:38473`; 중복 실행 시 기존 창이 남을 수 있으므로 프로세스 명령행부터 확인한다. 다른 프로젝트의 Godot를 일괄 종료하지 않는다.

저장은 `user://typing-friends.json`, custom user dir 이름은 `BoksilTypingFriends`. 실제 절대 위치는 해당 실행의 `OS.get_user_data_dir()`로 확인한다. 사용자 저장·구매권·세션 토큰을 테스트용으로 복제하거나 초기화하지 않는다. 로그인 상태나 비밀값은 문서/커밋에 넣지 않는다.

### 6. 남은 한계와 우선 확인할 부분

1. 신규 자세는 **연속 프레임 애니메이션이 아니라 개별 전신 그림 + shader 움직임 + 약180ms 전환**이다. 완전한 누워 가는 동작이나 만세 중간 프레임이 있다고 설명하지 않는다. 기존/신규 그림 간 체형·키보드 폭·색의 변화는 실제 플레이로 재검수해야 한다.
2. 특수 자세 중 액세서리는 위치 오류를 피하려고 사라졌다 돌아온다. 자세별 액세서리 기준점은 미완료다.
3. 투명 창 4개(상단 root, 동물, footer, gift)의 클릭·우클릭·드래그·다중 모니터·Windows DPI를 실제 포인터로 확인해야 한다. 기존 검사 중 버튼 signal/handler 호출을 물리 마우스 검수로 표현하지 않는다.
4. `align_footer()`는 문자열 폭을 재측정한다. APM 자릿수/활동 시간 변화, 긴 연결 오류 메시지, 글씨 배율에서 정렬과 배지 잘림을 재검수한다.
5. 패키징은 원본 atlas·비활성 발 그림·테스트 자산을 포함할 수 있다. 판매 ZIP 최적화 전에 포함 목록과 구매 제한을 별도로 검토한다. UI만 고친 뒤 기존 판매 PCK 전체를 덮어쓰지 않는다.
6. 리포트의 집중 지수는 키 입력 활동 밀도이며 실제 집중력 진단이 아니다. 과거 데이터가 없는 날짜는 임의로 채우지 않는다.
7. 사용자의 새 업로드 요청 전에는 push/릴리스/사이트 수정하지 않는다. 같은 파일의 구현은 한 담당자만 맡고 다른 에이전트는 읽기 전용 리뷰를 한다.

### 7. Claude에 전달할 시작 메시지

> 복슬복슬메이트 Windows 타자 게임 작업을 이어서 해줘. Git 루트는 C:/Users/rlagk/Documents/바탕화면 친구, Godot 프로젝트는 games/typing-pet야. 먼저 AGENTS.md와 DESIGN.md, docs/COMBO-REPORT-HANDOFF-2026-10-14.md의 2026-11-10 시작 안내를 읽고 git status/diff를 확인해. 복슬복슬펫 폴더의 말랑친구 v2 작업과 혼동하지 마. 발 타자와 윙크는 취소됐고, 선물+APM/활동은 하단 중앙 묶음, 게이지는 초록/노랑/빨강이 최종 상태야. 기존 미커밋 작업을 보존하고, 아직 새 수정 요청이 없으면 현재 상태와 남은 검수부터 알려줘. 배포·저장 초기화는 하지 마.

---

# 2026-10-14 구현 이력 (위 최신 요약 우선)

- 위젯: COMBO → APM → 활동 시간 → 설정/선물. COMBO는 최근 60초 키 입력 수(1초 버킷), APM은 기존 키+마우스 지수 추정 유지.
- 30/90/180/300타 단계 상승마다 달성 1회. 마우스 클릭, 키 자동 반복, 단독 보조키는 COMBO 제외. 60초 집계이므로 입력 중단 후 값이 점차 만료된다. 일시정지·연결 끊김·절전 복귀에는 현재 COMBO 초기화.
- 단계별 타자 프레임 재생 간격 0.22~0.18초. 작은 점/하트/별/별과 링 효과. 캐릭터·키보드 위치와 크기는 고정. 설정의 효과 끄기 적용.
- 설정 리포트 탭: 오늘 요약/24시간별 타자·COMBO 달성·집중 지속 지수, 이번 주/지난주 요일별 활동 분·타자·달성·지수.
- 집중 지속 지수 = 입력 후 10초 이내 활동 밀리초 / 입력 발생 분수 × 60000 × 100, 0~100 제한. 실제 집중력/생산성 평가가 아님. 읽기·생각·마우스 작업 미포함.
- 기존 저장에 typing_report 추가. PC 현지 날짜 기준, 370일 보관. 이전 누적 수치를 날짜별 기록으로 조작하지 않음. 일/시간 경계의 일부 샘플(최대 2초)은 넘겨서 적립하지 않음.
- 입력 도우미 프로토콜 token:전체입력:키입력으로 확장. 구버전 2필드도 수용하지만 COMBO는 추가 적립하지 않음. 배포 시 새 EXE 동봉 필수. 문자열/키 식별정보 저장 없음.
- 검사: tests/check.gd, tests/combo_report.gd 통과. 60초 이동 집계, 마우스 분리 UDP, 일시정지·절전, 날짜 변경, JSON 복원, 헤더/글자 크기/리포트 렌더 확인.
- 현재 로컬 개발 버전. GitHub/사이트/판매 ZIP 미배포.

## 2026-10-14 후속 · 5초 타이머 / 위아래 배치
- COMBO는 최근 60초 집계를 유지하되 키 입력이 5초 끊기면 버킷·단계 초기화. 새 키 입력으로 타이머 충전. 마우스는 타이머 충전하지 않음.
- 위: COMBO + 5초 타이머 + 설정/선물. 가운데 동물/불빛. 아래 별도 활동 창: APM/활동 시간. 이동·배율·화면 경계 계산에 하단 창 포함.
- 단계별 하트/별/링에 타건 물결과 NICE/GREAT/AMAZING/SUPER 상승 문구 추가. 몸체/키보드 확대·축소 없음.
- 검사: 4999ms 유지/5000ms 초기화/5001ms 재시작, 네이티브 헤더/하단 렌더, 창 배치 통과. 로컬 변경만 반영.

## COMBO 이미지 효과 v2
- 내장 image_gen으로 2x2 투명 아틀라스 생성. assets/combo-v2/PROMPT.md에 프롬프트, source.png에 원본, effect-0~3.png에 256px 런타임 셀 저장. 신규 생성, 알파 유지.
- 하트·유성은 양옆에서 상승, 단계 상승 장식은 몸체 뒤에서 등장/확대/사라짐. 전경 입자 최대 12개로 제한. 큰 NICE/GREAT/AMAZING/SUPER 문구가 단계별로 커지며 튀어 오름.
- COMBO 헤더 글자도 단계별 18~24px 기본 크기 증가 + 단계 상승 팝. 사용자 글씨 크기 배율 적용.
- 16종 공통 기존 3장 타자 프레임 재생 간격 0.26/0.24/0.21/0.18/0.15초. 상체 좌우 최대 2.8px, 상하 2.5px 리듬을 연속 UV 이동으로 적용; UV y>=.73 키보드는 이동하지 않음. 액세서리 위치도 상체 이동량에 동기화. 프레임별 신규 동물 그림 생성은 아님.
- 타자 중단 시 부드럽게 중립으로 복귀. 5초 초기화 유지. 효과 끄기 적용. 네이티브 최고 단계 캡처/이미지 로드/헤더 크기/상체 이동 검사 통과. 로컬 전용, 미배포.

## 큰 COMBO 숫자 타건 애니메이션
- 사용자 제공 ChiikawaDesktop-1.5.0-win/resources/app.asar의 hud.js/overlay.css를 읽어 매 키 숫자 팝, 외곽선/그림자, 단계별 색상/버스트 동작 참고. 외부 캐릭터·자산은 가져오지 않음. Godot 네이티브 combo_number.gd로 구현.
- 기존 한 줄 COMBO 라벨 대신 큰 숫자 + 작은 COMBO 캡션. 기본 40px에서 단계별 증가, 키 입력마다 30% 팝 후 0.24초 반동, 외곽선/아래 그림자/잔상. 최고 단계 순환 색상. 창에 맞춰 긴 숫자 폭 제한.
- 헤더 높이와 전체 창 배치 재계산. 설정/선물은 동물 위, APM/활동은 아래 유지.
- 렌더 검증: 7콤보에서도 입력 직후와 0.25초 후 픽셀이 다름, 다음 키에서 팝 재시작 확인. 기존 타이머/기록/UI 검사 통과. 로컬 반영.

## Compact transparent HUD revision
- Removed full header/footer rectangle backgrounds and separator; kept opaque settings/gift button fills in the primary native window for hit surfaces.
- Header 162 -> 116 px, footer 58 -> 26 px. APM/activity share one row. Whole footprint at 1x: 458 -> 362 px; animal image remains 200 px.
- Input tiles changed to six-pixel dots, with no tray background. Combo pop retained with 28–36 px baseline and 52 px animation cap; minimum normal text remains 12 px.
- Native Godot render test passed at text scales .9, 1, 1.3. Transparent corner alpha, opaque button interior, footer alpha, footprint, combo key pop and existing report checks passed. Screenshots inspected. Native physical mouse clicking was not automated in this pass; existing primary-window handler and deferred button actions retained.
- Local development change only; no release or site deployment.

## Expressions and icon-only HUD follow-up
- Settings button hidden; right-click animal/header/footer opens existing settings. Gift reduced to 36x30 icon with badge. Tutorial now mentions right-click.
- COMBO caption above numeric pop. Footer remains APM/activity.
- Added species-specific eye anchors measured from the 16 original images. Runtime shader compresses/curves original eye pixels for mild focus, squint, wink, happy squint by tier, blending back at timeout. These are procedural expressions, not newly generated illustration frames.
- Upper-body sway/bob now differs by tier (1–4.5px) and decays over the timeout rather than abruptly stopping at 1.5sec. Original 3 typing cels remain in use.
- Removed native silhouette polygon (it clips rendered movement as well as input). Added 16px transparent padding around the 220x216 logical animal canvas; resulting viewport252x248, footprint394 at1x. Sprite remains200px; keyboard fixed. Transparent OS window uses alpha hit surfaces.
- Native renderer: combo_report passed; expressions test rendered all16 species, inspected sheet. Right-click handler opens settings and gift signal opens rewards verified in test app. No physical mouse automation in this pass. No release upload.

## Rhythm feedback / tighter HUD
- Removed asymmetric wink; all tiers now use symmetric subtle eyes (.18/.45/.35/.45). Increased tiered bob amplitude up to6px; keyboard stays fixed.
- GOOD/GREAT/PERFECT text pops on continued keyboard input, throttled550ms, fades650ms. It is combo-stage feedback, not musical timing accuracy scoring. Disabled effects clears judgment.
- Header116 ->74px. Gift icon moved beside number. Footprint394 ->352 at1x; render padding retained. Numeric/judgment text tracking reduced1.2px; number cap40 to keep caption above without overlap at large text sizes.
- Native combo_report and expressions tests passed, rendered header/PERFECT inspected, verified symmetric eyes plus repeated judgment/fade and right-click settings/gift handlers. Local only.

## Active poses + central layout
- Built-in image_gen created4 transparent atlases,16 animals x3 poses: feet typing, reclining typing, raised-arms cheer. Original group atlases, prompts, row segmentation metadata retained under assets/combo-actions-v1. tests/import_actions.gd extracts48 cels and aligns keyboard baseline/width with height safety limit.
- These are THREE illustrated key poses per species, not a generated full frame sequence. Runtime shader adds alternating paw/foot motion and bob;180ms crossfades enter/exit; cheer1.4sec, other actions3sec, cooldown9sec. Tier1 cheer, tier2 feet, tier3 recline, tier4 cheer; continued typing rotates actions. Timeout returns to default. Existing accessories fade during special poses to avoid misplaced hats; pose-specific accessory anchors remain future work.
- Gift uses its own transparent native window on animal right. Header caption/number regain full centered width. APM/activity stacked centrally. Shared center validated at zoom .7,1,1.5. Base footprint292x334; padded animal unchanged252x248.
- combo_report + actions render tests passed;48-pose contact sheet and combined actual viewport composition inspected. tests/actions.gd validates assets, activation, reset and shared center. Physical pointer testing not automated. No publish.

## Remove foot typing / footer gift / keyboard feedback
- Foot typing (action0) is no longer selected at any tier or repeat; retained source art only. Recline and cheer remain.
- Gift moved to left of centered APM/activity block, same footer height. Removed right-side footprint reserve (base width292 ->252).
- Eight dots replaced by14x12 keycaps, neutral raised resting style. Keyboard input lights/depresses keys with320ms decay; mouse-only input no longer triggers them.
- combo_report and actions passed.32 active poses, all-tier no-foot selection, keyboard-vs-mouse feedback, gift alignment and3 zoom center checks passed. Combined viewport screenshot inspected. Local only.

## Larger combo / tighter text spacing
- Combo numeric baseline font24–32 ->44–52px, animated cap56px. COMBO caption baseline18, numeric baseline60, timer66: uses existing compact header rather than expanding it. Reduced vertical jump to preserve separation at peak pop.
- Native combo_report test passed; large-text300 rendered and inspected. Local only.

## Gauge midpoint + grouped footer
- Timer green >=65%, yellow30–65%, muted red <30% remaining.
- Footer measures text and centers the whole gift +8px gap + APM/activity stack as one group. Gift vertical center matches34px information stack. Long status stays bounded to footer.
- Color thresholds, combo_report, active poses and alignment tests passed; composite rendered layout inspected. Local only.
