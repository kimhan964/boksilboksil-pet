from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'tests/interact20_revision_test.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('var before=p.view.sprite.transform*head','var before=p.view.sprite.transform*head\n\t\t\t\t\tvar original_transform=p.view.sprite.transform',1)
needle='\t\t\t\t\tcheck(((p.view.sprite.transform*head).x-before.x)*direction>0,"screen head lean %d/%d/%d/%d"%[species,stage,facing,direction])'
s=s.replace(needle,needle+'''
					for foot_x in [used.position.x,used.get_center().x,used.end.x]:
						var sole=Vector2(foot_x,used.end.y)
						check((p.view.sprite.transform*sole).distance_to(original_transform*sole)<.0001,"sole line fixed all species")''')
needle='\tdispose(p)\n\tvar out='
s=s.replace(needle,'''	m.phase="idle";m.carried=false;m.held=false;m.visit_id="";m.reaction="";m.context_reactions.clear();i.last_startle=i.clock
	m.facing=-1;i.last_facing_at=i.clock-.4;i.hover(p,m.feet+Vector2(35,-35),.01)
	check(m.facing==1,"facing initial switch")
	i.clock+=.399;i.hover(p,m.feet+Vector2(-35,-35),.01);check(m.facing==1,"facing 399ms locked")
	i.clock+=.0011;i.hover(p,m.feet+Vector2(-35,-35),.01);check(m.facing==-1,"facing 400ms switch")
	for hz in [30,60,144]:
		i.lean=.04;i.velocity=0;i.carry_fade_at=-1;m.carried=true;m.pointer_grab=true;m.held=true;m.carry_elapsed=0;m.phase="idle"
		for n in range(ceili(.12*hz)):i.advance(m,1.0/hz)
		check(i.lean==0,"carry reset at all rates")
		for phase in ["drop","dizzy","prop_use","home_use"]:
			i.lean=.04;m.phase=phase;i.advance(m,1.0/hz);check(i.lean==0,"no residual in "+phase)
	dispose(p)
	var out=''',1)
f.write_text(s,encoding='utf-8')
