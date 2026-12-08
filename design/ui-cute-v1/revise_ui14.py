from pathlib import Path
import runpy
P=Path(__file__).resolve().parent
runpy.run_path(str(P/'patch_ui14.py'))
S=P/'resources/scripts';C='preload("res://scripts/cozy_ui.gd")'
def read(n):return (S/n).read_text(encoding='utf-8')
def write(n,s):(S/n).write_text(s,encoding='utf-8')
s=read('friend_menu.gd').replace('Vector2i(480,710)','Vector2i(560,800)').replace('picture("grow-v1",22)','picture("grow-v1",26)').replace('picture("friendship-v1",22)','picture("friendship-v1",26)').replace('["together","table","home","journal"][i],28)','["together","table","home","journal"][i],30)').replace('box("dce5d2" if','box("e3f0e5" if')
s=s.replace('button.custom_minimum_size.y=44','button.custom_minimum_size.y=62').replace(C+'.button(button)',C+'.button(button)\n\tbutton.alignment=HORIZONTAL_ALIGNMENT_LEFT\n\t'+C+'.decorate(button,"",40)')
s=s.replace('decorate(quick,"meal-basic")','decorate(quick,"meal-basic",40)').replace('["meal-basic","meal-hearty","meal-snack","meal-special"][i])','["meal-basic","meal-hearty","meal-snack","meal-special"][i],40)').replace('Icons.decorate(album_button,"journal",28)','Icons.decorate(album_button,"journal",40)').replace('.get(id,"journal")))','.get(id,"journal")),40)')
# Species portraits/food textures keep their original aspect while respecting 40px slots.
s=s.replace('button.icon=portrait_sample.texture','button.icon=portrait_sample.texture\n\t\t\t\tbutton.expand_icon=true\n\t\t\t\tbutton.add_theme_constant_override("icon_max_width",40)')
s=s.replace('button.icon=Food.icon_for(pet.species,food_id)\n\t\t\t\tif favorite','button.icon=Food.icon_for(pet.species,food_id)\n\t\t\t\tbutton.expand_icon=true\n\t\t\t\tbutton.add_theme_constant_override("icon_max_width",40)\n\t\t\t\tif favorite')
write('friend_menu.gd',s)
for n in ['furniture_room.gd','furniture_window.gd']:
 s=read(n).replace(C+'.box("fffefb",24)',C+'.outer_box()')
 if n=='furniture_room.gd':s=s.replace('500,620','500,690').replace('500,500 if toys else 620','500,570 if toys else 690').replace('456,580','456,650').replace('456,460 if toys else 580','456,530 if toys else 650')
 else:s=s.replace('340,220','380,290')
 write(n,s)
s=read('commerce_access.gd').replace('Vector2i(480,260)','Vector2i(500,350)');write('commerce_access.gd',s)
s=read('animal_pack_manager.gd').replace('Vector2i(480,300)','Vector2i(500,370)');write('animal_pack_manager.gd',s)
s=read('main.gd').replace('Vector2i(420,190)','Vector2i(460,260)').replace('Vector2i(530,310)','Vector2i(560,380)');write('main.gd',s)
s=read('furniture_room.gd').replace('column.add_child(heading)','var header_row=HBoxContainer.new()\n\theading.size_flags_horizontal=Control.SIZE_EXPAND_FILL\n\tcolumn.add_child(header_row)\n\theader_row.add_child(heading)').replace('home_icon.position=Vector2(354,0)','home_icon.custom_minimum_size=Vector2(56,56)').replace('background.add_child(home_icon)','header_row.add_child(home_icon)')
s=s.replace('500,690','500,750').replace('500,570 if toys else 690','500,630 if toys else 750').replace('456,650','456,710').replace('456,530 if toys else 650','456,590 if toys else 710');write('furniture_room.gd',s)
for n in ['furniture_room.gd','furniture_window.gd']:
 s=read(n);indent='\t' if n=='furniture_room.gd' else '\t\t';window='panel' if n=='furniture_room.gd' else 'size_editor'
 s=s.replace('var background=Panel.new()','var backdrop=ColorRect.new()\n'+indent+'backdrop.color=Color("fff8ee")\n'+indent+'backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)\n'+indent+window+'.add_child(backdrop)\n'+indent+'var background=Panel.new()')
 write(n,s)
print('UI14 visual revision applied')
