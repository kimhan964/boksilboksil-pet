# 0.33.3 구매 다운로드 인수인계

- 사용자 승인: “GitHub·홈페이지에 반영”. 게임 배포와 사이트 서버·다운로드 링크 교체 승인.
- 소형판 기준은 검증된 builds/purchase-small-20261008/0.33.2 PCK. 현재 구매 권한·계정 UI 스크립트를 명시적으로 덮어 담으며 기존 동물 원본과 저장 호환 유지.
- 빌드: tools/build_purchase_fix.py. 출력 builds/purchase-small-20261009. 공개 도구 tools/publish_purchase_fix.py. 새 태그 v0.33.3-purchase.20261009. 이전 릴리스 덮어쓰기 없음.
- 계정 창: force_native=true, transient=false, 480×260, 기본 앱 테마, 중앙 배치. 실제 최종 EXE에서 안내문과 세 버튼 잘림 없음 확인. 검수 실행시 보이는 창으로 실행할 것. 숨김 시작 옵션으로 UI 검수를 하지 말 것.
- 공식 추가팩 경로: authorize_pack → /api/game/pet-pack → /api/game/pet-pack/file. 서버/클라이언트 모두 종별 권한 재확인, 클라이언트 크기·SHA256 대조, 다운로드중 권한회수 차단. 저장된 파일만으로 이용권 부여하지 않음.
- 사이트 체크아웃: C:/Users/rlagk/Documents/Codex/2026-09-23/mbti/purchase-download-0332. 운영 소스 b0cb4a7dd0023c1d9b1ee21fd5d20a7451cbb7ac에서 변경. 예전 다른 체크아웃 배포 금지.
- 검사: 서버 68개 PASS; Worker 빌드 PASS; candidate PCK purchase_pack_access_test PASS, 원본 프로젝트 밖 candidate 폴더에서 실행. 네이티브 테스트 480×260 창 및 실제 EXE 화면 확인. 실제 결제/실사용자 정보 변경 없음.
- 제한: 역사적 GitHub 공개 pack 자체는 기존 직접 주소로 접근 가능. 엄격한 원본 파일 접근 차단에는 private storage 이전과 과거 공개 자산 처리가 별도 필요.
- 다른 진행중 변경: MENU-ORGANIZATION-HANDOFF-2026-10-08.md 및 함께하기 아이콘 등 별도 로컬 변경을 이 배포에 섞지 않음. 기존 16종 설명 download-link-033-local 작업도 보존.

## 공개 완료 기록
- GitHub release: https://github.com/kimhan964/boksilboksil-pet/releases/tag/v0.33.3-purchase.20261009
- 게임 소스 3c094934f805fd266019822cddeeb8ba59251161. ZIP 189,976,724 bytes / SHA256 720c12b8c048b3b8aebd889b24daf707c254b222882fb886e102f1fd21d5a446. 원격 크기·digest·태그 커밋·익명 ZIP 헤더 일치.
- 홈페이지 운영 84: source b5987da4924adee7444c1fad52706e83da1f97b1. version appgprj_6aa28c1570488191af858521b362d4bc~appgver_e2a61fc6000c81919426d586038e8628.
- deployment appgdep_6ac83b337bc081919de19e5ea07d8319 succeeded / env_set_revision=7. GAME_DOWNLOAD_URL=0.33.3 구매용 ZIP. 실제 도메인 https://boksilboksil.kr/download HTTP200 및 0.33.3 문구 확인, 인증 없는 /api/game/pet-pack?animal=otter HTTP401 확인.
- Windows Sites helper는 소스 push 후 bash 시작 실패. prepare-site-build.cjs와 tarfile로 같은 소스의 client/server/.openai만 포장하여 native save/deploy 성공. 파일 662개. 원본 사용하지 않는 PNG 중 WebP가 있는 것만 포장 제외; 소스 원본 삭제 없음.
- 홈페이지 ‘계정 연결’과 실제 결제 계정의 end-to-end 사용은 별도 수동 검수 필요. 실제 구매·환불·계정 데이터 조작 없이 모형 검사와 비인증 요청만 검수.

## 2026-12-08 PC 두 상품 릴리스 사전 검사 중단
- 요청 대상: 메이트 0.1.8 / typing-v0.1.8-commerce, 펫 0.33.6 / v0.33.6-purchase.20261208. 새 버전·태그·릴리스는 생성하지 않았다.
- 기준 브랜치 update/animal-pets-2026-09-29, HEAD 3953e4bc2b5d5d035a918f8b7d87c071ac137315. 시작 시 추적 변경 203개, 미추적 status 항목 812개(디렉터리 포함). 기존 변경은 보존했다.
- Godot 4.7.2.stable.official.ed1daf0bf 확인. 테스트 APPDATA는 builds/release-audit-20261208/appdata로 격리했다. Git push --dry-run origin HEAD는 Everything up-to-date; 실제 push 및 릴리스 API 쓰기는 수행하지 않았다.
- 통과: 메이트 check, commerce, audit_fixes, commerce_species_matrix(16종/256선택/16회수), combo_report, actions. 펫 commerce_access_test, latest_walk_package_test; purchase_pack_access_test는 check-only 구문 검사만 통과.
- 중단 근거: tests/toy_play_test.gd:51~52에서 16종 toy_mouse의 no pursuit / interaction stuck, :71에서 user toy did not move independently, :73에서 Dictionary의 settled 키 접근 오류. --quit-after 600 종료 코드는 0이지만 런타임 오류로 검사 실패 처리한다.
- 미커밋 scripts/toy_play.gd는 새 mouse_toy_motion 경로를 사용하고 기존 테스트는 stage/user_motion을 검사한다. 실제 기능 회귀인지 테스트가 새 동작을 따라가지 못한 것인지 확정하지 않았다. 사용자 지시의 테스트 실패 시 중단 조건에 따라 구현/테스트 수정 및 배포를 중단했다.
- 버전 변경·패키징·커밋·태그·업로드 없음. 실행 파일명은 기존 절차상 TypingFriends.exe / DesktopFriends.exe. 새 ZIP 크기·SHA256·공개 GET 검증 및 Windows 실제 실행 검수는 미수행.
- build_purchase_fix.py는 0.33.2 스냅샷에 일부 스크립트만 교체하는 0.33.3 고정 빌드이므로 최신 소스 전체 반영 절차 보완 필요. 확인한 기록에서 과거 릴리스 자산이 비게 된 원인은 찾지 못했다.
