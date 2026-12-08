"""Review baked geometry and actual native game captures; no art generation."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'design/rabbit-pilot-v1'
manifest=json.loads((ROOT/'assets/rabbit-pilot-v1/manifest.json').read_text(encoding='utf-8'))
play=json.loads((ROOT/'pilot-playback-report.json').read_text(encoding='utf-8'))
cases=play['captures']
failures=[]
report={'native_game_windows':play['native_game_windows'],'seconds':play['seconds'],'captures':len(cases),'stages':{}}
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',16)
small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',13)
groups={stage:[c for c in cases if c['stage']==stage] for stage in ['adult','baby']}
for stage,group in groups.items():
    scale=[abs(c['scale'][0]) for c in group]
    error=[]
    for a,b in zip(group,group[1:]):
        if a['bank']!='walk' or b['bank']!='walk' or a['scale'][0]*b['scale'][0]<0: continue
        poses=manifest['stages'][stage]['sequences']['walk']['poses']
        ca,cb=poses[a['index']]['contacts'],poses[b['index']]['contacts']
        for pa,pb in zip(ca,cb):
            # A wrap from last to first frame is the other contact; don't join
            # two different planted periods of the same foot.
            if pa['planted'] and pb['planted'] and b['gait']>=a['gait'] and abs(pb['sole'][0]-pa['sole'][0])<40:
                xa=a['feet'][0]+pa['sole'][0]*a['scale'][0]
                xb=b['feet'][0]+pb['sole'][0]*b['scale'][0]
                error.append(abs(xb-xa))
    sr=max(scale)-min(scale)
    if sr>1e-6: failures.append(f'{stage}: display scale varies {sr}')
    if not error or max(error)>2: failures.append(f'{stage}: planted foot delta {max(error) if error else None}')
    sheet=Image.open(ROOT/f'assets/rabbit-pilot-v1/{stage}-walk.png').convert('RGBA')
    clipped=[]
    for i in range(48):
        cel=sheet.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256))
        bounds=cel.getbbox()
        if not bounds or min(bounds[:2])<3 or max(bounds[2:])>253: clipped.append(i)
    if clipped: failures.append(f'{stage}: clipped/empty cels {clipped}')
    report['stages'][stage]={'captures':len(group),'peak_speed':max(c['speed'] for c in group),'fixed_display_scale':scale[0],
        'display_scale_range':sr,'walk_frames':48,'planted_contact_samples':len(error),'maximum_native_contact_delta_px':max(error) if error else None,
        'clipped_frames':clipped,'face_separate_features':False}

# Recompose actual native window captures at their recorded world positions.
# This is a playback review of the real controller, not the authoring rig.
frames=[]
for n in range(min(len(g) for g in groups.values())):
    canvas=Image.new('RGB',(560,360),'#fff8ed');draw=ImageDraw.Draw(canvas)
    draw.text((18,10),'실제 게임 창 기록 · 새 토끼 걷기',font=font,fill='#523727')
    for row,stage in enumerate(['adult','baby']):
        group=groups[stage];c=group[n]
        origin=min(s['feet'][0] for s in group)
        x=90+c['feet'][0]-origin
        ground=174+row*165
        draw.line((28,ground,532,ground),fill='#d8cdbd',width=1)
        draw.text((18,43+row*165),'성체' if stage=='adult' else '새끼',font=font,fill='#523727')
        native=Image.open(ROOT/c['file']).convert('RGBA')
        canvas.paste(native,(round(x-128),ground-190),native)
        name={'idle':'쉬기','walk':'걷기','start':'출발 준비','settle':'발 모으기'}.get(c['bank'],c['bank'])
        draw.text((400,45+row*165),name,font=small,fill='#746044')
        draw.text((400,69+row*165),f"{c['speed']:.1f} px/초",font=small,fill='#746044')
    frames.append(canvas)
durations=[]
adult=groups['adult']
for i in range(len(frames)):
    dt=(adult[i+1]['time']-adult[i]['time']) if i+1<len(adult) else .0833
    durations.append(max(10,round(dt*1000/10)*10))
frames[0].save(OUT/'native-gameplay-review.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0)
frames[12].save(OUT/'native-gameplay-review.png')
report['failures']=failures
(OUT/'pilot-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(bool(failures))
