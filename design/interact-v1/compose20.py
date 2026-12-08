from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P/'renders'
ids=['rabbit','otter','squirrel','hedgehog','raccoon','fox','bear','owl','cat','puppy','hamster','panda','red_panda','lamb','koala','penguin']
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
cols=['original','stroke','belly','wave','sulk']
for group in range(4):
 im=Image.new('RGB',(1280,8*224+70),'#faf8f3');d=ImageDraw.Draw(im)
 for col,label in enumerate(['Original','Petting / maximum lean','Belly / tickle','Double click / wave','Eight clicks / sulk']):d.text((col*256+8,14),label,fill='#304b40',font=font)
 for row,(s,age) in enumerate((s,a) for s in ids[group*4:group*4+4] for a in ['adult','baby']):
  for col,kind in enumerate(cols):
   im.paste(Image.open(R/f'{s}-{age}-{kind}.png'),(col*256,row*224+70))
  d.text((8,row*224+76),s+' / '+age,fill='#304b40',font=font)
 im.save(P/f'render_interactions_{group+1}.png')
for group in range(4):
 im=Image.new('RGB',(768,8*224+50),'#faf8f3');d=ImageDraw.Draw(im)
 for c,title in enumerate(['Cape / petting','Vest / petting','Sweater / petting']):d.text((c*256+8,12),title,fill='#304b40',font=font)
 for row,(s,a) in enumerate((s,a) for s in ids[group*4:group*4+4] for a in ['adult','baby']):
  for c in range(3):im.paste(Image.open(R/f'{s}-{a}-outfit{c+1}.png'),(c*256,row*224+50))
  d.text((8,row*224+54),s+' / '+a,fill='#304b40',font=font)
 im.save(P/f'render_outfits_{group+1}.png')
frames=[]
selected=['rabbit','otter','squirrel','hedgehog','raccoon','fox','cat','penguin']
for k,title in enumerate(['Petting','Belly click / tickle','Double click / high five','Eight clicks / sulk']):
 for n in range(16):
  im=Image.new('RGB',(1024,510),'#faf8f3');d=ImageDraw.Draw(im);d.text((18,12),title,fill='#304b40',font=font)
  for j,s in enumerate(selected):
   x=j%4*256;y=j//4*224+60;im.paste(Image.open(R/f'{s}-adult-anim-{k}-{n:02}.png'),(x,y));d.text((x+8,y+4),s,fill='#304b40',font=font)
  frames.append(im)
frames[0].save(P/'interact_preview.gif',save_all=True,append_images=frames[1:],duration=75,loop=0)
frames[0].save(P/'interact_preview.webp',save_all=True,append_images=frames[1:],duration=75,loop=0,quality=88)
print('composed 8 sheets and animated previews')
