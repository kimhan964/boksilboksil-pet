from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'compose_input20.py';s=f.read_text(encoding='utf-8-sig').replace('(1024,590)','(1024,770)').replace('(64,72,192,200)).resize((256,256)','(64,32,192,200)).resize((256,336)').replace('y=j//4*270+50;im.paste(crop,(x,y));d.text((x+8,y+3)','y=j//4*360+50;im.paste(crop,(x,y+24));d.text((x+8,y+3)').replace('(1024,590*5)','(1024,770*5)').replace('(0,j*590)','(0,j*770)')
f.write_text(s,encoding='utf-8')
