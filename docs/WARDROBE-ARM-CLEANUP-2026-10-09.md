# 다람쥐 앞치마 팔 정리 — 2026-10-09

> 후속 검수에서 강아지·양 성체의 3벌도 수정했다. 고슴도치 추가 행동과 자동 넘어짐 수정까지 포함한 최신 범위는 `WARDROBE-LIMBS-AND-STUMBLE-2026-10-09.md`를 따른다. 아래 내용은 앞선 다람쥐·고슴도치 수정 기록이다.

## 추가 반영: 고슴도치 성체 3벌

사용자의 고슴도치 우선 요청으로 산책 조끼·포근한 니트·카페 앞치마 모두 가슴 쪽 팔을 제거했다. 아래쪽 걷는 발과 발차기, 둥근 가시 등, 기존 의상은 유지하도록 원화를 편집했다. 3벌 × 265 = 795프레임이며 걷기/버둥거림은 각각 60프레임이다. 앞치마 버둥거림 4번째 원화에서 추가 발바닥이 생긴 생성 오류를 발견하고 별도 재편집한 뒤 베이크했다.

- 내장 ImageGen 편집 원화 6개와 프롬프트/재편집 기록: `design/wardrobe-v3/arm-cleanup-v1/hedgehog/`, `generation.json`.
- 런타임: `assets/wardrobe-motion-v3/hedgehog/adult/{vest,knit,apron}-no-arms-v1/`. manifest의 세 의상만 새 폴더로 연결한다. 이전 폴더와 manifest-before.json 보존.
- 공통 도구에 `--species hedgehog --style vest|knit|apron` 선택 옵션 추가. 다람쥐 기본 옵션은 유지.
- 패킹 795프레임 경계 잘림 없음. 연결 프레임 시작·끝 일치 검사 통과.
- `tests/wardrobe_motion_native.gd -- --species=3`: 수정 전·후 각각 10,695개 검사, 실패 0. 수정 후 세 의상 들기/버둥거림/놓기 렌더링 캡처도 육안 확인했다.
- 검사 기록: `builds/wardrobe-v3-native/hedgehog/report.json`, 각 의상 `*-pointer.png`. 자동 검사는 좌표/크기/재생 경로를 확인하며 원화의 미적 품질을 판정하지 않는다.
- 실제 플레이 저장/현재 선택은 보존한다. 의상 미지원 가구/식사 행동과 다른 동물 의상은 이 추가 수정 범위에 포함하지 않는다. 로컬 반영이며 외부 배포 없음.

## 적용 범위

현재 확인 중이던 다람쥐 성체 카페 앞치마의 가슴 쪽 두 팔을 제거하고 아래쪽 걷는 두 발을 유지했다. 별도 팔 노드가 중복된 문제가 아니라 전신 의상 그림에 가슴 팔과 아래 발이 함께 그려진 상태였다. 다른 동물/조끼/니트는 이번 수정 범위에 포함되지 않는다.

내장 이미지 생성기로 기존 core/extras 4×4 시트를 편집했다. 모자·앞치마·가방·꼬리·표정을 유지하도록 요청했다. 원본 출력 경로와 프롬프트는 `design/wardrobe-v3/arm-cleanup-v1/squirrel/generation.json`에 보관한다.

## 재생 자산

- 걷기 60, 버둥거리기 60, 대기 1, 어지러움 4, 감정 4, 들기/놓기 연결 8×17 = 265프레임.
- 60장은 수정한 주요 포즈 사이를 기존 RIFE 파이프라인으로 보간한 결과다. 60개 독립 생성 원화가 아니다.
- 기존 걷기 위상, 런타임 속도, 위치 및 들기 보정을 유지했다.
- 새 폴더: `assets/wardrobe-motion-v3/squirrel/adult/apron-no-arms-v1/`.
- 기존 apron 폴더는 보존한다. 현재 manifest의 apron만 새 경로로 연결했다.
- 되돌리기 참고 manifest: `design/wardrobe-v3/arm-cleanup-v1/squirrel/manifest-before.json`. 이후 다른 변경이 있을 수 있으므로 전체 manifest 덮어쓰기보다 해당 apron 항목만 복원한다.
- 재생성: `tools/bake_wardrobe_arm_cleanup.py`, 적용: `tools/install_wardrobe_arm_cleanup.py`. 대용량 임시 보간 파일은 D:/CodexAssetArchive/boksilboksil/arm-cleanup-v1-work/에 저장한다.

## 검수

- core/extras 편집 원화와 걷기·버둥거림 전체 contact sheet 시각 확인.
- 패킹 265프레임 경계 잘림 0, 모든 연결의 시작/끝 원화 일치.
- `tests/wardrobe_motion_native.gd -- --species=2`: 10,695개 검사, 실패 0. 크기·좌표·재생 선택 검사이며 미적 완성도를 자동 판정하지 않는다.
- 실제 Godot 렌더러의 `builds/wardrobe-v3-native/squirrel/apron.png`, `apron-pointer.png` 시각 확인. 가슴의 둥근 팔을 없애고 하체 발/발차기는 유지됨.
- 미지원 식사/가구 행동 등에서 기본 동물 그림으로 돌아가는 기존 범위는 그대로다. 모든 동물/행동의 팔 수정 완료로 안내하지 않는다.

## 실행/배포

검수 게임은 `design/signature-furniture-v1/launch.gd`와 기존 `user://signature-furniture-review.json`을 사용한다. 저장을 초기화하지 않는다. 이번 변경은 로컬 적용이며 GitHub/홈페이지 배포는 하지 않았다.
