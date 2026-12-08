# candidate21 — 펫의 먼저 요구하기 1차 후보

## 범위와 기준선
- 설치본 SHA256 `12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379`에서 다시 패치했다. candidate20의 4개 변경 파일을 이어받고 이번 요구/메뉴/저장 변경을 더했다.
- candidate20 SHA256 `99573dfafcd493a056109af997c5bcee1728f9b40c4015b99dc20f94074ce7f0`는 보존했다. 새 후보 SHA256 `e9578f81dad6d8ed9077523f399d4d480652e845ebc5d3961c846966b5fa79bc`.
- 모든 쓰기는 request21 하위. git, 네트워크, 삭제, 프로세스 종료, --import, 실제 설치/--apply를 실행하지 않았다. 테스트 저장은 각 실행의 격리 APPDATA/LOCALAPPDATA에만 쓴다.

## 이번 검토 수정
- 원인: requests.pointer_release→finish 이후 motion.pet→context_reactions.play("pet")가 reaction_words를 덮었다. View는 표정 대사를 voice_text보다 먼저 그려 기존 pet 문구가 보였다.
- pet()/bonded/2.2초 cooldown 호출은 그대로다. 요구별 성공 문구2개 중 무작위 선택,기존 release 처리 뒤 happy/voice_text/reaction_words 적용,View에서1.8초 우선 표시한다. 버둥/낙하/어지럼은 우선이며 새 pointer_begin은 표시를 해제해 평소 클릭 context를 보존한다.
- pet: 헤헤 좋아~/포근해~, more: 행복해~/최고야!, hug: 포근해~/따뜻해~, five: 짝!/나이스!, watch: 헤헤…/봐줘서 좋아, peace: 화해!/이제 괜찮아.
- 느긋 그룹의 request21 approach에만 advance_travel 입력 delta×.75. 기존 smooth stride의 age/phase와 이동 곡선을 같이 진행한다. 평소 여행/다른 성격/걷기 자산은 불변. 16종×2연령×3Hz에서 대조군을 .75시간 진행한 좌표/걷기 위상과 비교했다.
- pet 충족 후 같은 누름에1.2초 deadline을 부여하고 기존 감쇠 스프링 목표를±.065로 둔다. 계속 문지르면 유지,손을 떼면 목표 해제 후 기존 스프링으로 정확히0에 복귀한다. carry/struggle 제외 규칙은 그대로다.
- 추가 검사는 실제6종 충족 입력 뒤 두 문구 필드/표시,평소 단일 클릭 복귀,모든 성격의 무작위 범위/선택지 도달,30/60/144Hz의 기대기와 속도/위상을 포함한다.
- 이번 수정으로 gate 허용 목록을 늘리지 않았다. 기존 승인된 정확한 pointer 계약 차이와 resource9→11만 유지한다.
- 최종 GIF의240/246프레임을 직접 디코딩해 하이파이브 성공 "짝!"을 확인했다. 최종 WebP의6종 성공 장면도 확인했고,8종×6요구 모두 허용 성공 문구가 실제 표시됐음을 입력 증거로 검사했다. GIF414/WebP402프레임,각36초. 안긴 장면의 크롭을 올려 말풍선 전체를 보존했다.
- 마지막 전체 회귀 gate PASS,상호작용 기존 검사 PASS,요구 검사66,652 PASS,비활성 requests21 메타데이터를 실제로 부착한 zero32/32 픽셀 동일. 봉인 후 기본 read-only preflight를 재실행한다.

