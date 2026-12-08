# 사막여우 행동 이식 2차 — candidate10 준비 완료 (미설치)

- 완료: 2026-11-17 23:59 KST, 요청 후 약 15분. 설치 PCK·사용자 저장·커밋은 변경하지 않음.
- 후보: deployment10/DesktopFriends.candidate10.pck (이 SUMMARY 기준 상대 경로).
- before SHA256: 62ba48384e3d50f07abe7bf762f4db436f8833c6c1f58e637eec1e6d2e98bc1e
- candidate SHA256: 46712bdbb017adfa5faaea1aa7db542f0489b36b6cc6fb6ddb5422caef740e32
- 설치 스크립트: ../install_prepared10.py. 기본 실행은 읽기 전용 preflight; --apply는 사용자가 수동 설치할 때만 사용.
- 요청 외부 출력: C:/Users/rlagk/Documents/복슬복슬펫/output/v1-fennec-actions10-20261117. 현재 샌드박스 쓰기 범위 밖이므로 이 세션에서는 미생성. 스크립트 OUTPUT에 설정됨.

## 시트 및 정합
|은행|성체·베이비 경로|형식|
|S/carry|assets/species-v3/fox/{adult,baby}-carry.png|4096×256, 16칸, 1.4초, 0·15=새 idle|
|B/struggle|assets/struggle-v1/fox/{adult,baby}.png|2048², 8열·60칸, 1.4초 순환|
|D/dizzy|assets/dizzy-v1/fox/{adult,baby}.png|1024×256, TL→TR→BL→BR 4칸|
|전환|assets/hold-transitions-v1/fox/{adult,baby}/{pickup,idle_entry,carry_entry,release0..3,recover}.png|각 2048×768, 8열·17칸|
- walk5 눈 간격·눈 중점 x 및 root (128,232), 기준 높이 197로 등록. B grip=(128,164). 베이비는 같은 픽셀을 성장 배율로 축소.
- carry 키는 3·6·9·12칸, 대기 매달림은 TR(6). pickup은 idle→놀란 TL→편안한 TR. 기존 pickup .24초, entry .32초, exit .28초, recover .36초 유지.
- build_hold_transitions.py의 build_case 재사용. 전환 endpoint는 투명 RGB까지 원본과 일치. 기존 주황 여우 자산은 build2/before/에 보존.
- 일반 RIFE 사용. 반투명 내부/불투명 중복 윤곽을 제외한 프레임을 순서대로 재배치; 역행 없음, 동일 그림 연속 최대 2칸. 놓기 중앙 구간은 고스트 제외로 빠른 포즈 전환이 남음.
- 분리 성분 제거 픽셀(포즈별): {"carry":[0,0,0,0],"struggle":[0,0,0,0],"dizzy":[0,839,423,288]}. 런타임 말풍선·어지럼 링은 기존 효과 유지.

## 근거 및 바뀐 파일
- scripts/generated_species_art.gd:37,112,180 — carry/land 허용, fox 전환 우선, TR 대기 키.
- scripts/hold_transition_art.gd:19,35 / struggle_art.gd:29,46 / dizzy_art.gd:13 — fox idle 우회 제거, 새 PNG 직접 읽기, 197 기준 높이.
- scripts/desktop_pet_view.gd:312,322 — 새 dizzy root·높이 및 carry/land/dizzy 최종 렌더 허용.
- 위 5개 런타임 스크립트, fox 시트 22개·manifest 2개, design/hold-transitions-v1/fox 입력 포즈, actions/*10.py·render_actions10.gd, tests/fennec_actions10*_test.gd 추가/변경.
- candidate는 설치본 복사본에 이번 29개 리소스만 패치. 나머지 리소스 SHA 불변; 다른 종 이미지 변경 0. patch-audit.json 참조.

## 검사 및 검수물
- 새 행동 330 checks PASS; 1차 회귀 566 checks PASS; 놓기 경계 50 cases/성체·베이비 PASS; 걷기 32 banks·100,663 checks PASS.
- 설치 복사본+패치의 실제 Godot 4.7.2 SubViewport/OpenGL RTX 3070 렌더 440프레임 PASS. 별도 APPDATA, 실제 플레이 저장 접근 없음.
- review_carry/struggle/dizzy.png 및 review_hold_*.png: 전신 2배·번호·바닥선. render_carry/struggle/dizzy/scenario.png: 성체·베이비 전체 촬영 프레임.
- validation.json=PASS; visual-review.json=PASS; install_prepared10.py 기본 preflight=PASS. 후보·검수물·소스·입력 해시를 게이트로 고정.
- 검사하지 않음: --apply 실제 설치/롤백, 실제 데스크톱 창에서 수동 마우스 드래그·다중 DPI/모니터. 시나리오는 실제 렌더러에 결정적 시간/행동 상태를 입력한 검수.
- Godot 공통 root certificate store 경고가 있었으나 SCRIPT ERROR/Parse Error는 없음.
