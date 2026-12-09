from pathlib import Path
import subprocess,sys,json
P=Path(__file__).resolve().parent
with (P/'evidence23b/preflight.log').open('w',encoding='utf-8') as log:
 code=subprocess.Popen([sys.executable,'-X','utf8','-B',str(P/'install_prepared23b.py')],cwd=P,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).wait()
text=(P/'evidence23b/preflight.log').read_text(encoding='utf-8')
report=dict(status='PASS' if code==0 and 'DANCE23B PREFLIGHT PASS' in text else 'FAIL',returncode=code,apply_executed=False,nonprocess_checks_passed='DANCE23B ARTIFACT/GATES/DISK PASS' in text,process_blocked='v1/exact repository-root Godot is running' in text)
(P/'evidence23b/preflight-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(text);print(report)
