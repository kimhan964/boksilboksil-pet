from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
for ext in ['gif','webp']:
 im=Image.open(P/('request_preview.'+ext));assert im.n_frames>200
 for n in [20,184,min(380,im.n_frames-1)]:im.seek(n);im.convert('RGB').save(P/f'decoded-{ext}-{n}.png')
 print(ext,im.n_frames)
