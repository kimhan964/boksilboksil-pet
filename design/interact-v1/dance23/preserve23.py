from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected=json.loads((P/'protected23.json').read_text(encoding='utf-8'))
differences=[name for name,expected in protected.items() if not Path(name).is_file() or sha(Path(name))!=expected]
baseline='a7a8265aeb5e8dda7c5a4b131a6995b993b8d06391f8e4e47f842cd6f08fca46'
installed=P.parents[3]/'복슬복슬펫/0.33.0-small-preview/DesktopFriends.pck'
assert sha(installed)==baseline
report=dict(status='PASS' if not differences else 'FAIL',protected_files=len(protected),differences=differences,installed_sha256=baseline)
(P/'evidence23/preservation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(report)
