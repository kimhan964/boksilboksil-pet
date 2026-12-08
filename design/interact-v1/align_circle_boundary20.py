from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'resources/scripts/player_interaction.gd';s=f.read_text(encoding='utf-8-sig').replace('var crossing=circle_crossings(previous,point,origin,r)','var crossing=circle_crossings(previous,point,origin,r+.001)')
f.write_text(s,encoding='utf-8')
f=P/'tests/interact20_revision_test.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('func test_pass_through():\n', '''func test_pass_through():
	for hz in [30,60,144]:
		var detector=preload("res://scripts/player_interaction.gd").new()
		var fired=0
		for x in [-400.0,-300.0,0.0,100.0005,200.0]:
			if detector.sweep(Vector2(x,0),1.0/hz,Vector2.ZERO,100,900,true,false):fired+=1
		check(fired==1,"same tolerance for circle roots and membership "+str(hz))
''')
f.write_text(s,encoding='utf-8')
