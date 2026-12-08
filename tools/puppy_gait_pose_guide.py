"""Technical pose guide only; final whole-character art is generated separately."""
from PIL import Image,ImageDraw
from pathlib import Path
import math,json
root=Path(__file__).resolve().parents[1]/'design/puppy-grounded-walk-v1'
root.mkdir(exist_ok=True)
sheet=Image.new('RGB',(1600,800),'#fff8ef');d=ImageDraw.Draw(sheet)
records=[]
for i in range(8):
    ox=i%4*400;oy=i//4*400
    d.line((ox+20,oy+345,ox+380,oy+345),fill='#827768',width=2)
    d.ellipse((ox+86,oy+190,ox+282,oy+310),outline='#aaaaaa',width=3)
    d.ellipse((ox+160,oy+50,ox+346,oy+240),outline='#aaaaaa',width=3)
    rec={}
    for name,hip,offset,color,ground in [('far_hind',133,.75,'#488c62',335),('far_fore',258,.5,'#4288bd',335),('near_hind',118,.25,'#9a56a0',345),('near_fore',274,0,'#e37532',345)]:
        phase=(i/8+offset)%1
        stance=phase<.625
        if stance: x=hip+34-68*phase/.625;y=ground
        else:
            u=(phase-.625)/.375;x=hip-34+68*u;y=ground-28*math.sin(math.pi*u)
        knee=(hip+(x-hip)*.48,286 if stance else 275)
        points=[(ox+hip,oy+236),(ox+knee[0],oy+knee[1]),(ox+x,oy+y-5)]
        d.line(points,fill=color,width=12)
        d.ellipse((ox+x-12,oy+y-10,ox+x+12,oy+y),fill=color)
        d.text((ox+x-9,oy+y+6),name.replace('near_','N').replace('far_','F'),fill=color)
        rec[name]={'x':x,'y':y,'planted':stance}
    d.text((ox+20,oy+15),f'{i}: phase {i/8:.3f}',fill='#41352a')
    records.append(rec)
sheet.save(root/'gait-guide.png')
(root/'gait-guide.json').write_text(json.dumps(records,indent=2))
