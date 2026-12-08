from pathlib import Path
import sys,shutil,json,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1];S=P/'resources';INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
from pck19 import index
BASE='12786576c5058d2f1d8ea8fc74b11984b1e76907267844ab7b9b2d623295c379'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def patch(n,changes):
 t=(P/'baseline/scripts'/n).read_text(encoding='utf-8-sig')
 for a,b in changes:
  assert t.count(a)==1,(n,a,t.count(a));t=t.replace(a,b,1)
 (S/'scripts'/n).write_text(t,encoding='utf-8')
assert sha(INSTALL/'DesktopFriends.pck')==BASE
patch('desktop_pet.gd',[
 ('func handle_input(event: InputEvent) -> void:\n','func handle_input(event: InputEvent) -> void:\n\tif event is InputEventMouseButton and event.pressed: player_interaction.pointer_button()\n'),
 ('var gesture=', 'var player_interaction=preload("res://scripts/player_interaction.gd").new()\nvar gesture='),
 ('\tmotion.cancel_play()\n\tmotion.held=true\n\tmotion.pointer_grab=true','\tplayer_interaction.begin(self,screen_point)\n\tmotion.cancel_play()\n\tmotion.held=true\n\tmotion.pointer_grab=true'),
 ('\tvar kind=gesture.sample(displacement,delta)','\tvar kind=gesture.sample(displacement,delta)\n\tplayer_interaction.move(self,screen_point,kind,delta)'),
 ('gesture.age>=motion.STRUGGLE_HOLD_SECONDS','player_interaction.hold_seconds(self)>=motion.STRUGGLE_HOLD_SECONDS'),
 ('\tdragging=false\n\nfunc pointer_desktop_position','\tplayer_interaction.release(self,dragging)\n\tdragging=false\n\nfunc pointer_desktop_position'),
 ('\tmotion.advance(delta)','\tmotion.advance(delta)\n\tplayer_interaction.sync_carry_clock(motion)\n\tplayer_interaction.advance(motion,delta)'),
 ('func update_hover(delta: float) -> void:\n\tif DisplayServer.get_name()=="headless": return', 'func update_hover(delta: float, screen_point: Vector2=Vector2.INF) -> void:\n\tif screen_point==Vector2.INF:\n\t\tif DisplayServer.get_name()=="headless": return\n\t\tscreen_point=Vector2(DisplayServer.mouse_get_position())\n\tplayer_interaction.hover(self,screen_point,delta)'),
 ('\tif hovered and hover_age>.35 and motion.phase in ["idle","look"]:\n\t\tvar dx=float(DisplayServer.mouse_get_position().x)-motion.feet.x\n\t\tif absf(dx)>22: motion.facing=signf(dx)\n','')])
patch('generated_species_art.gd',[
 ('static func action_for(motion) -> String:\n','static func action_for(motion) -> String:\n\tif motion.has_meta("interaction20"):\n\t\tvar interaction_action=motion.get_meta("interaction20").action(motion)\n\t\tif not interaction_action.is_empty():return interaction_action\n')])
patch('desktop_pet_view.gd',[
 ('\t\tshow_generated_species()','\t\tsprite.skew=0.0\n\t\tshow_generated_species()\n\t\tif motion.has_meta("interaction20"):motion.get_meta("interaction20").apply(self)')])
names=sorted(f.relative_to(S).as_posix() for f in S.rglob('*') if f.is_file())
c=P/'candidate20.pck'
if c.exists():
 rev=P/'revisions';rev.mkdir(exist_ok=True);tag=str(len(list(rev.glob('*.pck'))));c.rename(rev/('candidate20-'+tag+'.pck'))
 j=P/'candidate20.pck.interact20-journal.json'
 if j.exists():j.rename(rev/('journal-'+tag+'.json'))
shutil.copy2(INSTALL/'DesktopFriends.pck',c);hotpatch_pack.SOURCE=S;hotpatch_pack.patch(c,names,'interact20')
a=index(INSTALL/'DesktopFriends.pck');b=index(c);changed=sorted(n for n in a if a[n]!=b.get(n));added=sorted(set(b)-set(a))
assert set(changed+added)==set(names) and set(a)<=set(b)
(P/'patch-audit.json').write_text(json.dumps(dict(baseline_sha256=BASE,candidate_sha256=sha(c),changed=changed,added=added,resources={n:b[n] for n in names},unexpected_changes=[],untouched_entries=sum(a[n]==b[n] for n in a),animal_pack_sha256={f.name:sha(f) for f in (INSTALL/'animal-packs').glob('*.pck')}),indent=2))
print('CANDIDATE20',sha(c))

