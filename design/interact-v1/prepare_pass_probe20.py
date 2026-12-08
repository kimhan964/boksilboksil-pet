from pathlib import Path
P=Path(__file__).resolve().parent;s=(P/'tests/interact20_revision_test.gd').read_text(encoding='utf-8-sig')
a=s.index('func run():');b=s.index('\nfunc test_pass_through()',a)
s=s[:a]+'''func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	test_species_passes();print("PROBE failures=",failures);quit()
''' +s[b:]
s=s.replace('for species in range(16):','for species in [10]:')
s=s.replace('i.hover(p,center+Vector2(x,0),1.0/hz);p.view.refresh()','i.hover(p,center+Vector2(x,0),1.0/hz);p.view.refresh()\n\t\t\t\t\tif hz==30:print("probe ",age," x=",x," box=",p.view.visible_pet_bounds()," frozen=",i.pass_center," entered=",i.pass_entered_at," fast=",i.previous_fast," phase=",m.phase," count=",i.startle_count)')
(P/'tests/pass_probe20.gd').write_text(s,encoding='utf-8')
