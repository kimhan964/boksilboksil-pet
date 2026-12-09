# candidate23 · 귀엽게 춤추기

## 결론
- candidate22 기반 candidate23.pck 생성. **미설치·미배포**이며 `--apply`는 실행하지 않았다.
- 친구 메뉴 `함께하기 → 춤추기`(ID 950), 기분이 좋을 때 드문 자발 춤, 입력/요구/필요 우선 전환을 구현했다.
- 116 BPM, 14박(7.241379초)의 4개 짧은 구간: 발 기준 좌우 흔들기+작은 홉 → 좌우 반전 스텝 → 엉덩이 흔들기 → 기존 인사 프레임+작은 늘이기. 앞뒤 smoothstep 감쇠 후 idle과 원래 방향으로 복귀한다.
- 기존 idle/wave 프레임만 재사용했다. 새 그림·음표·음원·보상·저장 필드는 추가하지 않았다.

## 구현과 우선순위
- `resources/scripts/desktop_pet_motion.gd`: transient dance 상태, 절대 경과시간 기반 안무, 필요 저하/들기/기존 pet·cancel 경로에서 종료. shear 최대 0.065(<0.0698), 눌림 최대 2.5%, 늘이기 최대 3.5%, 성체 홉 4px/아기 5.5px.
- `resources/scripts/desktop_pet_view.gd`: 기존 프레임 선택, 발바닥 선을 피벗으로 sprite.transform 변환, 실제 불투명 영역의 화면 경계 보정. 가장자리에서는 변환된 몸 전체를 화면 안으로 평행 이동하므로 보정량을 제외한 발 기준선을 검증했다.
- `resources/scripts/desktop_pet.gd`: 메뉴 실행 및 자발 선택. 자발 간격은 often 600초 / normal 900초 / rare 1800초 + 종별 0–165초, off는 타이머를 초기화하며 자발 춤을 시작하지 않는다. 수동 춤은 off에서도 사용할 수 있다.
- 자발 조건: 교감 ≥6, 에너지 ≥60, 포만 ≥65, 수분 ≥60 및 idle/look. 걷기·들기·요구·요구 대기·식사·꾸미기·공·휴식·사회/성격 행동 등은 우선한다. 실행 중 기본 필요 저하·요구 시점·포인터 입력도 춤을 중단한다.
- 클릭은 춤을 끝내고 기존 pointer/player_interaction/pet 경로로 이어진다. 기존 pet 보상 쿨다운은 유지한다. 춤 자체에는 보상 신호나 세이브 호출이 없다.
- `resources/scripts/friend_menu.gd`: 함께하기 목록에 ID 950 추가, 기존 sparkle-v1 아이콘 사용. OutfitLayer는 기존 `sprite.transform * fit`을 그대로 사용하므로 춤의 반전·shear·스쿼시·홉·화면 보정을 함께 따른다.

## 검증 결과
- `evidence23/validation.json`: **29/29 suite 동등성 PASS**. candidate22와 candidate23을 각각 새 격리 프로필에서 실행했다(58회). 종료코드·진단·요약 및 양쪽 출력 JSON이 모두 동일하다.
- raw PASS는 기존과 동일한 21/29이다. 기존 fixture/메뉴/가구/포인터 진단이 있는 suite를 통과로 바꾸지 않았다. 상세 원시 로그와 각 suite 결과를 함께 보관했다.
- `evidence23/dance23_test-23.json`: **277,676 checks, 실패 0**. 16종 × 아기/성체 × 30/60/144Hz = 96개 전체 재생 시퀀스. 발 기준선, 변형 수치, 홉 높이, 고정된 논리 발 위치, 프레임레이트별 실제 sprite transform, idle/방향 복귀, RNG/보상 보존 검사.
- 같은 테스트에서 32개 조합 × 화면 4모서리 × 안무 4시점의 실제 그림 경계와 발 보정, 옷 3종의 텍스처 존재 및 전체 transform 추종 경로, 메뉴 시작/기분/요구/필요/들기/걷기/자발 off/수동 off/클릭/pet 쿨다운/저장 미생성을 검사했다.
- `evidence23/menu23-23.log`: 실제 FriendMenu 렌더의 춤추기 버튼을 찾고 pressed→id_pressed(950) 전달 PASS. `dance23_menu.png` 저장. fixture 메뉴이며 전체 설치 앱의 수동 조작 검사는 아니다.
- `evidence23/patch-audit.json`: 변경은 위 GDScript 4개뿐, 추가 항목 0, 나머지 952개 PCK 항목 해시 동일. 이미지·폰트·outfit·세이브 모듈 모두 그대로다.
- `evidence23/preservation.json`: 원본 request21 아래 4,618개 파일 해시 전부 동일. 설치본도 candidate22 SHA 그대로다. 기존 candidate21/22 파일은 수정하지 않았다.

