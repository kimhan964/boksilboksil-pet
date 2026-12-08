"""Update concept provenance only, without touching game runtime assets."""
from pathlib import Path
import json
from PIL import Image

root = Path(__file__).resolve().parent
catalog = json.loads((root / 'catalog-plan.json').read_text(encoding='utf-8-sig'))
jobs = json.loads((root / 'varco-jobs-current.json').read_text(encoding='utf-8-sig'))
revisions_path = root / 'varco-arms-revision.json'
revisions = json.loads(revisions_path.read_text(encoding='utf-8'))['jobs'] if revisions_path.exists() else {}
short_path = root / 'varco-short-arms-revision.json'
short_revisions = json.loads(short_path.read_text(encoding='utf-8'))['jobs'] if short_path.exists() else {}
short_revisions = {key: job for key, job in short_revisions.items() if job.get('status') == 'visually_reviewed_short_paws'}
revisions.update(short_revisions)
for animal in catalog['species']:
    key = animal['id']
    revision = revisions.get(key)
    file = root / (revision['file'] if revision else animal.get('file', f'{key}-concepts.png'))
    assert file.is_file(), f'Missing concept: {key}'
    with Image.open(file) as im:
        im.verify()
    with Image.open(file) as im:
        animal['image_size'] = list(im.size)
    animal['file'] = file.name
    animal['runtime_applied'] = False
    animal['provider'] = 'VARCO MCP' if revision or key != 'rabbit' else 'builtin image_gen (approved before VARCO request)'
    animal['arms_revision'] = bool(revision)
    animal['short_arms_revision'] = key in short_revisions
    for style in animal['styles']:
        style['status'] = 'short_paws_visually_reviewed' if key in short_revisions else ('arms_corrected_visually_reviewed' if revision else 'generated_concept_reviewed')
    if key != 'rabbit':
        animal['varco_action_node'] = jobs['jobs'][key]['nodeId']
        animal['generation_prompt'] = jobs['jobs'][key]['prompt']
    if revision:
        animal['varco_action_node'] = revision['nodeId']
        animal['generation_prompt'] = revision['prompt']
catalog['production_status'] = f'16 species / 48 concepts. {len(short_revisions)} species corrected again for short, round paws via VARCO MCP. Runtime integration pending; long-arm v2 proportions are superseded.'
(root / 'catalog-plan.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding='utf-8')
print('Verified 16 PNG concept sheets; updated provenance and concept-only status.')
