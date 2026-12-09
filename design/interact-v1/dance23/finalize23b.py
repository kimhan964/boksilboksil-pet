from pathlib import Path
import shutil
P=Path(__file__).resolve().parent
source=(P/'evidence23b/profiles').resolve()
target=(P/'revisions/23b-attempt1/evidence23b/profiles').resolve()
assert source.is_relative_to(P) and target.is_relative_to(P) and not target.exists()
shutil.move(str(source),str(target))
import validate23b
validate23b.main(reuse22=True)
