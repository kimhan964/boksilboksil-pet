# 동물별 옷장과 토끼 의상 행동 — 2026-10-09

## 현재 적용 범위

- 실제 게임 메뉴 하단 `옷장`에서 기본 모습·산책 조끼·포근한 니트·카페 앞치마를 선택한다. 16종 성체 각각의 실제 의상 걷기 프레임을 카드에 표시한다(48개 이미지).
- 선택은 `PetState.wardrobe_styles`에 동물 번호별 문자열로 저장한다. 다른 동물로 바꾸거나 재시작해도 복원한다. 기존 `outfits` 저장 필드는 호환을 위해 보존한다.
- 새 의상 선택 ID는 410~413이다. 새끼는 아직 지원하지 않는다.
- `testing/wardrobe_v3`가 켜진 로컬 검수 게임에 적용했다. 공개 홈페이지·구매 실행 파일은 이번 변경분을 배포하지 않았다.

## 실행

Godot 프로젝트 경로는 `C:/Users/rlagk/Documents/바탕화면 친구`이다. `--script res://design/wardrobe-v3/actions/launch.gd`로 실제 게임 메뉴와 가구를 함께 실행한다.

검수 저장은 `user://wardrobe-actions-review.json`이다. 사용자의 일반 플레이 저장은 초기화하지 않는다. 기존 `design/local-full-review/launch.gd`도 새 의상 검수 설정을 사용한다.

## 행동 및 원화

토끼 성체 3벌에 휴식·차 마시기·독서·낮잠·몸단장·음악·놀이를 각각 60장 재생으로 추가했다(1,260장). 원래 가구 위치와 동작 길이를 유지하며 전신 의상 그림을 사용한다. 60장은 새 포즈 원화와 오프라인 중간 프레임 생성의 결과이지, 60개의 독립 생성 원화가 아니다.

버둥거림 60장과 8개 들기/놓기 연결도 3벌 모두 재생성했다. 앞치마에서 팔과 다리가 이어진 결과는 폐기하고 짧은 앞발을 가슴에 둔 작은 발차기로 교체했다. 낮잠의 얼굴 잔상을 발견해 16개 자세 원화를 새로 만들고 전환을 다시 구웠다.

- 원본/생성물/프롬프트: `design/wardrobe-v3/actions/rabbit/adult/`
- VARCO 작업 기록: `generation-jobs.json`, `nap-cleanup-jobs.json`
- 앞치마 버둥거림 최종 원화: `apron-struggle-generated.png` (내장 ImageGen 생성, 원본 출력 `C:/Users/rlagk/.codex/generated_images/01a111a7-6b0d-7730-a9ba-1e92f6b919fb/exec-1ce994ec-f4a8-4f74-8cf7-32edaeafcce6.png`). 짧은 양 앞발을 파란 가슴 주머니 주변에 유지하고 두 뒷발만 작게 번갈아 차는 4×4 전신 시트로 요청했다.
- 폐기 원화: `apron-struggle-rejected.png`
- 준비/베이크: `tools/prepare_wardrobe_actions.py`, `tools/bake_wardrobe_actions.py`, `tools/bake_wardrobe_nap_cleanup.py`. 전체 베이크 후 낮잠 정리 베이크를 실행한다.
- 런타임: `assets/wardrobe-motion-v3/rabbit/adult/`; 변경 전 백업은 `builds/wardrobe-before-actions/rabbit/adult/`.

가구 동작 기준은 320px 캔버스, 발 기준점 (160,276), 기준 높이 200이다. 프레임마다 바운딩 박스로 확대/축소하지 않는다. 메뉴 이미지만 여백을 잘라 표시하며 게임 프레임은 그대로 둔다.

## 검증

- `tests/wardrobe_selection_v3_test.gd`: 63개 PASS. 16종 의상 이미지, 실제 선택·기본 복귀, 저장 왕복, 동물별 보존, 새끼 제한 확인.
- `tests/wardrobe_home_native_test.gd`: 토끼 3벌 × 7개 가구 동작, 10,080개 검사 오류 0. 낮잠 수정 후 `--nap` 1,440개 검사 오류 0.
- `tests/wardrobe_motion_native.gd`: 토끼 기존 걷기·들기·버둥거림·놓기 12,135개 검사 PASS.
- 메뉴 실화면: `builds/wardrobe-menu-v3/live-menu.png`; 가구 실화면: `builds/wardrobe-home-native/`.
- 전체 자산 14,517장. 자동 검사는 누락·좌표·크기를 확인하며 모든 프레임의 미적 완성도를 보장하지 않는다.

## 남은 범위

추가 작업으로 고슴도치 성체 3벌에도 7개 가구 행동과 넘어짐·재채기를 반영했다. 최신 원화/검증/실행 기록은 `WARDROBE-LIMBS-AND-STUMBLE-2026-10-09.md`를 따른다. 남은 14종의 의상 가구 행동, 고슴도치 외 종의 의상 넘어짐/재채기, 새끼 의상, 식사 등 미지원 동작은 후속 작업이다. 지원하지 않는 동작에서 기본 동물 그림으로 돌아갈 수 있다. 모든 행동에 옷이 적용됐다고 안내하지 않는다.

이 문서가 이전 `WARDROBE-UI-HANDOFF-2026-10-09.md`의 의상 레이어·색상 카드 설명보다 최신이다. 다른 작업의 테마·가구 UI 변경은 유지했다.
