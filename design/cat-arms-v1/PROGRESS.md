# 고양이 양손(cat-arms-v1) 진행 상황

## 2026-11-24 예약 실행
- **멈춤 사유:** Varco MCP(varco-3d) 로그인이 거부됨. 다시 인증해야 함(Claude Code에서 `/mcp`). 새 그림을 그릴 수 없어서 2단계 이후는 진행하지 않음.
- 사용한 Varco 포인트: 0. Codex 호출, 빌드, 설치는 하지 않음.

## 1단계: 키 시트 검수 결과(흰 배경에서 기존 adult-idle, walk-v14/cat/adult와 나란히 놓고 직접 확인)
- **keys_1.png:** 4칸 모두 양 앞발이 보이고, 반다나 색과 줄무늬 꼬리가 기존 고양이와 맞음.
  - 기존과 다른 점: 얼굴 흰 부분이 좁음(기존은 주둥이에서 이마까지 흰 무늬), 눈이 더 크고 볼터치가 진함, 배의 흰 부분이 작음.
  - 걷기 자세: 위 두 칸과 아래 두 칸이 서로 다르긴 하지만 차이가 작음. 먼 다리를 어둡게 칠한 표시도 약함.
  - 판정: **조건부 후보.** 다음에 고칠 때 원본으로 쓰기에 가장 적합함.
- **keys_2.png:** 눈 주위에 갈색 너구리 무늬가 남아 있음. 너구리 원본의 특징이 섞인 것이므로 **불합격.**

## 다음에 할 일(Varco 재인증 후)
1. keys_1을 원본으로 한 번 더 EditImage(50포인트). TextInput에 다음 내용을 추가:
   - "white muzzle blaze extending up between the eyes, large white belly, NO dark eye patches"
   - "four clearly different walk poses: near paw forward, far paw passing, far paw forward, near paw passing"
   - "far legs slightly darker"
2. 통과한 키 시트로 작업 지시서 2단계(행동 시트 2x2)부터 이어서 진행.
