from pathlib import Path
P=Path(__file__).resolve().parent;f=P/'tests/interact20_revision_test.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('\ttest_pass_through()\n','\ttest_pass_through()\n\ttest_species_passes()\n')
s+='''
func test_species_passes():
	for species in range(16):
		for age in [0,2]:
			for hz in [30,60,144]:
				var p=make_pet(species,age);var m=p.motion;var i=p.player_interaction
				var box=p.view.visible_pet_bounds();var center=Vector2(p.position)+p.view.position+box.get_center()
				var radius=maxf(box.size.x,box.size.y)*1.2;var stride=2000.0/hz;var x=-radius-3*stride
				i.hover(p,center+Vector2(x,0),1.0/hz)
				while x<=radius+stride:
					x+=stride;i.advance(m,1.0/hz);i.hover(p,center+Vector2(x,0),1.0/hz);p.view.refresh()
				check(i.startle_count==1,"32 ages pass at each Hz %d/%d/%d"%[species,age,hz])
				dispose(p)
'''
f.write_text(s,encoding='utf-8')
