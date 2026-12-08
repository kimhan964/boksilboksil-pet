# Candidate18 준비 완료 — 미설치

현재 설치본을 직접 읽어 기준선을 고정했다. 설치 폴더/사용자 저장/v2/typing-pet-haru/hedgehog/모바일 변경 및 --apply 실행 없음. git reset/clean/commit/push, 패키지 설치, 외부 전송 없음.
- 기준 main SHA: 058820327b0501d192d4f999aa3ff77b58f85240b36f58f7c3f784c81885e596
- 기준 cat pack SHA: 2ab22f6dce8a79f9d04ae058c8282faa20dd040dd4aaa5c20018c6ac156327ad (candidate17 롤백 상태 확인)
- candidate18.pck SHA: 53c68e6048a1d05900f58959b2518c9f791f9f4805584f5026ad162931c1e854

## 진단: 설치 코드와 실제 실행
smooth_species_motion.gd:111–117은 travel_curve를 읽고 cel_hold일 때 칸 안의 이동을 고정한다. 여우의 이전 곡선에는 긴 평탄 구간과 6.5배 평균 보폭 증분이 있어 화면이 정지했다가 뛰었다. 다른 종은 linear 이동. 설치 코드 복사본은 build/baseline/main/scripts/에 보존.

| 설치 종/단계 | 속도 px/s | 주기 s | bank fps | 정지 tick 비율¹ | 추가 root 바운스 px |
|---|---:|---:|---:|---:|---:|
| fox 성체 | 9.066787 | 1.466667 | 40.909 | 87.083% | 1.639 |
| fox 새끼 | 8.329655 | 1.466667 | 40.909 | 87.083% | 1.524 |
| cat 성체 | 13.101063 | 1.400000 | 42.857 | 0% | 0 |
| cat 새끼 | 12.478984 | 1.400000 | 42.857 | 0% | 0 |
| raccoon 성체 | 8.523997 | 1.466667 | 40.909 | 0% | 0 |
| raccoon 새끼 | 8.478535 | 1.466667 | 40.909 | 0% | 0 |

¹ 실제 Motion.advance_travel 240 samples/주기 ×4주기, 성장 배율 성체1/새끼.93, 정상 걷기. 60칸 완전 중복은 3종 모두 0개. 여우 인접 포즈 premultiplied RGBA MAE 최대 .009003; 고양이 .011355/.015431, 너구리 .004452/.006264. 포즈 중복보다 화면 이동 시계가 주원인. 수치는 build/diagnosis.json에.

## 적용한 움직임 변경
- 기존 짧은 다리 그림 사용. 새 그림 생성·색 보정·팔다리 변형·얼굴 재그리기 없음.
- 기존 bank 키 0/15/30/45 → 새 bank 0/12/38/51: 네 칸 RGBA가 바이트 단위 동일. 원본 키 파일·idle·jump·기타 행동·옷 그림도 변경 없음.
- 네 키를 지나는 단조 C1 시간 곡선으로 기존 인접 칸 사이를 일반 RIFE v4.6 보간. 60칸/8열/256px 유지. 큰 시간 건너뛰기 없이 보간하며 ghost 검사 포함. 보간 프레임은 원본에서 계산된 새 픽셀이며, 원본 전체 60칸을 그대로 복사했다는 뜻은 아님.
- travel_curve는 선형 연속 이동. 평균 속도를 보존하며 보폭을 줄이고 주기를 **1.466667→1.000000초**로 조정(60fps). 기존 주기 그대로인 후보는 접지 조건과 부드러운 이동을 동시에 충족하지 못해 채택하지 않음. 이는 보행 속도 증가가 아니라 발걸음 빈도 변경이다.
- 추가 수직 root 바운스 제거. 접지를 위한 전체 그림 수평 보정만 적용: 성체 -.018~.333px/최대 칸차 .055px, 새끼 -.009~.127px/최대 칸차 .021px. 원화의 선·색·얼굴·다리 길이에 변형 없음.

| 최종 측정 | 성체 | 새끼 |
|---|---:|---:|
| 평균 속도 px/s | 9.066788 | 8.329651 |
| 주기 s / 칸 수 | 1.0 / 60 | 1.0 / 60 |
| 실제60Hz 정지 프레임 전→후 | 115/179 → 0/179 | 115/179 → 0/179 |
| 실제60Hz 논리 x 최대 증분 전→후 px | 1.441 → .151 | 1.323 → .139 |
| 실제 sprite x 증분 범위 px | .096~.188 | .118~.152 |
| GPU 최대 접지 미끄러짐 px | 3.0 | 2.5 |
| 주기 경계 연결 접지 최대 GPU px | 3.0 | 2.5 |

추가 root 바운스는 0이지만 원화 포즈 자체와 픽셀 경계로 인한 귀 윗선의 실제 렌더 y범위는 전/후 모두3px다. 이를 완전히 없애려고 그림을 변형하지 않았다. 포즈 MAE 최대는 .009003→.008459. 240 samples/주기 진단에서는 부동소수점 주기 끝 처리로 960tick 중3tick이 0이지만, 실제60Hz 2400tick 연속 이동 검사 및 3초 렌더에서는 정지가 없다.

