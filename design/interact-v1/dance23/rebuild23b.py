from pathlib import Path
import shutil
P=Path(__file__).resolve().parent
# Preserve the rejected attempt and all diagnostics; never touch candidate23.
A=P/'revisions/23b-attempt1';A.mkdir(parents=True,exist_ok=False)
for name in ['candidate23b.pck','candidate23b.pck.dance23b-journal.json']:
 shutil.move(str(P/name),str(A/name))
shutil.copytree(P/'evidence23b',A/'evidence23b',ignore=shutil.ignore_patterns('profiles'))
import build23b
build23b.main()
