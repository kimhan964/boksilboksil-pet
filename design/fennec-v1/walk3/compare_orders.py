from pathlib import Path
import subprocess,sys,json,shutil
P=Path(__file__).resolve().parent
for tag,order in [('br_bl','0,3,2,1'),('br_tl','0,3,0,1'),('bl_br','2,3,2,1')]:
 dest=P/'comparisons'/tag;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'foot_track.json').exists():continue
 commands=[['build_walk3.py','--order',order],['finalize_walk3.py'],['prepare_patch3.py'],['render/run_render.py','--pack',str((P/'build/deployment3/DesktopFriends.candidate3.pck').resolve())],['render/compose_review.py']]
 for j,args in enumerate(commands):
  print(tag,args[0],flush=True)
  r=subprocess.run([sys.executable,str(P/args[0]),*args[1:]],capture_output=True)
  (dest/f'command{j}.log').write_bytes(r.stdout+r.stderr)
  if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace'))
 for name in ['manifest.json','build-report.json','adult.png','baby.png','key_order.json','legs_0.png','legs_1.png']:
  shutil.copy2(P/'build'/name,dest/name)
 for name in ['foot_track.json','provenance.json','walk_fox_strip.png','stop.png']:
  shutil.copy2(P/'render'/name,dest/name)
 track=json.loads((dest/'foot_track.json').read_text(encoding='utf-8'))
 print(tag,{n:max(x['range_px'] for x in v['stance_ranges']) for n,v in track['tracks'].items()},flush=True)
