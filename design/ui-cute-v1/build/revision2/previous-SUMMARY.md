# UI cute v1 candidate14 — 구현/검수 결과
결론: UI 후보 생성. 기존 21개 회귀 중 14개 통과, 7개는 원본 설치 PCK에서도 실패/시간 초과. 전체 테스트 통과 조건은 미충족하므로 설치 preflight/--apply는 차단한다.
- 기준 PCK: fca402a85cb47073a414c594804c79a27355336ace1c1a5a06620bf264dc008e
- 후보: e482052518e3753ea046ed80618e20ae45bad85e67b6336205029698df6d133e / candidate14.pck / 증가 3,507,232 bytes.
- 설치 폴더·사용자 저장·커밋·원격 배포 변경 없음. 다른 종/행동/저장 자원 변경 0.
- 웹 v122 cute 33개 + cozy 11개: 128px RGBA, garland 폭256; 원본 유지. Pretendard Variable/Maru Buri WOFF2 및 OFL 원문 동봉, Godot 직접 로드 검증.
- 공통 cocoa/cream/sage 테마·2px 테두리·둥근 패널·알약 버튼·스크롤바/슬라이더/체크/입력·대화상자 적용.
- 메뉴 4탭, 식사4분류, 놀이감/따라오기/안내, 성장/교감, 선택/잠금/선호, 계정/다운로드/도감/가구에 아이콘. 가랜드와 의미별 헤더 적용.
- 기존 의상 메뉴는 숨김 유지. 없는 상점/설정 기능을 새로 노출하지 않았다.
- 설치 PCK 스크립트 기준 resources/scripts/의 10개 파일만 패치. 작업 폴더 scripts/의 최신 상거래 코드는 덮지 않았다.
- main 55개/commerce_access 11개/animal_pack_manager 13개 함수 원문 일치. 각각 show_info·advance_gift_notices / begin의 UI 생성 / make_panel만 변경. pet_state PCK 원문 유지.
- 실제 게임 UI 코드를 SubViewport에 임베딩하여 전/후 17화면 렌더: before_after.png 및 build/{before,after}/*.png. after UI 검사 35개 통과.
- 시각 검수 후 가구 창 너비·대화상자 아이콘 폭·도감 시간표시 줄바꿈·가랜드 레이아웃 수정.
- install_prepared14.py: SHA/자원/품질 gate, 백업·롤백·LATEST-RUNTIME 기록·설치 후 격리 테스트 준비. v1 설치 경로 또는 Godot만 차단, v2 허용.
- 설치 도구 모의시험 4개(경로별 프로세스 차단, 임시 폴더 설치/기록, 실패 롤백, 실패 gate 거부) 통과. 실제 --apply 미실행.
- 요청 출력 경로는 수동 적용 시 output/v1-ui-cute14-20261118. 현재 설치 쓰기 금지에 따라 workspace에만 준비.
## 기존 실패 (candidate/원본에서 동일, 상세 build/test-logs)
- furniture_placement_test: window_seat fixture 없음.
- home_progression_test: 삭제된 OpenFurniture 버튼 기대.
- living_space_test: furniture ground / original layout lost.
- toy_play_test: mouse pursuit / interaction stuck.
- unlock_progression_test: 기존 pet_state에 없는 ACTION_ROUTES 참조.
- pointer_carry_stability_test: headless 70초 시간 초과.
- menu_organization_test: 도감 버튼 추가 전 버튼 수/인덱스 기대.
이 테스트를 통과시키기 위해 권한/게임플레이를 변경하거나 실패를 숨기지 않았다.
## 변경 파일
assets/ui-cute-web-v1/ 33 PNG, assets/ui-cozy-runtime-v1/ 11 PNG, assets/ui-cute-fonts/ 2폰트+2라이선스.
design/ui-cute-v1/resources/scripts/: cozy_ui,ui_icons,friend_menu,play_catalog,furniture_room,furniture_window,v1_action_album,main,commerce_access,animal_pack_manager.
design/ui-cute-v1/: 빌더·패치·렌더·검사·설치 스크립트, candidate14.pck, before_after.png, build/검증자료, SUMMARY.md.
## 검사하지 않은 항목/제한
전체 저장소 모든 테스트 실행은 아님(선정 21개 + UI 렌더 검사). 실계정 로그인/결제/다운로드 네트워크·실제 설치/복구·사용자 저장·다중 DPI/다중 모니터·장시간 플레이 미검사.
비교 그림은 실제 컨트롤을 SubViewport로 렌더한 것으로 OS 제목줄/그림자·입력 포커스의 실창 UX와 동일하다고 단정하지 않는다.
렌더 임베딩 중 native foreground 경고가 전/후 동일 발생; 실제 창 전경 전환은 별도 실기 검수 필요.

## 시각 수정 진행 (2026-11-19)
목록 40px/탭30px/보조26px 아이콘, 연한 베이지·세이지 카드, 가랜드 전체 폭 배치 작업 시작. 기준선 실패 7개는 이름만 예외 처리하지 않고 실패 원인 서명을 비교하도록 게이트 수정 예정.

진행: 40px 목록 아이콘과 왼쪽 정렬, 30px 탭·26px 보조 아이콘 렌더 확인. 가랜드는 비율 유지한 3연속 장식으로 상단 전체 폭을 채우며 별도 높이 68px 확보. 일반 액션 버튼 정렬은 유지해 기존 가구 테스트 기대와 호환시킴.
