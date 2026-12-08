from pathlib import Path
P=Path(__file__).resolve().parent;O=P.parent
for name in ['run20.py','render_zero.py']:
 t=(O/name).read_text(encoding='utf-8').replace('ROOT=P.parents[1]','ROOT=P.parents[2]').replace("P/'candidate20.pck'","P/'candidate21.pck'")
 (P/name).write_text(t,encoding='utf-8')
