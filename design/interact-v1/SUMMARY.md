# candidate20 상호작용 수정 후보 — 검토 및 read-only preflight 통과

## 결과
- 설치/--apply/배포는 실행하지 않았다. 설치본·animal-packs·사용자 저장은 변경하지 않았다.
- 후보 SHA256: `99573dfafcd493a056109af997c5bcee1728f9b40c4015b99dc20f94074ce7f0`.
- 설치 기준선 SHA256: `12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379`.
- 기준선은 지정 설치 PCK의 추출본이다. 저장소 runtime 소스는 사용하지 않았다.
- 기존 runtime 3개 수정 + player_interaction.gd 신규 1개. 다른 951개 PCK 항목과 모든 animal-pack SHA 동일.
- 핵심 테스트 177개 + 수정 검증 1,262개 = **1,439 checks PASS**.
- 원본 23 suite를 기준선/후보에 전부 실행. 마지막 경계 수치 보정 후에는 이번 세션의 동일 SHA 기준선 기록과 후보23 suite 전체를 다시 비교했다. 명시적 허용 2건 외 신규 차이 0. 회귀 gate PASS.
- 변형 0 GPU 렌더 32/32 픽셀 완전 동일. 설치 안전시험 8/8, 허용 목록 변조 검사 12/12 PASS.
- 최종 read-only preflight 결과는 preflight-report.json/preflight.log. 실제 적용은 하지 않는다.

## 마지막 2건 수정: 스쳐 지나감과 미리보기
- 깜짝 반응은 빠른 **진입**이 아니라 **이탈 순간**에만 발생한다. 동일한 빠르기 조건(max(900px/s, 몸 폭×9/s))을 유지하고 진입→이탈 시간이0.35초 이하이며 그 사이 버튼을 누르지 않아야 한다. 쿨다운20초는 유지했다.
- 일반 진입은 이전 샘플도 빠른 외부 접근이었어야 준비된다. 단독 밖→안 점프에는 반응하지 않는다. 정지/감속,0.35초 초과 체류, 제외 상태, 버튼 누름은 준비 상태를 취소한다. 버튼은 OS 상태뿐 아니라 입력 이벤트에서도 기록해 두 샘플 사이에 눌렀다 놓은 경우도 제외한다.
- 낮은 Hz의 밖→밖 전체 통과는 선분–원 교차로 진입·이탈 위치를 구하고 해당 비율로 시간을 보간한다. cursor_valid=false인 첫 샘플,2000px 초과 점프,delta≤0은 무시한다. 접선으로 닿기만 하는 경우도 통과로 취급하지 않는다.
- 원의 포함 판정과 교차 계산은 동일한0.001px 경계 오차를 사용하며, 경계 바로 바깥에 떨어지는 샘플도 세 Hz에서 검사했다. 준비된 동안 원의 중심/반경을 고정해 그림 반전이나 idle 변화가 경계를 움직여 가짜 이탈을 만들지 않게 했다.
- 30/60/144Hz에서 접근 후 클릭, 중간 버튼 이벤트, 샘플 사이 버튼, 진입 후 정지/감속, 순간이동,2000px 초과 점프,시간 초과는 미발동; 연속 통과/한 샘플 전체 통과는 발동;20초 쿨다운 후 재발동을 검사했다. 별도로16종×두 연령×세 Hz=96조합에서 통과1회씩을 확인했다.
- 미리보기의 장면 간 커서는100px/s로 이동한다. 마지막 눈맞춤은6초 동안 커서가 왼쪽→오른쪽→왼쪽으로 천천히 이동하며8종 모두 facing±1을 보여 준다. 자동 깜짝 반응은8종 전부0회이다.
- 인사 종료 뒤 정지는 약1.3초이다. 런타임 클릭 이력을 임의로 초기화하지 않기 위해 실제 입력 시뮬레이션의6.5~8.5초 정지 구간2초만 영상 편집에서 제외했다. 나머지는60Hz 실제 입력/12fps 캡처 그대로다.

