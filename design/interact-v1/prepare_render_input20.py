from pathlib import Path
P=Path(__file__).resolve().parent
s=(P/'render20.py').read_text(encoding='utf-8-sig').replace("P/'renders'","P/'input-renders'").replace('render20.gd','render_input20.gd').replace('render20.log','render_input20.log').replace('INTERACT20_RENDER PASS','INPUT_PREVIEW20 PASS')
(P/'render_input20.py').write_text(s,encoding='utf-8')
s=(P/'compose20.py').read_text(encoding='utf-8-sig');s=s[:s.index('frames=[]')]
(P/'compose_static20.py').write_text(s,encoding='utf-8')
