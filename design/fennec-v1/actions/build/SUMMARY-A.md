# 사막여우 행동 이식 1차 — candidate9 준비 완료, 미설치

- 작업: 2026-11-17 14:25~14:40 UTC (23:25~23:40 KST), 요청한 20분 이내.
- 결론: idle/점프 교체, eat/drink/sleep/pet 16칸 성체·베이비 시트 및 라우팅 이식 완료. 후보 PCK에서 검사 통과. 설치 PCK 직접 수정·커밋·push·배포 없음.
- 설치 원본 SHA256: 463ba6c34c1eca5e50e699f328f440b9d0758e918b2b513e58a5ece454c48f3f
- 최종 candidate9 SHA256: 62ba48384e3d50f07abe7bf762f4db436f8833c6c1f58e637eec1e6d2e98bc1e
- 최종 후보: build/deployment9/DesktopFriends.candidate9.pck (initial-review, review2 하위의 후보는 이전 검수본이므로 사용하지 않음).
- 요청한 외부 출력 C:/Users/rlagk/Documents/복슬복슬펫/output/v1-fennec-actions9-20261117 은 쓰기 허용 루트 밖이므로 이번 세션에서 생성하지 못함. 결과는 이 프로젝트 안에 보존했고 install_prepared9.py의 OUTPUT은 요청 경로임.

## 아트와 정합
- 입력 원본 idlejump_2.png, eat_1.png, drink_1.png, sleep_1.png, pet_1.png는 변경하지 않음. 실제 파일에는 RGBA 알파가 있어 보존; 주 캐릭터 연결 성분 외 효과선·작은 성분 제거.
- walk5/build/key_0.png의 눈 간격 40.8147px, 눈 중점 x=138.4791, alpha>=128 바닥 y=233에 정합. 원본 눈/입/손 수동 랜드마크, scale/translation/제거량은 build-report.json에 기록.
- 기준 root=(128,232), reference_height=197; 성장 배율만 달리하여 baby는 성체 원화를 그대로 공유.
- 각 S 시트 4096x256, 16칸, count=columns=16, 0·15=새 idle. durations: eat/drink 3.2, sleep 3.6, pet 2.4. 식사 실제 재생시간 5.5초는 기존 eating_timing을 유지.
- 일반 RIFE v4.6 전체 이미지 보간, 각 구간 12개 중 시간순으로 깨끗한 샘플 선택. 소스 프레임을 부분 변형하거나 runtime crossfade하지 않음.
- 수동 검수 고스트 홀드: eat[1]=[0], drink[10]=[9], sleep[1]=[0], pet[8]=[9]. 각 시트 고유 그림 14, 동일 그림 연속 최대 2. 점프의 기존 자세 유지 시간은 별도이며 변경하지 않음.
- 네 시트 최대 내부 반투명 픽셀: eat17 / drink11 / sleep9 / pet18 (게이트 <=20). 바닥 범위: eat0 / drink0 / sleep1 / pet0 px.
- 점프는 idlejump_2 TL/TR/BL/BR의 4자세를 사용하고 jump_gait의 0.9초, 이륙0.12, 착지0.54, 회복0.66 규칙 유지. fox만 이미 정합된 raw bank를 사용하여 옛 settle/면적 재정합을 우회.

## 라우팅과 코드 근거
- scripts/generated_species_art.gd:37,112,123,204: 네 행동만 새 PNG bank 사용, old image-storage의 주황 여우 WebP 인덱스 우회, 들기 fallback이 새 행동을 덮지 않도록 함.
- 같은 파일:166: 장시간 수면은 6~10칸에서 반복; 깨며 눈 비비는 자세는 종료 구간에만 사용.
- 같은 파일:207: 새 시트의 mouth/hand와 고정 root 적용. 종별 옛 주황 여우 mouth 보정은 이 네 행동에 적용하지 않음.
- scripts/desktop_pet_view.gd:281,320: fox pet_hold 및 마지막 fallback이 새 행동을 덮어쓰지 않음.
- scripts/character_size.gd:34, scripts/fennec_prototype.gd:19: 정합된 새 프레임의 눈 크기/카메라를 면적 기반 재확대하지 않음.
- scripts/jump_gait.gd:41: fox의 정합된 새 점프 bank 및 정확한 idle 종료 사용; 다른 종 경로 보존.
- 공유: 식사 meal/bowl/snack/hand_feed/home_food, drink/home_water, doze, pet/cuddle 및 react pet/yum/full/gift/nest.
- 그림 없는 look/sniff/groom/stretch/rub/rest/home/hold/struggle/dizzy/slapstick/outfit은 기존 fallback 유지. water 물그릇은 기존 sniff 매핑이므로 이번 컵 자세 drink 이식 범위에 포함하지 않음.