## 수정 내용과 근거
1. **기울임 부호**: 화면 좌표계에서 y가 작은 머리가 +lean 방향으로 가도록 shear y열의 x를 `-lean`으로 수정했다. 실제 Sprite2D transform으로 머리 점의 화면 x 변위를 검사했다. 16종×성체/새끼×facing±1×양방향 모두 손/커서 방향과 일치한다.
2. **기존 hover 복원**: update_hover의 hello 큐, hover_left=1.2, hover_cooldown=5, hover_age/was_hovered 본문을 보존했다. 옛 facing 변경 3줄만 제거하고 신규 눈맞춤만 facing을 바꾼다. legacy_hover20은 제거했다. 기본 호출은 실제 커서를 읽고, 합성 입력은 같은 함수의 선택적 screen_point 인수로 들어간다.
3. **안정된 눈맞춤**: 방향 판정은 가변 bounds 중심 대신 `motion.feet.x` 기준이다. dead band=max(12px, 보이는 폭×18%), facing 전환 간격 ≥0.4초. 고정 커서 5초 동안 32조합 모두 facing 변경 ≤1회. 399ms 차단/400ms 전환도 검사했다.
4. **실제 문지르기 판정**: gesture의 stroke와 누적 이동 거리 ≥6px을 함께 요구한다. 0.05px 초과 실제 이동이 있어야 stroke 모션/시계가 갱신된다. `stroked_press`는 release까지 유지한다. 따라서 20번 문지르기 release는 클릭 이력 0, angry 0이며, stationary 0.18/0.5/1.99초 누름은 pet cel 없이 클릭으로 집계된다.
5. **홀드 시계 분리**: gesture.age는 원본 그대로 두어 .18초 이후의 36→60px 거리 임계 변화가 유지된다. 문지른 적 없는 누름은 원본 gesture.age/원본 motion.advance carry_elapsed를 그대로 쓴다. 문지른 누름만 hold_age(마지막 실제 이동 이후 정지 시간)를 사용한다.
6. **오래 문지른 뒤 들어올리기**: 실제 stroke 이동마다 hold_age/carry_elapsed를 0으로 맞추고, held&&!carried에서만 advance 뒤 carry_elapsed를 hold_age에 동기화한다. 거리 drag로 바로 들면 이전 stroke 시간은 버리고 carry_elapsed=0에서 시작한다. 정지 2초로 들면 carry_elapsed≈2초이므로 기존 struggle 경계에 진입하고, 3초가 되기 전에는 낙하하지 않는다. carried 이후에는 기존 motion.advance가 시계를 계속 증가시킨다. drop/dizzy의 시간은 건드리지 않는다.
7. **타이밍 안전성 근거**: 새 시계가 적용되는 조건은 `stroked_press && pointer_grab && held && !carried`로 한정된다. 원본 drag_offset/press_screen/press_feet/feet 이동식과 STRUGGLE_HOLD_SECONDS/DROP_HOLD_SECONDS 상수는 변경하지 않았다. 30/60/144Hz의 무이동 hold/수직 drag/수평 drag/한 번의 빠른 drag를 4초씩 실행한 3,756개 상태·좌표·시계·release 기록이 기준선과 샘플별 완전 동일했다.
8. **깊은 기대기와 하트**: stroke_age≥2초에서는 target lean=±0.065, 이전에는 ±0.045. 실제 입력 간격에 따라 방향 크기가 작아지지 않도록 이동 부호를 spring target으로 쓴다. 기존 누적 14px 하트 burst를 유지하고, 2초 이후 첫 실제 이동에서 heart_sent로 큰 하트 8개를 한 번만 추가한다. 10초 연속 문지르기가 32조합 모두 실제로 도달한다.
9. **들릴 때 잔류 변형**: 정상 carry에서만 기존 lean을 smoothstep으로 최대120ms 동안 감쇠한다. 정확히0에 도달한다. drop/dizzy/struggle/가구에서는 즉시0이다. 30/60/144Hz에서 cutoff와 제외 상태를 검사했다. 새 목표 기울임이나 squash를 들린 상태에 적용하지 않는다.
10. **pet cel 시간 유지**: pet cel은 기존 motion.elapsed를 사용해 계속 재생한다. 100ms 손 정지에는 유지하고, 마지막 실제 이동 후 600ms 초과 정지 시 idle로 복귀한다. 10초 입력에서 각 조합 cel 3개 이상, 실제 미리보기 8종에서는 모두 16개 cel을 확인했다.
11. **공통 변형/복귀**: 발 밑 수평선을 고정하는 shear, 스쿼시≤4%, 기울임≤약4도. OutfitLayer가 동일 sprite.transform을 사용한다. refresh에서 skew를 0으로 초기화해 원상 복귀한다. 32조합×양방향의 실제 sole line 고정과 변형0 픽셀 동일을 검사했다.

