from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
for family in ['interactions','outfits']:
 sheets=[Image.open(P/f'render_{family}_{n}.png').convert('RGB') for n in range(1,5)]
 width=640 if family=='interactions' else 384
 thumbs=[s.resize((width,round(s.height*width/s.width))) for s in sheets]
 out=Image.new('RGB',(width*4,max(s.height for s in thumbs)),'white')
 for n,s in enumerate(thumbs):out.paste(s,(n*width,0))
 out.save(P/f'final-{family}-review.png')
