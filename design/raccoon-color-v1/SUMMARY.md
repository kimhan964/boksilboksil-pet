# 너구리 색감 v1 / candidate16 완료

설치 기준 SHA: ae379bc54cbc6ae94ec908f2e24d58dbe8ec6fd1cf3aae5de661558782950e81
후보 본체 candidate16.pck SHA: 058820327b0501d192d4f999aa3ff77b58f85240b36f58f7c3f784c81885e596
후보 동물팩 pet-raccoon.pck SHA: 8c0d8c86c91d5da75ef705dfb55be90bd3b1444d134a277246ea4b1a591b6ccb
상태: 워크스페이스 후보/설치기 준비 완료. 설치 폴더·사용자 저장·커밋·원격 배포 변경 없음.

## 최종 보정
- 설치 원본을 직접 추출해 float64 선형 RGB ↔ OkLab에서 공통 보정. 8비트 HSV 왕복 없음. 부드러운 색 선택 가중치로 경계를 처리하고 출력 직전에 한 번 반올림한다. WebP는 lossless/exact, PNG는 RGBA.
- 자원별 털 중간톤의 중앙값을 같은 목표로 정규화하고 명암 잔차를 남겼다. 실측 걷기 털 기준 약 RGB195/163/146 → 공통 중심203/176/143: hue 약33°, 기준 대비 밝기 약+4%, 채도 약+17%. 자원별 원래 밝기 차이는 공통 목표로 수렴하므로 모든 픽셀에 일괄+4%를 더한 것은 아니다.
- 어두운 마스크/줄무늬는 따뜻한 코코아로, 크림 영역은 #fff6e8 계열로 보정. 크림 영역의 밝은 분홍 볼터치는 유지한다. 진한 선·눈/코·하이라이트 보호색 마스크의 RGB는 원본 그대로 복원.
- 스카프는 설치본 수달·고양이 walk-v14 성체 idle의 녹색 픽셀을 직접 채집. 그림자/중간/밝은 명암 기준 RGB 약100/119/67, 120/145/79, 121/149/80. 민트화 없이 같은 계열로 매핑. 양은 preview의 추가 비교 기준이다.
- 최초 낮은 목표색에서 털이 어두워지는 것을 발견해 폐기하고, 위 밝기 기준으로 전체 재생성했다. 최종 preview/render/PCK/검증은 모두 같은 최종 팔레트다.

## 적용 범위
|자원군|성체+새끼 그림 수|
|---|---:|
|walk-v14 (idle 및 60칸 bank)|4|
|species-v3|32|
|home-v2|2|
|struggle-v1|2|
|hold-transitions-v1|16|
|dizzy-v1|2|
|emotions-v1|2|
|slapstick-varco-v1|4|
|본체의 점프 착지 PNG|4|
|합계|68|
너구리 팩 WebP64개와 본체 PNG4개를 갱신. 의상 outfits-* 및 다른 15종 자원 변경0. 크기·알파·프레임 순서·타이밍·root/anchor·image-storage 좌표는 보존했다. 설치 원본/로컬 기존 assets는 덮어쓰지 않고 resources/main, resources/raccoon에 준비했다.
본체 PCK 변경8개 = 착지PNG4 + jump-settle.json + animal-packs.json + animal_tone.gd + raccoon_palette.gd. 팩의 SHA/크기를 manifest에 반영했고, 픽셀 서명이 바뀐 착지 시트는 실제 런타임 새 서명으로 연결했다.
기존 두 색상 보정이 새 팔레트에 중복 적용되지 않도록 너구리만 제외했다. 다른 종의 코드 경로는 그대로이며 UI14·speed15 포함 다른 모든 PCK 리소스의 해시는 동일하다.