## 클릭 우선순위와 보상
- 실제 stroke release는 부위/더블/연속 클릭 모두 제외한다. 기존 release_pointer→pet() 반응만 남기고 lean이 부드럽게 돌아온다.
- 탭 우선순위: 4초 안8회 angry(2초) > 1.5초 안4회 happy > 0.35초 안 비중복2회 wave > 머리/배/뒤쪽 반응.
- double은 burst 이력을 소비하지 않고, 8회 angry는 이력을 비운다. 경계 시간은 포함한다.
- 새 모듈은 bonded/speak/save를 호출하지 않는다. pet()의 기존2.2초 보상 cooldown과 저장 스키마를 보존했다.
- 기존 승인 cel/표정만 사용하며 새 동물 그림/걷기/팔레트/의상 shader/SetWindowRgn은 변경하지 않았다.

## 회귀 게이트의 정확한 허용 범위
- 원본 tests/pointer_carry_stability_test.gd는 그대로다. pointer_carry_stability20_test.gd는 **action!=idle → action!=pet 한 조건만** 바꾼 사본이며 다른 assertion/입력/해제 로직은 동일하다.
- 원본 후보 로그의 `pre-lift rub replaced calibrated pose` 첫8개 메시지(0/0~3/2), failures=32 요약 및 이에 따른 종료코드0→1만 허용한다. summary의 samples/크기/이동/커서 수치는 기준선과 동일해야 한다.
- 원본 fixture가 실패 메시지를 처음8개만 출력하므로, 보완 사본의 failures=0과 원본 기준선과 동일한 진단도 반드시 함께 확인한다. 보완 사본은 11,520샘플 모든 assertion failures=0, 종료코드0이다.
- 보완 사본에도 기준선에 있던 cozy_ui의 해제된 lambda 오류가 나온다. 이 기존 오류를 숨기거나 raw `passed=true`로 바꾸지 않는다. validation.json의 `assertions_passed_with_identical_baseline_diagnostics`로 구분했다.
- furniture_placement_test는 정확히 `ERROR: 9 resources still in use at exit (run with --verbose for details).` → 같은 문장의10만 허용한다. window_seat 오류 등 나머지 메시지는 기준선과 같아야 한다.
- 원본 23 suite의 raw PASS는 양쪽16/23이다. 기준선 동일 실패5개와 위 명시적 허용2개 외 신규 실패는 없다. idle19_test는 양쪽4,446 checks PASS, smooth18/walk도 양쪽 PASS, 비idle/최초 texture 차이0.
- 추가/누락/중복 오류, 실패수33, 리소스수11 등12개 변조 사례가 모두 차단됐다. install_prepared20.py도 같은 evaluate 함수를 통해 로그/허용 목록을 다시 대조한다.