## 검수물과 결과
- build/review_{idle,jump,eat,drink,sleep,pet}.png: 16칸, 전신 2배, 번호·바닥선.
- build/render_{idle,jump,eat,drink,sleep,pet}.png: 성체/베이비 각 1회, 실제 Motion/View + SubViewport GPU 재생 스트립.
- build/frames/: 396개 GPU 캡처; build/render-records.json: 실제 sample/index/scale/mouth/hand/texture hash/경계 기록.
- GPU: NVIDIA RTX 3070, OpenGL compatibility. 설치본 복사 + 19리소스 패치 후보에서 실행; 원본 PCK 및 사용자 저장 미변경. APPDATA/LOCALAPPDATA는 build/isolated-user-data.
- tests/fennec_actions9_test.gd: PASS 568 checks (새 행동, endpoints, final View, 음식 별도 합성/입 위치, 공유 반응, 오래 자기, 미구현 fallback, 두 성장, 다른 종 bank).
- walk_gait_v1_test.gd: PASS 100663 checks, 32 banks, contacts8.
- GPU playback: ACTIONS9_RENDER PASS; 6행동 x 2성장 x 33샘플, 빈 그림·body clipping·runtime crossfade 없음.
- check_quality9.py: PASS. validation.json은 최종 후보 SHA, source/artifact 해시, 테스트, 시각 검수와 연결.
- install_prepared9.py 기본 실행: ACTIONS9 PREFLIGHT PASS. --apply 미실행. 이전 SHA 불일치, 품질 FAIL/미검수, 파일 해시 변경, 관련 게임 실행 중에는 설치 차단. 수동 적용 시 요청 OUTPUT에 백업/rollback/검사 기록을 남김.
- git diff --check(수정 runtime scripts): PASS. LF/CRLF 안내만 있음.
- 첫 GPU 검수는 연속 사례의 sleep-exit transition 때문에 assert 후 timeout; 검수 사례 사이 상태 초기화 후 최종 후보에서 전체 성공. 이전 timeout은 성공으로 계산하지 않음.

## 변경 파일
- runtime 5개: scripts/{generated_species_art,desktop_pet_view,character_size,fennec_prototype,jump_gait}.gd
- assets/fennec-v1/{adult-idle.png,adult-jump.png,hop.json}
- assets/species-v3/fox/{adult,baby}-{eat,drink,sleep,pet}.png 및 manifest.json
- design/fennec-v1/walk5/build/{adult,baby}-idle.png (걷기 본체 PNG·주기·travel/root-offset manifest는 변경하지 않음)
- tests/fennec_actions9_test.gd
- design/fennec-v1/actions/{build_actions9.py,prepare_patch9.py,run_validation9.py,render_actions9.gd,check_quality9.py,install_prepared9.py} 및 build/ 산출물.
- 후보는 설치본 스크립트에 이번 변경만 문맥 병합. 예전부터 있던 workspace 변경분을 통째로 패키징하지 않음. 원본과 비교해 명시한 19개 외 리소스 해시 동일.

## 실행 안내 / 미검사
- 이 폴더의 install_prepared9.py를 인자 없이 실행하면 읽기 전용 사전검사만 함. 실제 설치는 이 세션에서 실행하지 않음.
- 미검사: 실사용 창/마우스 드래그/다중 모니터·DPI/장시간 플레이, 전체 105행동 최신 재감사, 구매판·권한·릴리스 패키징, 실제 설치 및 rollback 실동작.
- 기존 fennec_routing_test는 모든 행동을 idle로 기대하는 구판 계약이 있어 이번에는 새 범위용 fennec_actions9_test로 검증; 전체 기존 suite 통과라고 주장하지 않음.
- 시스템 인증서 저장소 읽기 경고가 Godot 로그에 있으나 script parse/runtime 오류 없음; 네트워크/결제 검증은 수행하지 않음.
