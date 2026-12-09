from pathlib import Path
import hashlib,json,ast
from run20 import INSTALL,G
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for f in P.glob('*.py'):ast.parse(f.read_text(encoding='utf-8-sig'),filename=str(f))
audit=json.loads((P/'evidence23b/patch-audit.json').read_text())
paths=set(P.glob('*.py'))|set(P.glob('tests/*.gd'))|{P/'idle19_test.gd',P/'SUMMARY23.md',P/'protected23.json',P/'project.godot',P/'render_dance23.gd',P/'render_menu23.gd'}
paths|={P/'evidence23/preview.json'}
paths|=set(P.glob('evidence23b/*.json'))|set(P.glob('evidence23b/*.log'))
paths|={P/'resources'/n for n in audit['changed']}
paths|={P/n for n in ['dance23_preview.gif','dance23_preview.webp','dance23_contact.png','dance23_menu.png']}
paths={p for p in paths if p.name not in ['preflight.log','preflight-report.json']}
seal=dict(baseline_sha256=audit['baseline_sha256'],candidate_sha256=audit['candidate_sha256'],godot_sha256=sha(Path(G)),artifacts={p.relative_to(P).as_posix():sha(p) for p in sorted(paths)},animal_packs={p.relative_to(INSTALL/'animal-packs').as_posix():sha(p) for p in sorted((INSTALL/'animal-packs').rglob('*.pck'))})
(P/'release-seal23b.json').write_text(json.dumps(seal,ensure_ascii=False,indent=2),encoding='utf-8')
print('SEALED',len(paths),'artifacts;',len(seal['animal_packs']),'animal packs')
