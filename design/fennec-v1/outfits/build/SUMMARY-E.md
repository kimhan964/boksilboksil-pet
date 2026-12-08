# Candidate13 — short-legged fennec + corrected outfits
완료: 2026-11-18. PREPARED_NOT_INSTALLED / quality PASS / preflight PASS.
- 시작 설치 SHA: a53a8ca90f5bb27b6feee8843cc4595410e62bfb746491c9aeca70e68bd679aa (변경 없음).
- 후보 SHA: fca402a85cb47073a414c594804c79a27355336ace1c1a5a06620bf264dc008e.
- 후보: deployment13/DesktopFriends.candidate13.pck; 수동 설치기: ../install_prepared13.py. 기본 실행은 읽기 전용 preflight, 명시적 --apply만 설치/백업/롤백/LATEST-RUNTIME/설치 후 테스트 실행.
- --apply 출력 예정: C:/Users/rlagk/Documents/복슬복슬펫/output/v1-fennec-outfits13-20261118. 이번 작업에서는 설치 폴더/외부 출력 폴더에 쓰지 않았고 커밋하지 않음.
- short 승인 원화 16종으로 idle·jump, S 11행동×16칸, struggle 60칸, stumble/sneeze 각 60칸, emotions 4칸, hold 8종×17칸 재생성. 성체/새끼 동일 그림을 런타임 축소 공유.
- S: eat/drink/pet/carry/look/sniff/wave/stretch/groom/rub/toy. 점프 0.9초·struggle 1.4초·기존 행동 duration 유지; emotion 4번째 지루함 그림은 기존 sleepy 슬롯에 연결.
- walk5 short_2 기준 눈 간격/눈중점/바닥 정합, 분리 성분 제거, 일반 RIFE v4.6 및 고스트 선별. 투영으로 넓어진 sniff 포즈는 꼬리 잘림 방지를 위해 캔버스 한계까지 축소. 행동/hold 연속 동일 그림 최대 2칸; 점프는 기존 명시적 홀드 타이밍 유지.
- 생활(home)·잠·쉬기·어지러움 13개 파일 해시 보존. 후보 패치 감사로 나머지 설치 자원도 바이트 보존; 다른 종 자원 변화 0.
- 새 idle로 의상 36 PNG+manifest 재정합. 조끼 좌우 가슴/배 연결 패널·단추 유지, 망토 양어깨 폭 유지, fox 누운 잠 의상 숨김. state/wave 연결 및 착용 중 home/slapstick 차단 유지.
- 실제 후보 PCK+게임 View/SubViewport: render_short_all.png 170프레임(성체/새끼·17행·걷기 비교), render_outfits.png, render_wave.png, render_outfits_raccoon_sleep.png 갱신.
- 새 short 테스트 781검사, 의상 168, home 264, 기존 행동 830, hold 330, release 경계 50, walk 100663검사/32은행 및 GPU 렌더 2종: 총 9개 테스트 모두 PASS. 너구리/곰 비교 48이미지 픽셀 동일.
- 의상 GPU 차분: 몸 밖 0 / 얼굴 영역 0, 조끼 idle/eat 성체·새끼 최대 연결 성분 100%, 잠 6경우 의상 차분 0. validation.json 및 visual-review.json에 해시로 결속.
- 변경 파일: ../build_outfits13.py, ../prepare_patch13.py, ../run_validation13.py, ../render_short13.gd(신규), ../assemble13.py, ../check_quality13.py, ../install_prepared13.py; actions/build_short13.py(신규), tests/fennec_short13_test.gd(신규), tests/fennec_actions12_previous_test.gd(rest 보존 endpoint 검사), fox 자원/파생 포즈/검수물. 이전 의상 수정 코드 outfit_layer.gd/outfit_mask.gdshader 및 generated_species_art.gd 패치는 유지.
- 근거: actions/build_short13.py:10,28,45,50,73,89; outfits/build_outfits13.py:20,53; scripts/outfit_layer.gd:113,130; scripts/generated_species_art.gd:69; outfits/check_quality13.py:48; outfits/install_prepared13.py:17,39.
- 재생성: actions/build_short13.py → outfits/build_outfits13.py → 새 deployment13 디렉터리에서 prepare_patch13.py → run_validation13.py 및 check_other13.py → 시각 검수 기록 → check_quality13.py → install_prepared13.py(기본 preflight). 기존 후보 증거는 덮어쓰지 않고 보존할 것.
- 직전 의상 완료 상태는 before-short/ 및 deployment13-before-short/에 보존. 행동 원본 대체 전 파일은 actions/short/build/before/에 보존.
- 검사 안 함: 실제 설치(--apply)/실사용 저장/데스크톱 직접 상호작용·장시간 재생·모든 의상 색상×모든 행동 프레임 조합. 자동 테스트와 표본 GPU 렌더를 완료한 상태이며 전체 저장소 테스트를 주장하지 않음.
- 참고: Godot가 시스템 인증서 저장소 경고를 출력했으나 스크립트/파싱 오류 없이 각 종료코드 0 및 PASS 마커 확인.
