from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'SUMMARY.md';t=f.read_text(encoding='utf-8')
t=t.replace('baf87745290538891cd20d8660d2ae0812e2795263b5a504433965a27abb1798','e9578f81dad6d8ed9077523f399d4d480652e845ebc5d3961c846966b5fa79bc')
t=t.replace('53,556 checks PASS; request21_policy_test:85 checks PASS','66,561 checks PASS; request21_policy_test:85 checks PASS (총66,646)')
t=t.replace('요청 만족 후 별도 깊은 기대기 유지 타이머는 없고 기존 stroke 기울임과 happy/큰 하트 반응을 사용한다. 느긋한 종의 접근 속도는 기존 종별 걷기 속도 그대로다.','이전 미완료였던 깊은 기대기1.2초 유지와 느긋 그룹의 요구 접근0.75배를 이번 수정에서 구현·검증했다.')
t=t.replace('새침/수줍음 문구는 성격별 고정 선택이 포함되며 모든 성격에서2~3문구 무작위라는 세부 조건은 완전히 충족하지 않는다.','새침/수줍음 문구를 요구별2개 무작위 목록으로 바꿨다. 다른 성격은3개 목록이다. 모든 종·연령에서 선택 범위와 모든 선택지 도달을 검사했다.')
t=t.replace('이번 후보는 위 세부 제한을 포함한 검토용이다.','이번 후보는 요청한 세부 수정4건을 반영한 검토용이다.')
t=t.replace('동일한 연속 프레임을 인코더가 합쳐 최종 GIF는413,WebP는406프레임이다.','동일한 연속 프레임을 합친 최종 GIF/WebP 프레임 수는 visual-review.json에 기록한다.')
revision='''## 이번 검토 수정
- 원인: requests.pointer_release→finish 이후 motion.pet→context_reactions.play("pet")가 reaction_words를 덮었다. View는 표정 대사를 voice_text보다 먼저 그려 기존 pet 문구가 보였다.
- pet()/bonded/2.2초 cooldown 호출은 그대로다. 요구별 성공 문구2개 중 무작위 선택,기존 release 처리 뒤 happy/voice_text/reaction_words 적용,View에서1.8초 우선 표시한다. 버둥/낙하/어지럼은 우선이며 새 pointer_begin은 표시를 해제해 평소 클릭 context를 보존한다.
- pet: 헤헤 좋아~/포근해~, more: 행복해~/최고야!, hug: 포근해~/따뜻해~, five: 짝!/나이스!, watch: 헤헤…/봐줘서 좋아, peace: 화해!/이제 괜찮아.
- 느긋 그룹의 request21 approach에만 advance_travel 입력 delta×.75. 기존 smooth stride의 age/phase와 이동 곡선을 같이 진행한다. 평소 여행/다른 성격/걷기 자산은 불변. 16종×2연령×3Hz에서 대조군을 .75시간 진행한 좌표/걷기 위상과 비교했다.
- pet 충족 후 같은 누름에1.2초 deadline을 부여하고 기존 감쇠 스프링 목표를±.065로 둔다. 계속 문지르면 유지,손을 떼면 목표 해제 후 기존 스프링으로 정확히0에 복귀한다. carry/struggle 제외 규칙은 그대로다.
- 추가 검사는 실제6종 충족 입력 뒤 두 문구 필드/표시,평소 단일 클릭 복귀,모든 성격의 무작위 범위/선택지 도달,30/60/144Hz의 기대기와 속도/위상을 포함한다.
- 이번 수정으로 gate 허용 목록을 늘리지 않았다. 기존 승인된 정확한 pointer 계약 차이와 resource9→11만 유지한다.

'''
t=t.replace('## 구현과 우선순위',revision+'## 구현과 우선순위')
f.write_text(t,encoding='utf-8')
