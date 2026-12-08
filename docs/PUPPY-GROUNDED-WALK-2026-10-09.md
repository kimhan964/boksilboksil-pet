# 강아지 앞발 교대 보행 — 2026-10-09

> 이전 후보 기록. 사용자가 긴 다리와 발 색 변화를 지적해 short-v2로 교체했다. 최신 실행/검수는 [짧은 발 v2 인수인계](PUPPY-SHORT-PAWS-AND-WARDROBE-AUDIT-2026-10-09.md)를 따른다. 아래 grounded-v1을 다시 설치하지 않는다.

## 적용 범위

사용자 요청: 강아지의 두 앞발이 번갈아 앞으로 나오는 것을 확실하게 표현하고, 바닥 접지를 고려해 기본 걷기를 다시 제작한다.

- 성체·새끼 기본 걷기와 성체 조끼·니트·앞치마 걷기: 각각 60장, 총 300장 교체.
- 좌우 앞발의 전진/후진 접촉 자세를 따로 생성. 발 떼기·지지·스윙을 포함한 전신 원화 8장으로 구성하고 오프라인 RIFE 보간으로 60장을 만든다. 60장을 모두 개별 생성한 것은 아니다.
- 원화 순서: 접촉 A → 발 떼기 A → 스윙 A → 지지 A → 접촉 B → 발 떼기 B → 스윙 B → 지지 B.
- 원화 위상: 0, 6, 12, 24, 30, 36, 42, 54 / 60. 한 주기 런타임 1.8초, 다음 발 교대 약 0.9초. manifest의 원본 주기는 2.7초이며 기존 TRAVEL_RATE 1.5가 적용된다.
- 성체 보폭 102 canvas px, 기본 배율에서 약 49.72 desktop px/주기. 새끼 88 canvas px, 테스트 배율에서 약 43.70 desktop px/주기.
- 캐릭터 전체 원화를 등록·보간한다. 가슴에 별도 팔 레이어를 만들거나 원래 앞발을 삭제하지 않는다.
- 눈 사이 간격을 기준으로 전신 원화 크기를 보정해 의상/모자가 몸 크기를 바꾸지 않도록 한다. 새끼는 기존 몸 높이를 기준으로 등록한다. 재생 중 프레임별 스케일 변경이나 크로스페이드는 없다.

## 현재 실행 파일

실제 프로젝트: `C:/Users/rlagk/Documents/바탕화면 친구`.

- 기본: `assets/walk-v14/puppy/{adult,baby}-grounded-v1.png` 및 이 폴더의 manifest.
- 의상: `assets/wardrobe-motion-v3/puppy/adult/{vest,knit,apron}-grounded-v1/walk.png` 및 성체 manifest의 walk 항목.
- 이전 idle·잡힘·버둥거림·가구 동작은 이번 걷기 설치에서 덮어쓰지 않는다.
- 실행: `design/signature-furniture-v1/launch.gd`의 최신 로컬 소스. 2026-10-09 19:33 KST 재시작, 당시 PID 34260. PID는 이후 바뀔 수 있으므로 경로/명령행으로 확인한다.
- 기존 `signature-furniture-review.json`과 동물/의상/가구 선택을 유지했다. 배포 ZIP이나 GitHub/홈페이지는 이번 변경분으로 갱신하지 않았다.

## 원화와 재생성

내장 ImageGen을 사용했다. 최종 원화는 `design/puppy-grounded-walk-v1/`에 저장한다.

- 성체 6포즈: `adult-six-candidate.png`.
- 새끼·의상: `{baby,vest,knit,apron}-six-generated.png`.
- 추가 발 떼기 포즈: `{adult,baby,vest,knit,apron}-toe-off.png`.
- 프롬프트/출력 추적: `final-generation-record.json`.
- 4키 원화와 발 떼기 없는 6키 시트는 중간 후보이다. 최종 8키 런타임 대신 설치하지 않는다.
- 생성: `tools/bake_puppy_grounded_walk.py <six-sheet> --label <label> --columns 3 --rows 2 --toe-off <toe-off-sheet>`; 새끼는 `--stride 88`.
- 중간 결과: `D:/CodexAssetArchive/boksilboksil/puppy-grounded-walk-v1/<label>/`.
- 설치: `tools/install_puppy_grounded_walk.py`. 8키/60장/경계 잘림 검사를 통과해야 설치한다. 다른 행동과 저장을 건드리지 않는다.
- 이전 manifest는 `base-manifest-before.json`, `wardrobe-manifest-before.json`에 보존한다.

## 검수

- `tests/puppy_grounded_native.gd`: 다섯 외형, 양방향, 60개 프레임 인덱스, 고정 스케일, 주기당 이동 거리 PASS. `builds/puppy-grounded-native/report.json`과 외형별 PNG.
- 해당 Godot 렌더러의 성체·새끼·세 의상 양방향 대표 캡처를 직접 확인했다.
- `tests/puppy_grounded_realtime.gd`: 프레임 시간을 수동으로 넘기지 않고 실제 `_process` 재생. 3.7167초, 60개 인덱스, 101.29px 실제 이동, 12장 캡처 PASS. `realtime-report.json`, `realtime-*.png`.
- `tests/wardrobe_motion_native.gd -- --species=9`: 10,695개 검사, 실패 0. 새 걷기와 기존 의상/잡힘 렌더 변환 확인.
- `tests/walk_cadence_test.gd`: 372개 보행 검사, 진행 중 속도 변경 3개, 왕복 24개 PASS. 현대 뱅크의 검사 기대 주기는 실제 authored metadata를 반영하도록 수정했다.
- `tests/slapstick_routes_test.gd`: 16종 최초 30초·가구 경로 보존 PASS.
- 데스크톱 Computer Use 캡처 도구는 커널 경로 오류로 실행되지 않았다. 화면 확인 근거는 위 실제 Godot 렌더 캡처와 실시간 재생 기록이며, OS UI를 수동 조작해 검수한 것으로 보고하지 않는다.

## 품질 한계와 다음 검수

두 앞발의 교대는 기존보다 분명하지만, 일부 교차 프레임에는 광학 보간으로 인한 발 윤곽 변형이 남아 있다. 자동 검사 통과를 완벽한 접지나 미적 품질의 증명으로 해석하지 않는다. 특히 새끼/의상의 지지발 위치와 idle·잡힘 전환은 추가 미술 보정 시 함께 확인한다. 발 미끄러짐을 수정한다며 프레임 재생 속도만 높이거나, 팔을 추가하는 방식으로 되돌리지 않는다.

이전 전체 동물 팔·고슴도치 의상 행동·넘어짐 수정은 `WARDROBE-LIMBS-AND-STUMBLE-2026-10-09.md`를 참고한다. 그 문서의 강아지 걷기 자산은 이 문서의 새 보행으로 대체되었다.
