from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'resources/scripts/player_interaction.gd';s=f.read_text(encoding='utf-8-sig').replace('var startle_count=0','var startle_count=0\nvar button_since_sample=false').replace('func begin(p,point: Vector2) -> void:\n\tcancel_pass()','func begin(p,point: Vector2) -> void:\n\tpointer_button()')
s=s.replace('func cancel_pass() -> void:', 'func pointer_button() -> void:\n\tbutton_since_sample=true\n\tcancel_pass()\n\nfunc cancel_pass() -> void:')
s=s.replace('var distance=point.distance_to(previous)\n\tif not valid', 'var distance=point.distance_to(previous)\n\tvar clicked=button_since_sample\n\tbutton_since_sample=false\n\tif not valid').replace('not enabled or buttons or delta<=0','not enabled or buttons or clicked or delta<=0')
f.write_text(s,encoding='utf-8')
f=P/'build20.py';s=f.read_text(encoding='utf-8-sig').replace('event.pressed: player_interaction.cancel_pass()','event.pressed: player_interaction.pointer_button()');f.write_text(s,encoding='utf-8')
f=P/'tests/interact20_revision_test.gd';s=f.read_text(encoding='utf-8-sig').replace('"whole_segment","huge_jump"','"whole_segment","whole_segment_button","huge_jump"')
s=s.replace('elif mode=="whole_segment":','elif mode in ["whole_segment","whole_segment_button"]:\n\t\t\t\t\tif mode=="whole_segment_button":\n\t\t\t\t\t\tvar event=InputEventMouseButton.new();event.button_index=MOUSE_BUTTON_MIDDLE;event.pressed=true;p.handle_input(event)')
f.write_text(s,encoding='utf-8')
