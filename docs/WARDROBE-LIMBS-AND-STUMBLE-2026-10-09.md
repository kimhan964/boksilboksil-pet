# 의상 팔 검수·고슴도치 추가 행동·자동 넘어짐 — 2026-10-09

## 이번 반영

- 16종 성체 × 3벌의 걷기/버둥거림 대표 프레임을 비교했다. 강아지·양에서 아래쪽 다리와 별개로 가슴에 추가된 앞발을 확인해 세 의상 원화를 편집했다. 기존 고슴도치 3벌, 다람쥐 앞치마 수정도 유지한다.
- 강아지·양 각각 3벌 × 265프레임을 다시 패킹했다. 걷기 60, 버둥거림 60, 대기 1, 어지러움 4, 감정 4, 들기/놓기 연결 8×17. 접지하는 발과 발차기는 남긴다.
- 고슴도치 성체 세 의상에 휴식·차 마시기·독서·낮잠·몸단장·음악·놀이·넘어짐·재채기를 추가했다. 3벌 × 9행동 × 60 = 1,620프레임. 컵/책을 잡거나 얼굴을 닦는 짧은 앞발은 행동에 맞게 유지한다.
- 60프레임은 생성한 주요 자세 사이를 기존 RIFE 파이프라인으로 보간한 재생 프레임이다. 60개 독립 생성 원화가 아니다. 기존 걷기 주기와 이동 속도를 바꾸지 않았다.

## 넘어지지 않던 원인과 수정

`slapstick.gd`는 자유 이동 `wander`만 허용했으나 현재 자율 행동의 상당수는 가구·놀이감으로 접근하는 `visit`이다. 타이머가 끝나도 이 경로에서는 넘어짐이 실행되지 않았다. 쉬는 중 재채기가 같은 타이머를 다시 설정하는 문제도 있었다.

- 가구/도구 접근 중에도 발동한다. 목표 위치, 가구 ID, 개별 가구 키, 보상 여부를 유지하고 회복 후 `visit`으로 복귀한다.
- 토끼 점프나 다른 동물의 보행 주기가 끝난 접지 순간에만 시작한다. 이동 주기 중간에 끊어 순간이동하지 않도록 한다.
- 첫 대기 30초, 이후 60~90초. 이 시간이 지난 뒤 조건을 만족하는 걷기에서 발생하며 휴식 중 정확히 30초마다 강제로 넘어지는 방식은 아니다.
- 재채기의 대기시간을 분리했다. 잡힘·운반·휴식·가구 사용·낙하 등 보호된 행동을 강제로 끊지 않는다. 욕구 수치 30 미만에서는 기존 제한을 유지한다.
- 새 고슴도치 `silly-stumble`/`silly-sneeze` 의상 뱅크를 렌더러에 연결했다.

## 원화·프롬프트·재생성

내장 ImageGen으로 전신 시트를 편집했다. 팔 레이어를 코드로 덧그리지 않는다.

- 강아지/양 원화 12개: `design/wardrobe-v3/arm-cleanup-v1/{puppy,lamb}/{vest,knit,apron}-{core,extras}-generated.png`. 각 `*-generation.json`에 사용 프롬프트와 원본 출력 경로 기록.
- 고슴도치 원화 12개: `design/wardrobe-v3/actions/hedgehog/adult/{vest,knit,apron}-{home0,home1,home2,slapstick}-generated.png`, 각각의 `*-generation.json`.
- 팔 수정 도구: `tools/bake_wardrobe_arm_cleanup.py --species puppy|lamb --style vest|knit|apron`, 검수 후 `tools/install_wardrobe_arm_cleanup.py`.
- 고슴도치 추가 행동: `tools/prepare_wardrobe_slapstick.py`, `tools/bake_hedgehog_wardrobe_actions.py --style ...`, 검수 후 `tools/install_hedgehog_wardrobe_actions.py`.
- 런타임: `assets/wardrobe-motion-v3/{puppy,lamb}/adult/*-no-arms-v1/`, `assets/wardrobe-motion-v3/hedgehog/adult/*-activities-v1/`. manifest는 해당 뱅크만 변경한다. 수정 전 manifest와 기존 원화는 보존한다.