## 접지·의상·검수물
- GPU: 성체/새끼 × 좌/우 × x소수부0/.25/.5/.75 × 240시점 ×2주기 = 7680칸. alpha≥128 발바닥 중심의 수평 범위. 원래 접지 구간을 재타이밍한 검사에 더해, 키45에서 다음 주기 앞쪽 접지까지 이어지는 구간도 실제 GPU로 확인. 수직 미끄러짐까지 측정한 것은 아님.
- cape/vest/sweater: 실제 게임 코드 SubViewport 3초, 8 actor ×180프레임 =1440. 각 옷/성장 단계가 몸과 같은 cel·sprite transform을 사용하는지 확인. 0/30/59/90/120/179 대표칸에서 얼굴 가림·몸 이탈 없음. 의상 파일·코드 변경0.
- smooth18.png: 60Hz 연속12프레임(.467~.650s), 위 이전/아래 이후, 각 성체·새끼, 동일 x눈금.
- smooth18_before.gif / smooth18_after.gif 및 같은 이름의 무손실 .webp: 3초, 성체/새끼와 의상3종. 반복 재생 시 3초에서 시작 위치로 돌아가는 것은 검수물 루프 컷이다. 색 확인은 무손실 WebP 권장.

## 변경 감사와 테스트
- PCK 변경은 design/fennec-v1/walk5/build/{adult.png,baby.png,manifest.json} 정확히3개. 다른 모든 PCK 항목/런타임 스크립트 및 animal-packs 전체 해시 동일. 고양이 롤백 상태, UI14, speed15 평균속도, raccoon 색 유지.
- 소스 assets/ 및 기존 design/fennec-v1/walk5/는 쓰지 않고 smooth18/resources/ 후보 오버레이만 생성.
- 회귀21: 14 PASS + 기준선과 오류 signature/개수/exit/timeout까지 같은7 FAIL, 신규 회귀0. 기준선/후보 로그와 원인 목록 동봉. 최종 후보 SHA에 테스트 결과 연결.
- 걷기 검사 변경은 격리 사본 build/tests/walk_gait_v1_test.gd의 fox cel_hold 고정 기대값 **한 조건**만 새 smooth18 linear 계약으로 갱신. 나머지 약10만 검사 유지, 기준선에도 PASS. 원본 테스트를 그대로 후보에 돌리면 이 낡은 기대값2개만 실패하며 original-gait.log로 보존. 설치 PCK 안 원본 테스트 및 저장소 원본 테스트는 변경하지 않음.
- smooth18_test.gd: 2412 checks PASS, 60Hz 2400tick 좌우·성체/새끼 연속성/속도 검사. 예전 speed15_test의 1.4667초 고정 계약은 새 cadence 검사로 대체.
- install_prepared18.py read-only preflight PASS. Python 설치기4개 테스트 PASS(프로세스 범위, 임시 가짜 설치/백업/LATEST, 실패 rollback, 실제 read-only preflight). 테스트 중 APPLIED 출력은 임시 가짜 설치본만 뜻함; --apply CLI 실행 없음.
- 기본 실행은 읽기 전용. 사용자 --apply 시에만 output/v1-fennec-smooth18-20261124 백업/롤백/LATEST/격리 설치 후 테스트. v1 경로 및 저장소 루트 정확 일치 Godot만 차단, 하위 typing-pet-haru/다른 프로젝트/v2 허용. 자기 해시 제외, 나머지 자원·검수·로그 해시 검증.

## 근거·검사하지 않은 항목
근거: build/baseline/main/scripts/smooth_species_motion.gd:111/116, build18.py:12/28/39, fit18.py:19, verify18.py:7, install_prepared18.py:12/24/38/45. 재현 순서: inspect18 → before-diagnose → build18 → proof18 → fit18 → package18 → after-diagnose/contact/render/검사 → finalize18 → install_prepared18(인자 없음).
미검사: 실제 설치/설치 후 실플레이, 장시간 사용자가 느끼는 1초 cadence 선호, 모든 DPI·다중 모니터, 발 접지 수직 오차, 모든 의상 색6종. 실프로세스 CIM 범위는 mock으로 검사했으며 실행 중인 다른 앱을 종료하지 않았다.

## 작업 중 기록
# Candidate18 진행
설치본 SHA·걷기 코드 조사 시작. 설치·--apply 금지, 기존 원화/얼굴/선/색 보존.

실측: 설치 main 058820327b0501d192d4f999aa3ff77b58f85240b36f58f7c3f784c81885e596, cat 원복 SHA 확인. 여우 주기1.466667s, 성체9.066787/새끼8.329655px/s. 240tick/주기에서 정지 tick87.08%, 최대1tick 점프1.441px; 고양이/너구리는 정지0%. 60칸 중 완전중복0, 원화 변경 없이 재타이밍 후보 검토.

추가 검사: 원본 walk_gait_v1_test의 fox 전용 cel_hold 고정 기대값만 새 linear 계약과 충돌. 작업 폴더 사본에서 smooth18 method일 때 linear를 요구하도록 한 조건만 갱신하고 나머지 약10만 검사를 유지. 원본 테스트/설치 PCK는 변경하지 않음.

최종 후보 검사: 두 주기×성체/새끼×좌우×4 subpixel×240시점 = GPU7680칸. 접지 구간 및 주기 경계 연결 모두 성체≤3.0px, 새끼≤2.5px. 실제60Hz 전후 렌더에서 정지115/179→0/179, 성체최대 위치증분1.441→0.151px. 주기1.0s/성체9.0668·새끼8.3297px/s. 기존 포즈4개 RGBA해시 정확일치. 전후 PNG/GIF/무손실WebP 저장. 최종 preflight 준비 중.