## 실제 입력 미리보기
- render_input20.gd: begin_pointer/move_pointer/release_pointer → advance_frame → 실제 DesktopPetView/OutfitLayer/OpenGL SubViewport 렌더.
- 8종 각각60Hz로18.5초 진행, 5프레임마다 캡처(12fps). 1,776개 렌더 이미지에서 정지 구간을 편집해 GIF/WebP 각각198프레임(16.5초) 생성.
- 순서: 3초 쓰다듬기 → 배 클릭 → 더블클릭 → 8연타 삐짐 → 커서 눈맞춤. 더블클릭 이력이8연타에 섞이지 않도록 시뮬레이션 시간은 유지하되, 인사가 끝난 뒤 영상의 정지는1.3초로 줄였다.
- 손/커서는 작은 주황 점으로 렌더한다. 실제 펫 주변을2배 확대 crop해 배치하고, 말풍선이 잘리지 않도록 위쪽 여백을 확보했다. 영어 장면 라벨을 넣었다.
- 애니메이션은 pose 상태를 직접 설정하지 않는다. 초기 종/성장/자율행동 비활성화 외에는 시간순 입력만 사용한다. replay 전용 override는 OS 커서/입력영역 부작용을 제거하고 합성 커서 위치를 전달한다.
- input-renders/input-evidence.json에 매 캡처의 시간/좌표/cel/phase/lean/facing/클릭 수/하트 수/깜짝 횟수 기록. input-preview-checks.json으로8종 모두 wave/angry/gaze/16 pet cels/추가하트1회/문지르기 클릭0/깜짝0/눈맞춤 양방향 확인.
- 최종 GIF/WebP를 디코딩한 다섯 장면과 눈맞춤의 좌·우·좌 프레임과 종별/의상 시트를 직접 열었다. 방향, 말풍선 경계, 이중 외곽선, 옷 분리에서 뚜렷한 이상을 보지 못했다. 작은 원화 자체의 픽셀감은2배 확대에서 그대로 보인다.

## 산출물과 재현
- 후보: candidate20.pck. 변경 코드: resources/scripts/*.gd. 설치 추출 원본: baseline/. 이전 후보: revisions/.
- 빌드: 지정 Python `-X utf8 -B build20.py`.
- 전체 회귀/핵심/타이밍: `run20.py`, 허용 목록 변조 검증: `verify_gate20.py`, 설치 안전시험: `test_installer20.py`.
- 실제 입력 미리보기: `render_input20.py` → `compose_input20.py`. 정적 시트: `render20.py` → `compose_static20.py`. zero 비교: `render_zero.py` → `verify_revision_artifacts20.py`.
- 최종 증거 봉인과 기본 read-only preflight: `finalize20.py`. 실제 --apply는 실행하지 않는다.
- install_prepared20.py는 기존의 기준선/용량/프로세스/백업 충돌 검사, rollback 선행 생성, PCK→LATEST→격리 검사, 실패 자동 복구를 유지한다. 백업 목적지는 output/v1-interact20-20261201/이다.
- 모든 Godot --path 및 APPDATA/LOCALAPPDATA는 작업 폴더 안이다. 저장소 --import, git, 네트워크, 프로세스 종료, 파일 삭제를 실행하지 않았다.

## 검사하지 않은 항목
- 실제 설치/--apply/배포, 실제 사용자 저장으로 플레이, Windows 실마우스·DPI·다중모니터의 장시간 확인.
- wave 자산을 인위적으로 제거한 fallback 시험, 실제로5분 기다리는 자동 인사 실기기 시험.
- 서로 다른 승인 cel 자체의 발 모양/위치 차이까지0.5px로 제한하는 검사는 하지 않았다. 추가 변형의 sole line 고정과 복귀를 검증한 것이며 기존 원화는 변경하지 않았다.
- 원본 suite에 이미 존재하는 UI lambda/furniture/save fixture 오류 자체의 수정은 범위 밖으로 보존했다.