## 구현과 우선순위
- `pet_requests.gd`: notice(.8초) → 기존 visit/advance_travel → wait(8/12/16초, 새끼 ×.8) → 결과. 조르기는 최초/중간 각 한 번이다. 무시해도 점수를 차감하지 않는다.
- 쓰다듬기: 실제 이동 stroke 누적1초. 더 해줘: 1.5초 이상 stroke release 이후 다음 tick에 시작,4초 대기,최대2회 후60초 쿨다운.
- 안아줘: 교감6부터, 실제 move_pointer가 drag를 인식하면8초 보호. 매 advance 직전 보호된 delta만 carry_elapsed에서 상쇄하고 기존 advance가 더하게 한다. 보호 경계를 걸치는 프레임은 초과 시간만 남는다. 보호 중 release는 set_down context + 작은 기존 착지 변형이며 낙하/어지럼을 만들지 않는다. 보호가 없으면 들기 시계와 원래 입력 분기를 건드리지 않는다.
- 하이파이브: 교감3부터, 종/연령별 기존 wave anchor에서 hand.y가 가장 작은 cel을 고정한다. 자료가 없으면 기존 wave 재생. 요구 중 클릭1회도 충족한다.
- 나 좀 봐줘: 제자리 wave/작은 스쿼시, 실제 visible_pet_bounds 위 커서2초로 충족. 화해: 연타 angry 종료 후 시작,2.5초마다 .35초 돌아보고20초 후 조용히 종료.
- 욕구(배고픔48/목마름45/졸림35 미만) > 직접 입력/메뉴/먹이 > 요구. 기존 attention initiative는 새 pet 요청으로 연결한다. 직접 입력은 이동을 중단하며, 충족되지 않은 요청은 release 때 취소한다.
- 요구 시작 시 기존 hover 인사 큐를 비우고, 요구 진행 중에는 새 hello 큐 삽입만 막는다. 요구 없는 hover 본문은 보존한다. 실제 시안에서 hello 대사가 요구 문구를 덮는 문제를 발견해 보정했다.
- 메뉴/데코/feeding/공/먹기/마시기/수면/휴식/가구/집/소품/slapstick/personality/social/들기/낙하/어지럼/resting에서는 능동 시작 금지. 커서60초 미이동이면 보류.
- 자주90~180초,보통180~360초,가끔480~900초. 애교 빈도×1.3,새끼×1.25. 끄기는 능동과 화해를 끄되 더 해줘는 유지한다. 능동2회 무시하면900초 쉰다.
- 새침은 이동 생략,고슴도치는 반거리,애교는 펫 폭.6,기타는.9 간격에서 멈춘다. 장난 그룹은 high-five 선택 가중치2배. 느긋 그룹 대기16초,느긋/수줍음 스쿼시는 작다.
- 새 영구 필드는 `request_frequency` 하나. 없음/이상값은 normal. 메뉴 id940,선택941~944. 기존 UI의 선택 체크 아이콘을 사용한다.
- 성공 자체는 bonded/경험치/저장을 호출하지 않는다. 기존 입력의 pet()와2.2초 쿨다운만 보상을 준다. 기존 그림·옷·걷기 자산은 변경하지 않았다.

## 검증 기록
- request21_test: 66,567 checks PASS; request21_policy_test:85 checks PASS (총66,652). 실제 begin/move/release 경로,16종×2연령×30/60/144Hz,6종 충족,보호7초와8초 이후 재시작,정책/저장 호환/보상 검증. 기대기1.2초 직전/직후 경계도 포함한다.
- `validation.json`: 설치본23 suite와 후보23 suite,기존 interact20 두 suite,보완 pointer suite,3,756개 원본 입력 타이밍 샘플 비교. 최종 상태는 이 파일을 기준으로 한다.
- 기존 pointer의 stroke→idle 과거 계약 허용은 candidate20과 동일하다. furniture_placement의 정확한 종료 문장 `ERROR: 9 resources still in use at exit (run with --verbose for details).` → 같은 문장의11만 추가 허용한다. candidate20의10에서 pet_requests 스크립트 참조1개가 추가됐다. 나머지 진단/종료코드는 동일해야 한다.
- menu_organization의 section action count와 기존 index -1 오류는 설치본에도 같은 메시지로 존재한다. 신규 허용 항목을 만들지 않았다. 이 원본 suite 자체가 깨끗하게 통과했다고 주장하지 않는다.
- idle19/smooth18/walk_gait,zero32조합 결과는 validation.json/zero-results.json에 기록한다. zero는 실제 OpenGL 픽셀 비교다.
- `request_preview.gif/.webp`: 8종×6장면,60Hz 실제 입력,12fps,3,456 원본 프레임→432 합성 프레임. 한국어는 runtime say에 전달한 문구 그대로 표시한다. 커서 점,안긴 상태 포함. menu는 실제 FriendMenu 하위 메뉴 렌더다.
- 동일한 연속 프레임을 합친 최종 GIF/WebP 프레임 수는 visual-review.json에 기록한다. 디코딩한 최종 파일과 원본 시안/메뉴를 직접 열어 문구·들기·방향·깨짐·체크 표시를 확인했다.
- 설치 준비: 기존 installer의 프로세스/해시/용량/백업 충돌 검사,백업→rollback.py→PCK→LATEST→격리 검사→실패 자동 복구 구조를 보존했다. 백업 경로는 `output/v1-request21-20261203/`. 실행한 것은 기본 read-only preflight뿐이다.

## 미구현·미검사 및 검토 주의
- 대사 충돌 수정 후 전체 게이트를 다시 실행하면서 요청된25분 작업 제한을 초과했다.
- 안전한 기존 전체화면/타이핑 감지 수단은 연결하지 않았다. 커서 무활동 기준만 적용한다.
- 이전 미완료였던 깊은 기대기1.2초 유지와 느긋 그룹의 요구 접근0.75배를 이번 수정에서 구현·검증했다.
- 새침/수줍음 문구를 요구별2개 무작위 목록으로 바꿨다. 다른 성격은3개 목록이다. 모든 종·연령에서 선택 범위와 모든 선택지 도달을 검사했다.
- 실제 설치/rollback,사용자 저장,실제 OS마우스/다중 모니터/DPI/장시간3~15분 실시간 대기는 미검사다. 실제 설치 안전장치의 이번 버전 장애 주입 재검증은 하지 않았다.
- 이번 후보는 요청한 세부 수정4건을 반영한 검토용이다. preflight PASS는 봉인된 검사 결과와 설치 전조건 확인이며 모든 미검사 항목의 완료를 뜻하지 않는다.
