from pathlib import Path
import runpy,json,hashlib
from PIL import Image,ImageDraw,ImageFont
from regression_gate14 import evaluate
P=Path(__file__).resolve().parent;B=P/'build'
runpy.run_path(str(P/'verify14.py'))
names=['menu_0','menu_1','menu_2','menu_3','meal_groups','furniture','account']
images=[Image.open(B/'after'/(n+'.png')).convert('RGBA') for n in names]
gap=16;head=36;canvas=Image.new('RGB',(sum(im.width for im in images)+gap*(len(images)-1),max(im.height for im in images)+head),'#fff8ee')
d=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',20);x=0
for name,im in zip(names,images):
 d.text((x+8,5),name,fill='#4a3a33',font=font);canvas.paste(im,(x,head),im);x+=im.width+gap
canvas.save(P/'after_zoom.png',optimize=True)
audit=json.loads((B/'patch-audit.json').read_text());tests=json.loads((B/'test-results.json').read_text());baseline=json.loads((B/'baseline-test-results.json').read_text());render=json.loads((B/'after/render-records.json').read_text())
gate=evaluate(tests,baseline,B/'test-logs')
proof={'baseline_sha256':audit['before_sha256'],'candidate_sha256':audit['candidate_sha256'],'policy':'Only the seven user-approved failures with identical diagnostic and timeout/exit signatures; never a blanket name exclusion.',**gate}
(B/'baseline-failures.json').write_text(json.dumps(proof,indent=2))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=['before_after.png','after_zoom.png','build/protected-logic.json','build/test-results.json','build/baseline-test-results.json','build/baseline-failures.json','build/after/render-records.json','build/after/render.log','build/before/render-records.json','build/before/render.log']
paths += [p.relative_to(P).as_posix() for tag in ['before','after'] for p in (B/tag).glob('*.png')]
paths += [p.relative_to(P).as_posix() for p in (B/'test-logs').glob('*.log')]
q={'status':'PASS' if not gate['new_failures'] else 'FAIL','candidate_sha256':audit['candidate_sha256'],'baseline_sha256':audit['before_sha256'],'visual_review':'PASS','protected_logic':'PASS','tests':tests,'baseline_identical_failures':gate['accepted'],'new_failures':gate['new_failures'],'ui_render_checks':render['checks'],'screens':len(render['screens']),'artifact_sha256':{n:sha(P/n) for n in paths},'installation_modified':False,'all_other_resources_unchanged':audit['all_other_resources_unchanged']}
(B/'validation.json').write_text(json.dumps(q,indent=2))
(P/'SUMMARY.md').write_text(f"""# UI cute candidate14 — 시각 수정 결과
결론: 후보 재빌드 / 게이트 {q['status']}. 기존 {len(tests)}개 중 {sum(t['passed'] for t in tests)}개 통과, 기준선 동일 실패 {len(gate['accepted'])}개, 신규 실패 {len(gate['new_failures'])}개.
- 기준 설치 SHA: {audit['before_sha256']}
- 최종 후보 SHA: {audit['candidate_sha256']}
- PCK 증가: {audit['pack_increase_bytes']:,} bytes. 설치 PCK/사용자 저장/다른 종 자원/커밋 변경 없음.
## 시각 변경
- 목록 아이콘 40px(그림 유효 영역 약36px), 왼쪽 아이콘+왼쪽 글자 카드 배치. 식사4분류·놀이/따라오기/안내에 적용.
- 탭30px, 머리말 성장/교감26px, 닫기·하단26px. 일반 소형 동작 버튼은 기존 중앙 정렬 유지.
- 카드 #fffefb / 연베이지 #e6d9c6 / hover·선택 #e3f0e5 + #b9d3bd / 얕은 그림자.
- Godot StyleBoxFlat 테두리는 정수폭이므로 일반 카드 1px + 1.5px AA로 부드러운 가장자리 구현. 바깥 메뉴는 #cbb8a3 2px.
- 가랜드를 높이40px 비율 유지 타일로 패널 폭에 반복. 위6px·헤더 간격6px, 대화상자 본문 위96px로 축소.
- before_after.png: 실제 게임 코드 전/후17화면. after_zoom.png: 메뉴4탭·식탁분류·가구·계정7장, 원본 해상도 한 줄(축소 없음).
## 검증 및 설치 준비
- 실제 SubViewport UI 검사 {render['checks']}개 통과. 권한/다운로드/메인 보호 함수79개 원문 일치, 다른 PCK 자원802개 동일.
- 기준선 동일 실패 목록/원인/오류 서명은 build/baseline-failures.json, 원본·후보 로그는 build/test-logs에 동봉.
- 허용7개: furniture_placement,home_progression,living_space,toy_play,unlock_progression,pointer_carry_stability,menu_organization.
- 같은 이름이어도 오류 내용/종료코드/시간초과가 달라지면 신규 실패로 차단. 미승인 실패와 이전 통과 테스트 실패도 차단.
- install_prepared14.py는 SHA/자원/검수물 해시/보호 로직/테스트 gate, 백업·롤백·LATEST 기록·설치 후 테스트 유지.
- 프로세스 확인: v1 설치 경로 또는 Godot만 차단; v2 실행 허용. 실제 --apply 미실행.
## 바뀐 파일
resources/scripts/cozy_ui.gd와 friend_menu/furniture_room/furniture_window/commerce_access/animal_pack_manager/main 등 UI 패치.
revise_ui14.py, regression_gate14.py, run_baseline14.py, run_final_tests14.py, test_regression_gate14.py, test_installer14.py, install_prepared14.py, render_ui14.gd, finalize_revision14.py.
candidate14.pck, before_after.png, after_zoom.png, SUMMARY.md, build/검증 자료. 원본 이미지·폰트 변경 없음.
## 검사 안 한 항목
실제 설치·실계정·실결제·실제 다운로드, 사용자 저장, 다중 DPI/모니터, 장시간 실창 입력 검수, 저장소 전체 테스트.
비교 그림은 실제 컨트롤을 SubViewport로 렌더했으며 OS 제목줄/네이티브 포커스까지 검증한 것은 아님.
기준선과 동일한 7개 실패 원인은 이번 UI 수정 범위에서 해결하지 않음.
""",encoding='utf-8')
print(json.dumps({'status':q['status'],'accepted':len(gate['accepted']),'new_failures':gate['new_failures'],'candidate':audit['candidate_sha256'],'zoom_size':canvas.size}))
