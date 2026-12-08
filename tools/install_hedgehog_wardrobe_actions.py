"""Install only the reviewed new banks; retain all walking/hold corrections."""
import json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
stage=ROOT/'builds/wardrobe-actions/hedgehog/adult'
runtime=ROOT/'assets/wardrobe-motion-v3/hedgehog/adult'
manifest_file=runtime/'manifest.json'
backup=ROOT/'design/wardrobe-v3/actions/hedgehog/adult/manifest-before-actions.json'
if not backup.exists():shutil.copy2(manifest_file,backup)
manifest=json.loads(manifest_file.read_text())
for style in ['vest','knit','apron']:
    spec=json.loads((stage/f'{style}-activities-spec.json').read_text())
    assert len(spec)==9 and all(v['count']==60 and v['clipped_frames']==0 for v in spec.values())
    target=runtime/f'{style}-activities-v1';target.mkdir(exist_ok=True)
    for bank,entry in spec.items():
        shutil.copy2(stage/entry['file'],target/f'{bank}.png')
        entry['file']=f'{target.name}/{bank}.png'
        manifest['styles'][style][bank]=entry
manifest_file.write_text(json.dumps(manifest,indent=2)+'\n')
print('Installed hedgehog: 3 costumes x 9 actions x 60 frames; locomotion/hold banks retained')
