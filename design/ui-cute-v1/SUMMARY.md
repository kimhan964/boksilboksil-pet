# UI cute candidate14 — 시각 수정 결과
결론: 후보 재빌드 / 게이트 PASS. 기존 21개 중 14개 통과, 기준선 동일 실패 7개, 신규 실패 0개.
- 기준 설치 SHA: fca402a85cb47073a414c594804c79a27355336ace1c1a5a06620bf264dc008e
- 최종 후보 SHA: 4e1771daf27401cf47db62285b097758935bb9f8b4c05b364431b023e7a7d110
- PCK 증가: 3,509,568 bytes. 설치 PCK/사용자 저장/다른 종 자원/커밋 변경 없음.
## 시각 변경
- 목록 아이콘 40px(그림 유효 영역 약36px), 왼쪽 아이콘+왼쪽 글자 카드 배치. 식사4분류·놀이/따라오기/안내에 적용.
- 탭30px, 머리말 성장/교감26px, 닫기·하단26px. 일반 소형 동작 버튼은 기존 중앙 정렬 유지.
- 카드 #fffefb / 연베이지 #e6d9c6 / hover·선택 #e3f0e5 + #b9d3bd / 얕은 그림자.
- Godot StyleBoxFlat 테두리는 정수폭이므로 일반 카드 1px + 1.5px AA로 부드러운 가장자리 구현. 바깥 메뉴는 #cbb8a3 2px.
- 가랜드를 높이40px 비율 유지 타일로 패널 폭에 반복. 위6px·헤더 간격6px, 대화상자 본문 위96px로 축소.
- before_after.png: 실제 게임 코드 전/후17화면. after_zoom.png: 메뉴4탭·식탁분류·가구·계정7장, 원본 해상도 한 줄(축소 없음).
## 검증 및 설치 준비
- 실제 SubViewport UI 검사 52개 통과. 권한/다운로드/메인 보호 함수79개 원문 일치, 다른 PCK 자원802개 동일.
- 기준선 동일 실패 목록/원인/오류 서명은 build/baseline-failures.json, 원본·후보 로그는 build/test-logs에 동봉.
- 허용7개: furniture_placement,home_progression,living_space,toy_play,unlock_progression,pointer_carry_stability,menu_organization.
- 같은 이름이어도 오류 내용/종료코드/시간초과가 달라지면 신규 실패로 차단. 미승인 실패와 이전 통과 테스트 실패도 차단.
- install_prepared14.py는 SHA/자원/검수물 해시/보호 로직/테스트 gate, 백업·롤백·LATEST 기록·설치 후 테스트 유지.
- 프로세스 확인: v1 설치 경로 또는 Godot만 차단; v2 실행 허용. 실제 --apply 미실행.
## 바뀐 파일
resources/scripts/cozy_ui.gd와 friend_menu/furniture_room/furniture_window/commerce_access/animal_pack_manager/main 등 UI 패치.
revise_ui14.py, regression_gate14.py, run_baseline14.py, run_final_tests14.py, test_regression_gate14.py, test_installer14.py, install_prepared14.py, render_ui14.gd, finalize_revision14.py.
candidate14.pck, before_after.png, after_zoom.png, SUMMARY.md, build/검증 자료. 원본 이미지·폰트 변경 없음.
## 검사 안 한 항목
실제 설치·실계정·실결제·실제 다운로드, 사용자 저장, 다중 DPI/모니터, 장시간 실창 입력 검수, 저장소 전체 테스트.
비교 그림은 실제 컨트롤을 SubViewport로 렌더했으며 OS 제목줄/네이티브 포커스까지 검증한 것은 아님.
기준선과 동일한 7개 실패 원인은 이번 UI 수정 범위에서 해결하지 않음.

최종 미세 수정: 높이40px·위6px·헤더6px 실제 렌더 검사 포함 UI52개 통과. 직전 fc405705 후보 대비 게임 자원 변경은 scripts/cozy_ui.gd 하나뿐. 설치 preflight 및 설치/게이트 시험10개 통과. 실제 설치는 실행하지 않음.
