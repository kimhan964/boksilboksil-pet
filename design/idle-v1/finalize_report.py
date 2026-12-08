"""Write final QA evidence and human-readable handoff, confined to idle-v1."""
from pathlib import Path
import json,hashlib,time,sys
from PIL import Image
OUT=Path(__file__).resolve().parent
report=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
audit=json.loads((OUT/'source_audit.json').read_text(encoding='utf-8'))
preview={}
for ext in ['gif','webp']:
    im=Image.open(OUT/('idle_preview.'+ext));dur=0;hashes=[]
    for i in range(im.n_frames):
        im.seek(i);data=im.convert('RGBA').tobytes()
        dur+=im.info.get('duration',0);hashes.append(hashlib.sha256(data).hexdigest())
    preview[ext]=dict(frames=im.n_frames,duration_ms=dur,size=list(im.size),first_last_identical=hashes[0]==hashes[-1],unique_frames=len(set(hashes)))
    assert dur>=4800 and hashes[0]==hashes[-1],preview[ext]
# WebP image data must be VP8L (lossless); animated containers carry ANMF chunks.
data=(OUT/'idle_preview.webp').read_bytes()
assert b'VP8L' in data
preview['webp']['lossless_vp8l_present']=True
(OUT/'preview_checks.json').write_text(json.dumps(preview,indent=2),encoding='utf-8')
assert report['all_pass']
banks=report['banks'];maxmove=max(v['max_adjacent_geometric_movement_px'] for v in banks.values())
maxwarp=max(v['max_absolute_warp_px'] for v in banks.values())
maxarea=max(v['max_silhouette_area_relative_change'] for v in banks.values())
elapsed=(time.time()-(OUT/'sources_adult.png').stat().st_mtime)/60
lines=[
'# Idle v1 시안 제작 결과',
'',
'31개 신규 bank 완료: 15종 성체·새끼 + 토끼 새끼. 토끼 성체는 기존 설치 시트를 미리보기에만 사용.',
'모든 쓰기는 design/idle-v1/ 내부. 기존 저장소 파일·설치본·animal-packs·사용자 저장은 수정하지 않았습니다.',
'Python + 기존 Pillow/NumPy만 사용. Godot/import/git/설치/외부 전송/삭제/프로세스 종료 없음.',
'고슴도치는 hedgehog PREVIEW ONLY이며 설치 결정은 사용자에게 있습니다.',
'',
'## 바로 보기',
'- idle_preview.webp: 무손실, 16종 × 성체/새끼 32마리, 7.2초. 종별 실제 주기 1회 + 처음/끝 원본 정지. 반복 경계 일치.',
'- idle_preview.gif: 같은 장면, 고정 255색 팔레트. GIF 자체는 색 양자화되므로 원본/색 판정은 PNG·WebP를 사용.',
'- contact_adult.png / contact_baby.png: 흰색 배경, 2배 확대, 16종 각각 한 행, 원본 / 호흡 최대 / 깜빡임(제외 표시) / 귀·꼬리·무게 이동 최대.',
'- contact_{adult,baby}_{1..4}.png: 같은 contact를 4종씩 나눈 확대 검수용.',
'',
'## 검증 결과',
f'- verify_idle1.py: {len(banks)}/31 PASS. 검증 세부값·한계는 verification.json.',
'- 모든 신규 bank: 256×256, 8열 60칸, 2048×2048 PNG. 나머지 4칸은 투명.',
'- 0번·59번 칸은 실제 설치 PCK 디코딩 원본과 RGBA 바이트 동일. 여우 adult.png/baby.png는 파일 바이트도 동일.',
'- 발별 타원 마스크 + 최하단 접지 밴드: 모든 칸의 변화 픽셀 0. 마스크 주위에 부드러운 감쇠를 적용.',
f'- 최대 인접 변형장 이동 {maxmove:.6f}px, 최대 절대 변형 {maxwarp:.6f}px. 이는 워프 좌표의 측정이며 광학 흐름 추정이 아님.',
f'- 최대 실루엣 면적 변화 {maxarea*100:.3f}%. 신규 가장자리 잘림·불투명 코어 구멍·밀폐 구멍·색 범위 위반 0.',
f'- 고유 칸 수 {min(v["unique_frames"] for v in banks.values())}~{max(v["unique_frames"] for v in banks.values())}; 반복 동일 칸은 정지 구간. 프레임별 원본 동일 여부와 정지 목록은 각 manifest에 기록.',
'- verify의 색 검사는 원본 4px 이웃 RGB 범위(허용 +8) 기반. 형태 보존은 확대 눈 검수와 함께 판단.',
'',
'## 원본 확인',
'- 설치 DesktopFriends.pck 우선, 그 다음 pet-{ID}.pck에서 실제 PNG/WebP를 Python으로 읽고 image-storage.json 크기/오프셋을 복원.',
'- 저장소와 설치 RGBA가 32개 중 30개 일치. 너구리 성체·새끼는 실제 픽셀이 달라 설치 PCK 복원본을 사용.',
'- 따라서 앞선 메타데이터 해시만으로 한 동일성 추정은 너구리에 적용되지 않음. sources/와 source_audit.json에 실제 원본·패키지 엔트리·SHA256 기록.',
'- assets/walk-v14/{ID}/{adult,baby}-idle.png, 여우 assets/fennec-v1/adult-idle.png, 토끼 assets/rabbit-frame-pilot-v9/*-idle.png 기준.',
'',
'## 제작 방식 및 시각 검수',
'- 성체·새끼 원화 32개를 이미지로 열어 2배 확대 확인. 몸통 다각형, 귀·꼬리 타원/회전 중심, 발 접지 타원을 종·연령별 수동 지정.',
'- 몸통은 발부터 목까지 부드러운 가중으로 작은 세로 호흡. 머리는 이동 위주, 별도 얼굴 그림/비율 변경이나 새 선 생성 없음.',
'- 알파를 premultiply한 뒤 2배 확대 → 부드러운 역방향 워프 → Lanczos 축소 → unpremultiply. 변형 0인 위치와 발은 원본 바이트 재복사.',
'- 재샘플링의 RGB overshoot는 원본 주변 색 범위로 제한. 새끼 부엉이의 최초 소수 색 범위 초과를 이 방식으로 수정.',
'- 1차 contact 전체 32행을 2배에서 열어 검수. 기존 눈 픽셀을 압축한 깜빡임은 털색 경계·하이라이트 잔상·색 패치가 보여 신규 31개 모두 제외 후 재제작.',
'- 2차 contact 전체를 다시 열어 원본/호흡/부위 최대 비교. 이후 발별 잠금 보강판도 발 contact 확대 검수.',
'- 기존 감은 눈 donor는 같은 종·연령·각도·크기로 승인한 것이 없음. 전체 원화 donor 탐색을 완료했다고 주장하지 않음.',
'- qa_rejected/는 제외한 첫 깜빡임 시안의 contact와 첫 검사 기록; 최종 bank가 아님. qa_omit_blink.json에 제외 목록.',
'',
'## 종별 시안',
'| ID | 주기(s) | 적용 동작 | 생략/주의 |',
'|---|---:|---|---|']
motions={'rabbit':'새끼 호흡·귀 미동','otter':'호흡·보이는 꼬리','squirrel':'호흡·꼬리 끝·양쪽 귀','hedgehog':'작은 호흡','raccoon':'호흡·꼬리·작은 무게 이동','fox':'호흡·양쪽 귀·꼬리','bear':'느린 호흡·무게 이동','owl':'가슴 호흡·아주 작은 갸웃','cat':'호흡·귀 쫑긋·꼬리 끝','puppy':'호흡·늘어진 귀·꼬리','hamster':'빠른 작은 호흡','panda':'느린 호흡·무게 이동','red_panda':'호흡·꼬리·귀','lamb':'호흡·양쪽 귀','koala':'느린 호흡','penguin':'가슴 호흡·아주 작은 갸웃'}
for s in manifest['species']:
    stages=manifest['stages'][s]['stages'];m=next(iter(stages.values()))
    note='새 깜빡임 제외'
    if s=='rabbit':note+='; 성체 신규 제작 제외'
    if s=='hedgehog':note+='; 시안 전용, 작은 귀/꼬리 동작 생략'
    if s=='fox':note+='; 성체 원화 공유, 두 bank 동일'
    if s in ['bear','panda','hamster','koala']:note+='; 요청하지 않은 귀/꼬리 동작 추가하지 않음'
    lines.append(f'| {s} | {m["cycle_seconds"]} | {motions[s]} | {note} |')