## 확인 결과

- `tools/audit_wardrobe_limbs.py`: 48벌 대표 걷기/버둥거림 시각 비교. 결과 `D:/CodexAssetArchive/boksilboksil/wardrobe-audit-20261009/`.
- 편집 원화, 강아지 버둥거림/양 걷기 60장 contact sheet, 고슴도치 넘어짐·낮잠·차 마시기 contact sheet, 실제 Godot 렌더 캡처 확인. 패킹 프레임 경계 잘림 검사 통과.
- `tests/wardrobe_motion_native.gd -- --species=N`: 16종 모두 실행. 토끼 12,135개, 나머지 각각 10,695개 검사, 오류 0. 강아지·양·고슴도치는 새 자산 설치 후 재검사. 결과 `builds/wardrobe-v3-native/<species>/report.json` 및 PNG.
- `tests/wardrobe_home_native_test.gd -- --species=3`: 10,080개 검사, 오류 0. 세 의상 × 7행동 캡처 `builds/wardrobe-home-native/hedgehog/`.
- `tests/wardrobe_slapstick_native.gd`: 세 의상 × 두 행동 × 60장 = 360장 의상 뱅크 연결 PASS. 캡처 `builds/wardrobe-slapstick-native/{vest,knit,apron}.png`.
- `tests/slapstick_routes_test.gd`: 수정 전 16종 전부 가구 접근 중 넘어짐 미발생으로 실패, 수정 후 16종 PASS. 최초 30초·회복 후 경로 유지·회복 중 위치 도약 검사.
- 기존 `slapstick_test.gd`, `slapstick_auto_test.gd` PASS. 후자는 16종 × 새끼/성체.
- `tests/slapstick_route_native.gd`: 실제 Godot 시간으로 타이머를 강제 단축하지 않고 실행. 고슴도치 조끼가 **32.41초**에 넘어지고 5장 캡처, 원래 가구 접근 `visit`으로 복귀 PASS. `builds/wardrobe-slapstick-native/route-0.png` ~ `route-4.png`.
- 자동 검사는 좌표·크기·재생 경로를 확인한다. 모든 프레임의 미적 품질이나 모든 사용자 조작 조합을 보장하는 검사는 아니다.

## 현재 범위와 남은 작업

추가 의상 가구 행동은 **토끼와 고슴도치 성체**까지다. 다른 14종의 가구 의상 행동, 고슴도치 외 종의 의상 넘어짐/재채기, 새끼 의상, 식사 등 미지원 동작은 아직 기본 동물 그림으로 돌아갈 수 있다. 이를 전체 의상 행동 완료로 보고하지 않는다. 두 발로 서는 동물의 정상적인 팔이나 새의 날개는 일괄 삭제하지 않았다.

## 강아지 걷기 후속 변경

사용자의 추가 요청으로 강아지 기본/새끼/성체 세 의상 걷기는 8개 전신 원화에서 만든 새 60장 뱅크로 다시 교체했다. 최신 실행 파일·검수·남은 보간 한계는 `PUPPY-GROUNDED-WALK-2026-10-09.md`를 우선한다.

## 실행 및 인수인계

- 실제 소스: `C:/Users/rlagk/Documents/바탕화면 친구`.
- 이번 최신 검수 실행: `--script res://design/signature-furniture-v1/launch.gd`, `testing/wardrobe_v3` 사용.
- 기존 `user://signature-furniture-review.json`을 유지한다. 현재 선택 동물·의상·가구를 임의 초기화하지 않는다.
- 로컬 소스/검수 실행에 반영. GitHub, 홈페이지, 공개 다운로드 ZIP은 이번 변경분을 배포하지 않았다.
- C 드라이브 여유 확보를 위해 재생성 가능한 `builds/wardrobe-actions`, `builds/wardrobe-arm-cleanup-v1`, 과거 `builds/DesktopFriends-rabbit-frame-pilot-v2`를 `D:/CodexAssetArchive/boksilboksil/build-staging-20261009/`로 옮기고 원래 경로에 junction을 유지했다. 런타임 assets와 사용자 저장은 이동하지 않았다.