## 근거
- color16.py:5/9 float OkLab 변환, :15 실측 스카프 샘플, :21 공통 매핑/은행별 정규화, :37 보호 RGB 복원.
- resources/main/scripts/animal_tone.gd:45 너구리만 보정 제외; raccoon_palette.gd:32 register를 너구리 baked 팔레트용으로 비활성화.
- build16.py 및 build/patch-audit.json: 2개 후보의 원본/후보 SHA와 변경 경로, 나머지 리소스 동일성.
- install_prepared16.py:12 프로세스 범위, :22 preflight, :33 두 파일 롤백, :40 수동 설치.

## 검수/테스트
- preview.png: idle/walk2칸/eat/home tea/emotion 전후6칸 + 수달/고양이/양. 전체 적용 전에 생성 후 최종 팔레트로 갱신, 육안 확인.
- render16.png: 실제 설치/후보 PCK의 DesktopPetView/SubViewport로 성체·새끼 × idle/walk/eat/sleep/home tea/read/play/struggle/emotion × 전후 =36칸. 요청한 동작과 실제 bank/index를 records.json에서 확인, 육안 확인.
- build/pixel-validation.json: 68개 이미지의 크기/알파 및 보호색 RGB 완전 동일 PASS. 전체 프레임을 색 변환했지만 모든 프레임을 사람이 한 칸씩 확인한 것은 아니다.
- COLOR16_TEST PASS decoded=64 jump_banks=2: 해시검증 동물팩 mount, 모든 너구리 런타임 WebP decode, 두 성장단계 점프 착지 로드 확인.
- SPEED15_TEST PASS checks=248: 이전 사막여우 걷기 속도/주기 유지.
- 기존21개: 14PASS + 현재 설치본에서도 동일한 실패7개, 신규 실패0. 에러 문구/중복 개수/종료코드/timeout까지 비교. 원인과 양쪽 로그는 build/baseline-failures.json, build/test-logs.
- pointer_carry_stability는 70초 진도 차이를 발견해 양쪽 180초로 동등 재검사. 둘 다 본 검사11520샘플 failures=0 후 기존 cozy_ui의 해제된 람다 오류로 끝나는 동일 실패다. 다른 6개는 기존 UI/fixture/removed-member 불일치. 사용자 지시대로 동일 실패만 허용했다.
- 설치기/백업·두 파일 복원·LATEST 복원·프로세스 범위·게이트 Python10개 PASS. 실제 설치 쓰기 없이 임시 모의 설치만 실행했다. 실제 두 기준 파일 SHA를 확인하는 읽기 전용 preflight PASS.

## 수동 설치 준비
워크스페이스의 install_prepared16.py 기본 실행은 읽기 전용 preflight. --apply를 사용자가 실행하면 두 파일 백업 → 설치 → 격리 저장으로 color16/speed15/commerce 테스트 → LATEST-RUNTIME 기록을 수행하며 실패 시 두 PCK와 LATEST를 복원한다. 출력은 C:/Users/rlagk/Documents/복슬복슬펫/output/v1-raccoon-color16-20261123. rollback.py도 생성한다.
프로세스 차단: v1 설치 경로의 실행파일 또는 명령줄이 v1 설치 경로/이 저장소를 가리키는 Godot만. 다른 프로젝트 Godot·v2 허용, 프로세스를 종료하지 않는다. 실제 명령줄 조회는 이 샌드박스에서 CIM 접근거부라 실환경 검사는 못 했고, 조회 실패 시 설치를 중단한다.
이 후보는 본체+너구리 팩을 함께 설치해야 한다. 원격 공개팩/URL은 배포하지 않았으므로 수정 팩을 삭제한 뒤 공개 URL에서 재다운로드하면 새 해시와 맞지 않는다. 로컬 후보 팩을 유지/복구해야 한다.

## 검사 안 한 항목
실제 설치 적용 및 적용 후 설치 테스트, 실제 사용자 플레이/장시간 행동 전환, 모든 프레임 수동 육안 검수, Windows DPI/다중모니터, 실환경 CIM 프로세스 열거. 설치 테스트는 수동 설치기에 포함돼 있다. 외부 전송·배포 없음.
