from pathlib import Path
import shutil
P=Path(__file__).resolve().parent; OLD=P.parent
for d in ['resources/scripts','tests','profile','test-logs']: (P/d).mkdir(parents=True,exist_ok=True)
for f in (OLD/'resources/scripts').glob('*.gd'):shutil.copy2(f,P/'resources/scripts'/f.name)
for f in (OLD/'tests').glob('*.gd'):shutil.copy2(f,P/'tests'/f.name)
for n in ['project.godot','pck19.py','idle19_test.gd','render_zero.gd']:shutil.copy2(OLD/n,P/n)
for n in ['desktop_pet_motion.gd','pet_state.gd','friend_menu.gd']:shutil.copy2(OLD/'baseline/scripts'/n,P/'resources/scripts'/n)
def edit(n,a,b):
 p=P/'resources/scripts'/n;t=p.read_text(encoding='utf-8-sig');assert t.count(a)==1,(n,a,t.count(a));p.write_text(t.replace(a,b),encoding='utf-8')
edit('desktop_pet.gd','var gesture=','var requests=preload("res://scripts/pet_requests.gd").new()\nvar gesture=')
edit('desktop_pet.gd','\tmenu.add_item("마우스 따라오기",23)','\tmenu.add_item("마우스 따라오기",23)\n\trequests.install_menu(self)')
edit('desktop_pet.gd','\tplayer_interaction.begin(self,screen_point)','\trequests.pointer_begin(self)\n\tplayer_interaction.begin(self,screen_point)')
edit('desktop_pet.gd','func release_pointer() -> void:\n\tif not motion.held or menu.visible: return','func release_pointer() -> void:\n\tif not motion.held or menu.visible: return\n\trequests.pointer_release(self)\n\tif requests.soft_release(self): return')
edit('desktop_pet.gd','\tif dragging:\n\t\t# Allow','\trequests.pickup(self)\n\tif dragging:\n\t\t# Allow')
edit('desktop_pet.gd','\tmotion.advance(delta)','\trequests.before(self,delta)\n\tmotion.advance(delta)')
edit('desktop_pet.gd','\tplayer_interaction.advance(motion,delta)','\tplayer_interaction.advance(motion,delta)\n\trequests.advance(self,delta)')
edit('desktop_pet.gd','\tplayer_interaction.hover(self,screen_point,delta)','\trequests.cursor(self,screen_point,delta)\n\tif requests.kind.is_empty(): player_interaction.hover(self,screen_point,delta)')
edit('desktop_pet.gd','func menu_action(id: int) -> void:\n\tmotion.held=false','func menu_action(id: int) -> void:\n\tmotion.held=false\n\tif requests.menu_action(self,id): return')
edit('desktop_pet.gd','func open_menu() -> void:\n','func open_menu() -> void:\n\trequests.cancel(self)\n\trequests.refresh_menu(self)\n')
edit('desktop_pet_motion.gd','\t\t"attention":\n\t\t\treact("pet",2.2)\n\t\t\tsay("쓰다듬어 줘~")','\t\t"attention":\n\t\t\tif has_meta("requests21"): get_meta("requests21").attention_pending=true')
edit('desktop_pet_motion.gd','\tif initiative_cooldown>0: return false','\tif has_meta("requests21") and not get_meta("requests21").kind.is_empty() and satiety>=48 and hydration>=45 and energy>=35: return false\n\tif initiative_cooldown>0: return false')
edit('pet_state.gd','var activity_space="floor"','var request_frequency="normal"\nvar activity_space="floor"')
edit('pet_state.gd','\tload_furniture(data.get("furniture",{}))','\trequest_frequency=preload("res://scripts/pet_requests.gd").sanitize(data.get("request_frequency","normal"))\n\tload_furniture(data.get("furniture",{}))')
edit('pet_state.gd','{"version":8,','{"request_frequency":preload("res://scripts/pet_requests.gd").sanitize(request_frequency),"version":8,')
edit('friend_menu.gd','const SECTIONS=[[38,23,39]','const SECTIONS=[[38,23,39,940]')
edit('generated_species_art.gd','static func action_for(motion) -> String:\n','static func action_for(motion) -> String:\n\tif motion.has_meta("requests21"):\n\t\tvar requested=motion.get_meta("requests21").action(motion)\n\t\tif not requested.is_empty(): return requested\n')
# Raised-paw frame is selected from authored hand anchor metadata, not repainted.
edit('generated_species_art.gd','\tvar result=sample_frame(species,stage,sequence,index)','\tif motion.has_meta("requests21") and sequence=="wave": index=motion.get_meta("requests21").wave_index(motion,index)\n\tvar result=sample_frame(species,stage,sequence,index)')