lines += [
'',
'## 의상 및 후속 통합',
'- 각 build/{ID}/manifest.json의 frames에 torso_x_pixels / torso_y_pixels / secondary_multiplier 저장.',
'- *-torso-mask.png는 16비트 몸통 가중치. *-warp-fields.npz는 float32 torso/part_dx/part_dy와 contact 마스크.',
'- cape/vest/sweater에는 dx=torso*torso_x_pixels, dy=torso*torso_y_pixels를 같은 좌표에서 적용. 귀·꼬리 변형장은 의상에 적용하지 않음.',
'- 여우 baby는 adult 필드와 마스크를 공유. manifest의 파일 참조가 이를 가리킴.',
'- 첫/끝 원본 자세는 유지했지만 실제 idle↔walk 전환·의상 overlay·톤 shader·DPI·창 경계는 실행 검수하지 않았음.',
'- 향후 게임 연결 시 로더의 1장 고정과 index=0을 바꾸고, 전환을 접지/정지 구간에 맞춰야 함. 이번 단계는 시안 산출물만 제공.',
'',
'## 재현',
'- 지정 Python으로 -B design/idle-v1/build_idle1.py 실행 후 -B design/idle-v1/verify_idle1.py.',
'- 별도 패키지 설치 필요 없음(이미 제공된 Pillow/NumPy 사용). -B로 __pycache__ 생성을 막음.',
'- SUMMARY.md/PROGRESS.md는 이번 검수 기록이며 자동 재생성은 finalize_report.py.',
'',
'## 검사하지 않은 항목',
'- Godot 및 설치본 실행, 게임 내 의상/행동 전환/크기/DPI/창 경계, 전체 프레임 동영상 실시간 시청.',
'- 모든 기존 원화의 감은 눈 donor 전수 조사, 게임 연결·패키징·설치·배포.',
f'- 핵심 bank/contact/preview는 제한 25분 안에 저장. 이 보고서 저장 시 작업 경과 약 {elapsed:.1f}분.',
]
(OUT/'SUMMARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(OUT/'PROGRESS.md').write_text('# Idle v1 progress\n\nCompleted prototype artifacts and numerical validation.\n31 banks / 60 frames each; 31 PASS.\nAll first/end frames and per-foot contact pixels match installed source.\nNew blinking omitted after enlarged QA; existing rabbit adult preview only.\nHedgehog preview only; no installation.\n7.2-second lossless WebP and GIF; identical first/end preview frame.\nElapsed minutes: '+str(round(elapsed,1))+'\nSee SUMMARY.md, verification.json and preview_checks.json.\n',encoding='utf-8')
print(json.dumps(preview))
print('SUMMARY_LINES',len(lines),'ELAPSED',round(elapsed,1))