## 미리보기
- `dance23_preview.gif`: 11,740,145 bytes(30MB 미만), 16종 성체+아기 32마리, 8초 루프.
- `dance23_preview.webp`: 8,086,008 bytes, 같은 32마리·8초.
- `dance23_contact.png`: 네 안무 시점의 contact 시트. `dance-renders/`에 OpenGL 원본 128프레임과 시각별 evidence.json 저장.
- 일부 종은 기존 옷을 입혀 렌더했다. GIF/WebP를 다시 디코딩하여 총 8,000ms와 프레임 유효성을 검증했다. 인코더는 같은 정지 프레임을 합칠 수 있다. `evidence23/preview.json`에 실제 디코딩 프레임 수·바이트 수 기록.
- 16/44/80/108번 안무 시점 및 디코딩 결과를 시각 확인했다. 새 그림을 생성한 것이 아니라 실제 Godot sprite/옷을 렌더한 결과다.

## 빌드·설치 준비
- `build23.py`: candidate22 사본에 기존 hotpatch_pack.patch 방식으로 4개 스크립트만 append. 기존 candidate23이 있으면 dance23/revisions에 보관한 뒤 재빌드한다.
- `validate23.py`: 기존 validate22의 29 suite 실행 경로를 사용하고 22↔23 엄격 동등성 비교. `test_dance23.py`, `render_dance23.py`, `run_menu23.py`로 추가 검사·렌더 재현.
- `install_prepared23.py`: install_prepared22 기반의 기본 읽기 전용 preflight. 설치본/후보/엔진/검증/소스/동물팩 봉인 해시, 29 suite 동등성, 새 춤 검사, 미리보기, 프로세스·디스크 여유를 확인한다. preflight 실행 결과는 `evidence23/preflight.log` 참조.
- **preflight 결과: 실행 중인 v1/저장소 루트 Godot 프로세스 PID 13448 때문에 안전장치에서 중단(returncode 1).** 그 앞의 파일·해시·게이트·디스크 검사는 통과했다. 프로세스 검사를 생략하지 않았으며 해당 프로세스를 종료하지 않았다. 설치 준비 전체를 PASS로 표시하지 않는다.
- 설치 실행·rollback 코드 경로는 준비했으나 **실행하지 않았다**. 허용된 것은 인자 없는 preflight뿐이었다.
- 모든 Godot subprocess의 `--path`는 dance23, APPDATA/LOCALAPPDATA는 dance23 내부 새 프로필이다. 동물팩은 설치 폴더의 animal-packs를 읽기 전용으로 참조했다. 저장소 루트 import/실세이브 접근/프로세스 종료/패키지 설치/git add·commit·push/외부 전송 없음.
- candidate22 SHA256: `a7a8265aeb5e8dda7c5a4b131a6995b993b8d06391f8e4e47f842cd6f08fca46`
- candidate23 SHA256: `cd77ec386c91fbed59be99388def12873b53752863aa0ec3af282a36f8947999`
- `release-seal23.json`은 최종 소스·검사·미리보기·설치 스크립트와 동물팩 해시를 보관한다.

## 미검사·한계
- 실제 설치/rollback/장애 주입/배포, 사용자 실세이브 플레이, Windows 실마우스·다중 모니터·100/125/150% DPI 수동 검수, 장시간 자발 행동 실사용, 전체 앱 CPU/GPU 성능 측정은 하지 않았다.
- 화면 경계는 실제 스프라이트 불투명 사각형을 이용한 자동 검사다. native 멀티모니터 전환 수동 검사를 대체하지 않는다.
- 문서의 그림·UI 디자인 기준은 읽었으며 다른 프로젝트의 통합 인수인계 문서는 수정하지 않았다. 이번 작업 기록은 사용자 지정 dance23/SUMMARY23.md에 한정한다.
