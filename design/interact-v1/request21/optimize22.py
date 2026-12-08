"""Apply narrow, asserted optimizations; preserve the original sources locally."""
from pathlib import Path
import shutil
P=Path(__file__).resolve().parent
S=P/'resources/scripts'
B=P/'evidence22/original'
B.mkdir(parents=True,exist_ok=True)
def edit(name, changes):
    p=S/name
    assert not (B/name).exists(), 'Already applied'
    shutil.copy2(p,B/name)
    t=p.read_text(encoding='utf-8-sig')
    for old,new in changes:
        assert t.count(old)==1,(name,old,t.count(old))
        t=t.replace(old,new)
    p.write_text(t,encoding='utf-8')
edit('player_interaction.gd',[
('var clock=0.0','const ALLOWED_PHASES=["idle","look","pet","react","wander","chase","return","greet","wave"]\nconst CARRY_EXCLUDED_PHASES=["drop","dizzy","prop_use","home_use"]\nvar clock=0.0'),
('m.phase in ["idle","look","pet","react","wander","chase","return","greet","wave"]','m.phase in ALLOWED_PHASES'),
('m.phase not in ["drop","dizzy","prop_use","home_use"]','m.phase not in CARRY_EXCLUDED_PHASES'),
('\tvar distance=point.distance_to(previous)\n\tvar clicked','\tvar clicked'),
('or delta<=0 or distance>2000:\n\t\tcancel_pass();return false','or delta<=0:\n\t\tcancel_pass();return false\n\tvar distance=point.distance_to(previous)\n\tif distance>2000:\n\t\tcancel_pass();return false'),
('\tvar box=p.view.visible_pet_bounds()\n\tvar center=', '\tvar enabled=allowed(m) and m.phase=="idle" and not m.held and not p.menu.visible and not p.decorating and not p.ball_dragging and not p.feeding\n\tif not enabled:\n\t\t# Preserve sweep clocks, cursor history and button consumption without geometry.\n\t\tsweep(point,delta,Vector2.ZERO,0,0,false,false)\n\t\treturn\n\tvar box=p.view.visible_pet_bounds()\n\tvar center='),
('\tvar enabled=allowed(m) and m.phase=="idle" and not m.held and not p.menu.visible and not p.decorating and not p.ball_dragging and not p.feeding\n\tvar buttons=', '\tvar buttons='),
('\tif not enabled:return\n',''),
('\tvar target=0.0\n','\tvar can_interact=allowed(m)\n\tvar target=0.0\n'),
('elif allowed(m) and not m.held:target=gaze','elif can_interact and not m.held:target=gaze'),
('\tif not allowed(m):\n','\tif not can_interact:\n'),
('\tvar w=18.0\n\tvar e=lean-target\n\tvar c=velocity+w*e\n\tvar decay=exp(-w*delta)\n\tlean=target+(e+c*delta)*decay\n\tvelocity=(velocity-w*c*delta)*decay', '\tif lean!=target or velocity!=0:\n\t\tvar w=18.0\n\t\tvar e=lean-target\n\t\tvar c=velocity+w*e\n\t\tvar decay=exp(-w*delta)\n\t\tlean=target+(e+c*delta)*decay\n\t\tvelocity=(velocity-w*c*delta)*decay'),
('\tm.set_meta("interaction20",self)','\tif not m.has_meta("interaction20") or m.get_meta("interaction20")!=self:m.set_meta("interaction20",self)'),
])
edit('pet_requests.gd',[
('const LABELS=', 'const SWEET_SPECIES=[9,0,10,5]\nconst ALOOF_SPECIES=[8,7,12]\nconst SLOW_SPECIES=[6,11,14,13]\nconst ALLOWED_PHASES=["idle","look","pet","react","wander","chase","return","greet","wave","visit"]\nconst INTERVALS={"often":Vector2(90,180),"normal":Vector2(180,360),"rare":Vector2(480,900),"off":Vector2(INF,INF)}\nconst LABELS='),
('m.species in [9,0,10,5]','m.species in SWEET_SPECIES'),
('m.species in [8,7,12]','m.species in ALOOF_SPECIES'),
('m.species in [6,11,14,13]','m.species in SLOW_SPECIES'),
('var base={"often":Vector2(90,180),"normal":Vector2(180,360),"rare":Vector2(480,900),"off":Vector2(INF,INF)}[frequency(p)]','var base=INTERVALS[frequency(p)]'),
('m.phase not in ["idle","look","pet","react","wander","chase","return","greet","wave","visit"]','m.phase not in ALLOWED_PHASES'),
('return success_phrase if clock<success_until','return success_phrase if not success_phrase.is_empty() and clock<success_until'),
('\tp.motion.set_meta("requests21",self)','\tif not p.motion.has_meta("requests21") or p.motion.get_meta("requests21")!=self:p.motion.set_meta("requests21",self)'),
('\tvar key=str(m.species)+"/"+art.stage_name(m)','\tvar stage_name=art.stage_name(m)\n\t# Value key avoids formatting/concatenation; stage_name remains authoritative.\n\tvar key=Vector2i(m.species,0 if stage_name=="baby" else 1)'),
('var seq=art.frames(m.species,art.stage_name(m),"wave")','var seq=art.frames(m.species,stage_name,"wave")'),
('var sample=art.sample_frame(m.species,art.stage_name(m),"wave",n)','var sample=art.sample_frame(m.species,stage_name,"wave",n)'),
])
