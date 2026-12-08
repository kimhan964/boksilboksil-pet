"""Install a reviewed costume revision without removing old artwork."""
import argparse, json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--species', choices=['squirrel', 'hedgehog', 'puppy', 'lamb'], default='squirrel')
parser.add_argument('--style', choices=['vest', 'knit', 'apron'], default='apron')
args = parser.parse_args()
species, style = args.species, args.style
stage = ROOT / f'builds/wardrobe-arm-cleanup-v1/{species}/adult'
dest = ROOT / f'assets/wardrobe-motion-v3/{species}/adult'
manifest_path = dest / 'manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
spec = json.loads((stage/f'{style}-no-arms-spec.json').read_text(encoding='utf-8'))
assert set(spec) == set(manifest['styles'][style])
assert sum(bank['count'] for bank in spec.values()) == 265
backup = ROOT / f'design/wardrobe-v3/arm-cleanup-v1/{species}/manifest-before.json'
if not backup.exists():
    shutil.copy2(manifest_path, backup)
capture = ROOT / f'builds/wardrobe-v3-native/{species}/{style}.png'
if capture.exists() and not (stage/f'{style}-native-before.png').exists():
    shutil.copy2(capture, stage/f'{style}-native-before.png')
new_dir = dest / f'{style}-no-arms-v1'
new_dir.mkdir(exist_ok=True)
for bank, meta in spec.items():
    assert meta['clipped_frames'] == 0
    if bank.startswith('hold-'):
        assert meta['first_exact'] and meta['last_exact']
    shutil.copy2(stage/style/f'{bank}.png', new_dir/f'{bank}.png')
    meta['file'] = f'{style}-no-arms-v1/{bank}.png'
manifest['styles'][style] = spec
manifest.setdefault('arm_cleanup_styles', {})[style] = {'revision': 1, 'scope': 'upper chest arms removed; lower feet retained', 'source': f'design/wardrobe-v3/arm-cleanup-v1/{species}'}
manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(f'Installed {species}/{style}: 13 banks, 265 frames; previous art and manifest preserved')
