"""Local art review only; does not replace or package game sprite banks."""
from pathlib import Path
import hashlib
import html
import json

root = Path(__file__).resolve().parent
catalog = json.loads((root / 'catalog-plan.json').read_text(encoding='utf-8'))
cards = []
report = []
for animal in catalog['species']:
    name, key = animal['name'], animal['id']
    image = root / animal.get('file', f'{key}-concepts.png')
    if not image.exists():
        continue
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    source = '짧고 통통한 앞발 · VARCO' if animal.get('short_arms_revision') else ('팔·앞다리 보완 · VARCO' if animal.get('arms_revision') else 'VARCO MCP 생성')
    image_url = html.escape(image.name) + '?v=' + digest[:12]
    width, height = animal['image_size']
    cards.append(f'''<article id="{key}"><header><h2>{html.escape(name)}</h2><span>{source}</span></header>
    <a href="{image_url}" target="_blank"><img src="{image_url}" width="{width}" height="{height}" alt="{html.escape(name)}의 산책복, 홈웨어, 카페복 대표 디자인" loading="lazy"></a>
    <footer><b>01 산책복</b><b>02 홈웨어</b><b>03 카페복</b></footer></article>''')
    report.append({'species': key, 'file': image.name, 'sha256': hashlib.sha256(image.read_bytes()).hexdigest(), 'phase': 'native_motion_preview' if key in ['rabbit','cat'] else 'concept_only', 'runtime_applied': False, 'runtime_preview': key in ['rabbit','cat']})
document = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>복슬복슬펫 · 작은 옷장</title>
<style>*{box-sizing:border-box}body{margin:0;background:#faf7ee;color:#514d43;font:15px/1.6 'Malgun Gothic',sans-serif}main{max-width:1180px;margin:auto;padding:32px 20px}h1{font-size:30px;margin:0;color:#315c4e}p{margin:6px 0 22px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}article{border:1px solid #dfdfd0;border-radius:20px;background:#fffdf8;overflow:hidden}header{padding:14px 20px;display:flex;align-items:center;justify-content:space-between}h2{font-size:19px;margin:0}span{font-size:12px;color:#78856b}img{display:block;width:100%;height:auto}footer{display:grid;grid-template-columns:repeat(3,1fr);text-align:center;padding:12px;background:#e8eee0;font-size:13px}@media(max-width:760px){.grid{grid-template-columns:1fr}main{padding:20px 12px}}</style><main><h1>복슬복슬펫 · 작은 옷장</h1><p>짧은 옷과 작은 장식, 포근한 파스텔. 왼쪽부터 산책복 · 홈웨어 · 카페복.<br>대표 디자인 모음입니다. 토끼·고양이 성체 각 3벌은 별도 게임에서 걷기·버둥거림·들기/놓기 동작 검수가 가능합니다. 다른 종과 전체 행동 적용은 진행 중입니다.</p><div class="grid">'''+''.join(cards)+'</div></main></html>'
(root / 'index.html').write_text(document, encoding='utf-8')
(root / 'asset-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Gallery: {len(cards)} species, {len(cards)*3} outfit concepts')

