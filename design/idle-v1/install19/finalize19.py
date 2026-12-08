from pathlib import Path
import json,hashlib,datetime,time
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
load=lambda n:json.loads((P/n).read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=load('patch-audit.json');q=load('validation.json');g=load('geometry-checks.json');v=load('visual-review.json');it=load('installer-tests.json')
 assert all(x['status']=='PASS' for x in [q,g,v,it])
 assert q['candidate_sha256']==a['candidate_sha256']==sha(P/'candidate19.pck')
 candidate=[x for x in q['tests'] if not x['baseline']]
 baseline=[x for x in q['tests'] if x['baseline']]
 idle=load('idle19_test-candidate.json')
 # The gait fixture must be precisely the supplied current source, modulo line endings/BOM.
 assert (P/'tests/walk_gait_v1_test.gd').read_text(encoding='utf-8-sig')==(ROOT/'tests/walk_gait_v1_test.gd').read_text(encoding='utf-8-sig')
 bankcount=len(list((P/'resources/assets/idle19').glob('*/*.png')))
 assert bankcount==31 and len(idle['species'])==32 and not idle['failures']
 maxshift=max(s['max_transition_warp_px'] for s in g['banks'].values())
 maxclamp=max(s['max_entry_clamp_correction_px'] for s in g['banks'].values())
 lines=[
 '# candidate19 설치 준비 결과',
 '',
 '**후보 준비 완료. 실제 설치 --apply는 실행하지 않았습니다. Claude가 최종 설치를 수행합니다.**',
 f'- 기준선 SHA256: {a["baseline_sha256"]}',
 f'- 후보 SHA256: {a["candidate_sha256"]}',
 f'- 후보: candidate19.pck ({(P/"candidate19.pck").stat().st_size:,} bytes), 31개 신규 idle bank. 고슴도치 포함.',
 '- 토끼 성체 기존 idle 유지. 여우 두 연령은 같은 성체 원화 bank를 공유. 시안의 깜빡임 제외 결정 유지.',
 '',
 '## 구현과 경로',
 '- 설치 PCK에서 추출한 baseline/scripts를 기준으로 수정. 저장소 runtime 소스는 수정하지 않음.',
 '- generated_species_art.gd의 sample을 얇은 wrapper로 만들고 원래 본문은 legacy_sample19로 보존.',
 '- smooth_species_art.gd의 1장 idle, fennec_prototype, rabbit_pilot_art 직접 helper는 그대로 유지: jump 및 다른 행동의 idle 참조/팔레트/크기 계산을 오염시키지 않기 위해서.',
 '- 최종 sample의 action=idle이면서 motion.phase=idle, 비잡기/비착지/비기쁨/비집행동일 때만 idle19_art.apply가 texture를 교체. 현재 view 렌더 경로의 여우 특례와 토끼 새끼도 이 wrapper를 통과.',
 '- 0번 칸으로 진입, 개체 instance ID 기반 0~0.72초 정지 후 manifest 주기(3.6~6초) 재생. 주기 자체는 변경하지 않음. 재진입은 0번부터.',
 '- bank/float32 field는 필요 종만 지연 로드. 기존 Smooth와 같이 이전 종 bank/field cache를 제거. 여우 baby는 adult cache 공유.',
 '- bank/metadata 부재, PNG decode 실패, 잘못된 sheet 크기, field 부재/길이 오류는 기존 sampler 결과로 fallback. 실패 decode는 캐시.',
 '- SHA256/크기 검증이 있는 immutable animal-packs는 전혀 수정하지 않고 assets/idle19/를 main PCK에 추가. 기존 pack manifest/hash 검증 코드도 그대로.',
 '',
 '## 전환과 의상',
 '- 걷기/행동은 즉시 기존 sampler의 해당 행동 texture를 사용. idle 그림을 기다리거나 동작 시작을 늦추지 않음.',
 '- 떠나는 idle의 실제 torso/ear/tail field 계수를 새 행동에 최대 160ms 적용한 뒤 smoothstep으로 0으로 복귀; 이중 실루엣 crossfade 없음.',
 f'- 추가 잔여 변형 상한 {maxshift:.7f}px(부동소수점 오차 포함 약 2px), 제한 진입 보정 최대 {maxclamp:.6f}px.',
 '- 위 상한은 신규 idle 잔여 변형의 원화 256px 좌표 기준. 기존 walk 원화 포즈 자체의 실루엣 차이까지 2px라는 주장은 하지 않음.',
 '- cape/vest/sweater: 0번 칸 기준 옷 fitting은 고정하고 동일 float32 torso mask × 칸별 x/y 계수를 옷 shader의 역방향 UV에 적용. idle에서는 귀/꼬리 field 제외. 전환에는 몸과 같은 잔여 field/상한 적용.',
 '- GPU probe로 COLOR에 텍스처가 이미 곱해짐을 확인. idle 의상은 변형한 texture/alpha만 사용하고 기존 곱셈 색은 유지해 변형 전 알파가 중복되지 않게 보정.',
 '- body clipping은 현재 그림에 적용하고 옷의 얼굴 경계는 역변형 좌표를 사용. 여우 목 기준도 0번 칸에 고정.',
 '',
 '## 감사와 검사',
 '- Godot의 투명 canvas RGB는 흰색, Python 시안 canvas RGB는 검정이었다. 설치용 bank에서만 완전 투명 RGB/정지칸을 실제 Godot 기준선으로 정규화. 보이는 시안 픽셀 변경 0; 실제 0번 RGBA SHA 일치.',
 f'- PCK 기존 항목 변경 {len(a["changed"])}개, 추가 {len(a["added"])}개, 변경 없는 기존 항목 {a["untouched_entries"]}개. 예상 밖 변경 0.',
 '- 기존 변경 항목: '+', '.join(a['changed']),
 '- 추가: idle19_art.gd + 31 × (PNG bank, JSON 계수/주기, RGBF field). 모든 payload의 SHA256/MD5를 재검증.',
 '- 너구리 색·고양이 원본·여우 smooth18 걷기 자산·UI14·그 밖의 설치 PCK 자산/스크립트는 payload 바이트 동일. animal-packs 전체 파일 SHA도 동일.',
 f'- 같은 23개 suite를 기준선과 후보에 실행: 기준선 {sum(r["passed"] for r in baseline)}/23 PASS, 후보 {sum(r["passed"] for r in candidate)}/23 PASS; 기존 동일 실패 {len(q["baseline_identical_failures"])}개, 신규 실패 0.',
 '- 기존 동일 실패: '+', '.join(r['name'] for r in q['baseline_identical_failures']),
 '- 실패는 오류 메시지/실패 요약/종료코드의 정렬된 signature로 대조. 프로세스를 종료하지 않고 Godot 자체 --quit-after 종료를 사용; 테스트 assert/parse 오류는 정상 통과로 간주하지 않음.',
 f'- IDLE19_TEST {idle["checks"]} checks PASS: 32종/연령 조합, 31 bank의 60칸 진행·0번·주기·재진입·위상 다양성·missing/corrupt PNG fallback·즉시 walk·160ms 복귀.',
 '- 기준선/후보 32개 최초 texture RGBA SHA 동일, 32 × 12개 다른 행동의 texture SHA/index/height/action 동일. walk_gait_v1_test는 요청한 저장소 현재 파일의 사본(내용 동일). smooth18_test도 양쪽 PASS.',
 '- verify_geometry19.py: 31 bank × 60칸의 field/접지/전환/옷 계수 검사 PASS. 원본 field와 패키지 float32 field 완전 일치.',
 '- 최종 GPU frame0은 32개 조합 모두 기준선과 픽셀 완전 동일(채널 차이 0). raw RGBA texture도 동일.',
 f'- 설치 안전 시험 {it["tests"]}개 PASS: 정확한 프로세스 경로 범위, 기준선 불일치/기존 백업 중단, 기본 read-only, 종료 명령 부재, rollback 충돌/복구, 격리된 가짜 설치의 실패 자동 rollback.',
 '',
 '## 실제 게임 코드 렌더',
 '- DesktopPetView + OutfitLayer + shader를 OpenGL SubViewport로 렌더. prewarm만 생략, 본문 렌더 코드는 실제 후보/기준선 것 사용.',
 '- baseline 64장, candidate 352장. render_idle.png: 32행 원본/새 0번/호흡 최대. render_outfits.png: 32행 × 의상3종. render_transition.png: 32행 × idle→walk 연속6칸.',
 '- 모든 그룹 contact를 직접 열어 검수. 신체 크기 점프, 새로운 이중 외곽선, 몸과 옷의 뚜렷한 이탈 없음. 기존 스타일/가방/리본 유지.',
 '- Godot은 install19/project.godot 경로 + --main-pack으로만 실행. APPDATA/LOCALAPPDATA는 install19/profile/<test>로 격리.',
 '',
 '## Claude 설치 절차',
 '- 먼저 지정 Python으로 -X utf8 -B install_prepared19.py 실행: 파일 해시/검증 증거/프로세스/기존 백업/용량 read-only preflight.',
 '- 사용자 승인 범위에서 Claude만 같은 스크립트에 --apply를 붙여 실행. 이 작업에서는 실제 --apply CLI를 실행하지 않았음.',
 '- --apply: 기준선 재검사 → output/v1-idle19-20261130/backup 생성 → 독립 rollback.py 생성 → PCK 교체/검증/후보 보관 → LATEST-RUNTIME 기록 → 격리 idle19/smooth18/commerce/walk 검사.',
 '- 테스트/기록 실패 시 백업 PCK/LATEST-RUNTIME 자동 복구. 원래 LATEST가 없었다면 실패 기록을 백업 폴더로 이동(삭제하지 않음). 독립 rollback은 설치 PCK가 기준선/후보 중 하나일 때만 허용.',
 '- 다른 Godot은 종료하지 않음. v1 설치 경로의 프로세스 또는 저장소 루트와 정확히 일치하는 Godot 인자만 차단; install19/v2/typing-pet-haru 등의 하위 프로젝트는 차단하지 않음.',
 '- 현재 환경의 WMI 조회 거부를 확인해 Toolhelp/QueryFullProcessImageName/NtQueryInformationProcess 읽기 전용 fallback 추가. 실제 213개 프로세스를 검사했고 다른 프로젝트 Godot 1개는 차단하지 않음.',
 '- 백업 폴더가 이미 있거나 기준선 SHA가 다르면 중단. 안전 assert를 끄는 Python -O 실행도 거부.',
 '',
 '## 검사하지 않은 항목',
 '- 실제 설치 --apply 및 실제 v1 사용자 저장으로 실행, 배포/외부 업로드.',
 '- 의상 나머지 5색 개별 시각 검수, 실제 모니터 DPI/투명 native 창/마우스 상호작용의 장시간 검수.',
 '- 기존 회귀 7개 오류 자체의 수정(이번 idle 범위 밖).',
 ]
 (P/'SUMMARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 artifacts={}
 for f in P.rglob('*'):
  if not f.is_file():continue
  rel=f.relative_to(P)
  if rel.parts[0] in ['profile','baseline','revisions','installer-sandbox']:continue
  if f.name in ['release-seal.json','candidate19.pck','PROGRESS.md','preflight.log','preflight-report.json']:continue
  if '__pycache__' in rel.parts:continue
  artifacts[rel.as_posix()]=sha(f)
 seal={'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'candidate_sha256':a['candidate_sha256'],'artifacts':artifacts,'apply_executed':False}
 (P/'release-seal.json').write_text(json.dumps(seal,indent=2),encoding='utf-8')
 (P/'PROGRESS.md').write_text('# Candidate19\nCandidate, paired regressions, geometry, visual QA and installer simulations complete.\nNo real installation. Release seal written. Final read-only preflight pending.\nSee SUMMARY.md.\n',encoding='utf-8')
 print('FINALIZED',len(artifacts),'sealed artifacts',len(lines),'summary lines')
if __name__=='__main__':main()
