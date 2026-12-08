from prepare17 import *
for age in ['adult','baby']:
 rows=[];h=json.loads((BASE/'cat/assets/home-v2/cat/manifest.json').read_text())['stages'][age]
 im=decode('assets/home-v2/cat/'+age+'.png')
 for action,frames in h['sequences'].items():
  im=decode('assets/home-v2/cat/'+(age+'-play.png' if action=='play' else age+'.png'))
  for i,f in enumerate(frames):
   x,y,w,hh=f['rect'];rows.append((action+' '+str(i),im.crop((x,y,x+w,y+hh))))
 for action in ['sleep','rest']:
  im=decode('assets/species-v3/cat/'+age+'-'+action+'.png')
  for i in range(16):rows.append((action+' '+str(i),im.crop((i*256,0,i*256+256,256))))
 out=Image.new('RGB',(6*210,((len(rows)+5)//6)*225),'#fff8ee');d=ImageDraw.Draw(out)
 for i,(name,im) in enumerate(rows):
  im.thumbnail((200,200));x=i%6*210;y=i//6*225;out.paste(im,(x,y+20),im);d.text((x+5,y+3),name,fill='black')
 out.save(B/('preserved-'+age+'.png'))
