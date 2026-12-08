from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'render_input20.gd';s=f.read_text(encoding='utf-8-sig')
a=s.index('func click_at(');b=s.index('\nfunc run()',a)
s=s[:a]+'''func click_at(p):
	# Cursor already arrived through the per-frame speed-limited path.
	p.begin_pointer(p.replay_cursor);p.move_pointer(p.replay_cursor,0);p.release_pointer()
''' +s[b:]
s=s.replace('range(930)','range(1110)')
s=s.replace('if frame==222:click_at(p,Vector2(.65,.65))','''if frame>=180:
				var box=p.view.visible_pet_bounds()
				var uv=Vector2(.65,.65) if frame<260 else Vector2(.5,.2)
				var destination=Vector2(p.position)+p.view.position+box.position+box.size*uv
				if frame>=750:destination=origin+Vector2(-40*cos((t-12.5)*TAU/6),0)
				p.replay_cursor=p.replay_cursor.move_toward(destination,100.0/60)
			if frame==222:click_at(p)''')
s=s.replace('click_at(p,Vector2(.5,.2))','click_at(p)')
s=s.replace('\t\t\tif frame>=750:p.replay_cursor=origin+Vector2(sin((t-12.5)*TAU/3)*36,0)\n','')
s=s.replace('"facing":m.facing','"facing":m.facing,"startles":p.player_interaction.startle_count')
f.write_text(s,encoding='utf-8')
f=P/'compose_input20.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace('frames=[]\nfor n in range(186):', '''frames=[]
rows=json.loads((R/'input-evidence.json').read_text())
# Keep chronological real input; trim only 2s of already-finished wave idle.
selected=[v['frame']//5 for v in rows if v['file'].startswith('rabbit-') and not 390<=v['frame']<510]
for n in selected:''')
s=s.replace('duration=[80,80,90]*62','duration=([80,80,90]*((len(frames)+2)//3))[:len(frames)]').replace('duration=[83,83,84]*62','duration=([83,83,84]*((len(frames)+2)//3))[:len(frames)]')
s=s.replace('[25,49,65,123,171]','[25,49,65,99,174]')
s=s.replace("'gaze_nonzero':any(abs(v['lean'])>.001 and v['time']>=12.5 for v in r)","'gaze_nonzero':any(abs(v['lean'])>.001 and v['time']>=12.5 for v in r),'gaze_facings':sorted({v['facing'] for v in r if v['time']>=12.5}),'startles':max(v['startles'] for v in r)")
s=s.replace("and v['gaze_nonzero'] for v", "and v['gaze_nonzero'] and v['gaze_facings']==[-1,1] and v['startles']==0 for v")
s=s.replace("'frames':186,'species'", "'frames':len(frames),'trimmed_simulation_interval':[6.5,8.5],'post_wave_idle_seconds':1.3,'species'")
f.write_text(s,encoding='utf-8')
