from pathlib import Path
P=Path(__file__).resolve().parent
old=P.parent/'idle-v1/install19'
t=(old/'run19.py').read_text(encoding='utf-8');t=t.replace('ROOT=P.parents[2]','ROOT=P.parents[1]').replace('candidate19.pck','candidate20.pck');t=t.replace(' prepare()',' # prepared copies from install19')
(P/'run20.py').write_text(t,encoding='utf-8')
