# 사막여우 행동 이식 3차 — candidate11 준비·검증 완료, 정합 예외 6포즈

- 완료: 2026-11-18 00:22 KST, 약 16분. 설치 PCK·실제 플레이 저장·커밋 변경 없음.
- 후보(이 문서 기준): deployment11/DesktopFriends.candidate11.pck
- before SHA256: 46712bdbb017adfa5faaea1aa7db542f0489b36b6cc6fb6ddb5422caef740e32
- candidate SHA256: 4dae8f21275d3a26f2d725a3c0ead0020015f12fd74a72e2a3925939d9dfeb74
- 설치 스크립트: ../install_prepared11.py. 기본 실행은 읽기 전용 검사; --apply는 수동 설치용이며 이 세션에서는 실행하지 않음.
- 지정 OUTPUT: C:/Users/rlagk/Documents/복슬복슬펫/output/v1-fennec-actions11-20261118. 현재 쓰기 허용 범위 밖이므로 세션에서 미작성; 후보는 위 작업 폴더 경로에 보관.

## 은행 및 공유 상황
|시트|공유 상황|시간·형식|
|look|look, inspect, ball_ready, react inspect/anticipate|2.8초, S16|
|sniff|sniff, 기존 물그릇 drink/water의 sniff 라우트|2.4초, S16|
|wave|greet, askplay, react greet/askplay|2.4초, S16|
|stretch|stretch|2.8초, S16|
|groom|groom|2.8초, S16|
|rub|rub|2.8초, S16|
|toy|prop_use plant/acorn|3.2초, S16|
|rest|relax, 나머지 prop_use|3.6초, S16; 장기 휴식에서 일어나는 키 제외|
|stumble|silly/stumble|설치본 2.8초, 60칸; 키 0/15/30/40/50/59|
|sneeze|silly/sneeze|2.4초, 60칸; 키 0/12/24/36/48/59|
- S: assets/species-v3/fox/{adult,baby}-<action>.png, 4096×256, 16열, 0·15 idle, 3/6/9/12 원본 키, manifest anchors/root/count/columns/duration 포함.
- slapstick: assets/slapstick-varco-v1/fox/{adult,baby}-{stumble,sneeze}.png, 2048²·8열·60칸 및 {adult,baby}.json.
- 성체·베이비는 동일 픽셀을 성장 배율로 공유. 기준 높이 197, root=(128,232), walk5 발바닥선·눈 중점 x 유지.
- 눈 간격을 그대로 확대하면 256칸에서 전신이 잘리는 6포즈는 투영/크기 예외: look BL=.455, sniff 4포즈=.455, stumble TR=.475 배율. 이 6포즈는 수치상 동일 눈 간격을 충족한다고 주장하지 않음. validation.json registration_exceptions에 실측 기록.
- stretch BL 귀끝은 원본 y=505부터, stumble TL 귀끝은 x=517까지 이어짐. 칸 추출 범위를 16px 확장하여 원래 픽셀을 복구; 새로 그리지 않았고 추출 후 원본 경계 잘림 0.
- 분리 성분 제거 픽셀(각 TL/TR/BL/BR): {"look":[0,0,0,0],"sniff":[0,0,388,524],"wave":[0,0,0,129],"stretch":[141,0,0,0],"groom":[0,0,0,0],"rub":[0,0,0,0],"toy":[0,0,0,0],"rest":[0,0,0,0],"stumble":[0,356,3,0],"sneeze":[0,0,0,0]}.
- 일반 RIFE v4.6 + 단조 순서의 깨끗한 프레임 선택. stretch 7→6, toy 5→6·7→8 시각 홀드. 모든 시트 동일 그림 연속 최대 2칸, 고스트 검사 최대 20px 이하, 4키·idle 끝점 픽셀 일치.

## 코드 근거·변경 파일
- scripts/generated_species_art.gd:37,114,173,210 — 새 S 은행 허용, rest 휴식/기상 분리; 기존 공유 action_for 경로 재사용.
- scripts/desktop_pet_view.gd:324 — 새 S 8행동과 silly 최종 표시 허용.
- scripts/slapstick.gd:33,37,53 — fox idle 우회 제거 및 PNG 직접 로드. prepare_patch11.py:31에서 설치본에 sample.index만 추가.
- 작업 폴더의 별도 미설치 stumble 4.8초/쿨다운 변경은 후보에 넣지 않음. 설치본의 2.8초·기존 쿨다운 유지. 해당 작업 파일의 다른 변경은 보존.
- 위 런타임 3파일, fox PNG 20개·JSON 3개, actions/*11.py·render_actions11.gd, tests/fennec_actions11{,_previous,_hold}_test.gd 추가/변경.
- 총 26개 리소스 패치. 그 외 설치본 리소스 SHA 불변; 다른 종 이미지 변경 0. 이전 fox 원본은 build3/before/에 보존.

## 검수·검사
- review_<action>.png 10개: 전체 몸 2배·번호·바닥선. render_all.png: 실제 GPU 렌더에서 행동별 성체 4키 + 베이비 4키, 총 80개 대표 포즈.
- GPU 전체 740프레임: 설치 PCK 복사본+패치, Godot 4.7.2 SubViewport/OpenGL RTX 3070, 별도 APPDATA. 대표 4프레임이 실제 원본 키 픽셀인지 해시 검증.
- 새 행동/공유 경로 830 checks PASS; 1차 회귀 554 PASS; 2차 들기·버둥·어지럼 330 PASS; 놓기 경계 50 cases PASS; 걷기 32은행·100,663 checks PASS; GPU PASS.
- validation.json=PASS, visual-review.json=PASS, install_prepared11.py 기본 preflight=PASS, git diff --check 오류 없음. 후보·소스·입력·검수물 해시 고정.
- 검사하지 않음: --apply 실제 설치/롤백, 실제 네이티브 창 수동 조작·다중 DPI/모니터·모든 의상. home-v2 등 아직 이식하지 않은 은행은 기존 idle 대체 유지.
- Godot 공통 root certificate store 경고만 있었고 최종 SCRIPT ERROR/Parse Error 없음.
