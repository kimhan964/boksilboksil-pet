from pathlib import Path
import json,sys,shutil,hashlib,struct,numpy as np
from PIL import Image
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; S=P/'resources'; INSTALL=ROOT.parent/'복슬복슬펫/0.33.0-small-preview'
BASE='53c68e6048a1d05900f58959b2518c9f791f9f4805584f5026ad162931c1e854'
sys.path.insert(0,str(ROOT/'tools'));import hotpatch_pack
sys.path.insert(0,str(ROOT/'design/fennec-v1/walk3'));from prepare_patch import index
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,t):
 f=S/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(t,encoding='utf-8',newline='\n')
def baseline(n):return (P/'baseline'/n).read_text(encoding='utf-8')
def main():
 assert sha(INSTALL/'DesktopFriends.pck')==BASE
 for folder in (P.parent/'build').iterdir():
  if not folder.is_dir():continue
  meta=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
  for age,spec in meta['stages'].items():
   dest=S/'assets/idle19'/folder.name;dest.mkdir(parents=True,exist_ok=True)
   # Preserve Godot's installed decoder bytes, including invisible white RGB.
   # Python's transparent canvas was zero RGB; Godot's canvas uses white RGB.
   # Visible pixels are identical. Normalize transparent pixels/contact only.
   bank=Image.open(folder/(age+'.png')).convert('RGBA')
   raw=np.array(Image.open(P/'raw-first/baseline'/(folder.name+'-'+age+'.png')).convert('RGBA'))
   original=np.array(bank.crop((0,0,256,256)))
   assert np.array_equal(raw[raw[:,:,3]>0],original[raw[:,:,3]>0])
   contact=np.load(folder/spec['fields'])['contact']
   for i,row in enumerate(spec['frames']):
    frame=np.array(bank.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)))
    if row['original_hold']:frame=raw.copy()
    else:
     invisible=(frame[:,:,3]==0)&(raw[:,:,3]==0);frame[invisible]=raw[invisible];frame[contact]=raw[contact]
    bank.paste(Image.fromarray(frame),(i%8*256,i//8*256))
   bank.save(dest/(age+'.png'),compress_level=6)
   spec['godot_runtime_reference_rgba_sha256']=hashlib.sha256(raw.tobytes()).hexdigest()
   spec['approved_prototype_png_sha256']=sha(folder/(age+'.png'))
   spec['invisible_rgb_note']='Only fully transparent RGB normalized to actual Godot installed decode; visible prototype pixels preserved.'
   (dest/(age+'.json')).write_text(json.dumps(spec,separators=(',',':')),encoding='utf-8')
   fld=np.load(folder/spec['fields'])
   np.stack([fld['torso'],fld['part_dx'],fld['part_dy']],-1).astype('<f4').tofile(dest/(age+'.field'))
 t=baseline('scripts/generated_species_art.gd')
 needle='static func sample(motion) -> Dictionary:\n'
 assert t.count(needle)==1
 t=t.replace(needle,needle+'\treturn preload("res://scripts/idle19_art.gd").apply(motion,legacy_sample19(motion))\n\nstatic func legacy_sample19(motion) -> Dictionary:\n')
 save('scripts/generated_species_art.gd',t)
 t=baseline('scripts/desktop_pet_view.gd')
 t=t.replace('\tsprite.texture=generated_sample.texture','\tpreload("res://scripts/idle19_art.gd").bind_body(sprite.material,generated_sample)\n\tsprite.texture=generated_sample.texture',1)
 save('scripts/desktop_pet_view.gd',t)
 t=baseline('scripts/animal_blend.gdshader')
 t=t.replace('uniform sampler2D next_frame', 'uniform bool idle19_transition=false;\nuniform sampler2D idle19_field : filter_linear, repeat_disable;\nuniform vec3 idle19_coefficients;\nuniform sampler2D next_frame',1)
 t=t.replace(' vec4 a=texture(TEXTURE,UV), b=texture(next_frame,UV);',' vec2 sample_uv=UV;\n if(idle19_transition){\n  vec3 field=texture(idle19_field,UV).rgb;\n  vec2 shift=field.r*idle19_coefficients.xy+field.gb*idle19_coefficients.z;\n  shift*=min(1.0,2.0/max(length(shift),0.00001));\n  sample_uv-=shift/256.0;\n }\n vec4 a=texture(TEXTURE,sample_uv), b=texture(next_frame,sample_uv);')
 save('scripts/animal_blend.gdshader',t)
 t=baseline('scripts/outfit_layer.gd')
 t=t.replace('\tvar used=Metrics.used_rect(view.sprite.texture)','\tvar idle19=bool(view.generated_sample.get("idle19",false))\n\tvar fit_texture:Texture2D=view.generated_sample.get("idle19_reference",view.sprite.texture)\n\tvar used=Metrics.used_rect(fit_texture)')
 t=t.replace('fox_neck=fennec_neck(view.sprite.texture)','fox_neck=fennec_neck(fit_texture)')
 t=t.replace('\tif fitting_material:\n','\tif fitting_material:\n\t\tfitting_material.set_shader_parameter("idle19_active",idle19 or view.generated_sample.get("idle19_transition",false))\n\t\tfitting_material.set_shader_parameter("idle19_transition",view.generated_sample.get("idle19_transition",false))\n\t\tif idle19 or view.generated_sample.get("idle19_transition",false):\n\t\t\tfitting_material.set_shader_parameter("idle19_field",view.generated_sample.idle19_field)\n\t\t\tfitting_material.set_shader_parameter("idle19_coefficients",view.generated_sample.idle19_coefficients)\n',1)
 save('scripts/outfit_layer.gd',t)
 t=baseline('scripts/outfit_mask.gdshader')
 t=t.replace('uniform sampler2D body_texture','uniform bool idle19_active=false;\nuniform bool idle19_transition=false;\nuniform sampler2D idle19_field : filter_linear, repeat_disable;\nuniform vec3 idle19_coefficients;\nuniform sampler2D body_texture',1)
 t=t.replace('\tvec4 cloth=texture(TEXTURE,UV)*COLOR;\n','')
 t=t.replace('\tvec2 body_uv=body_pixel/body_size;','\tvec2 original_pixel=body_pixel;\n\tif(idle19_active){\n\t\tvec3 f=texture(idle19_field,body_pixel/256.0).rgb;\n\t\tvec2 shift=f.r*idle19_coefficients.xy;\n\t\tif(idle19_transition){shift+=f.gb*idle19_coefficients.z;shift*=min(1.0,2.0/max(length(shift),0.00001));}\n\t\toriginal_pixel-=shift;\n\t}\n\tvec2 cloth_uv=(original_pixel-fit_origin)/(garment_size*fit_scale);\n\tvec4 cloth=texture(TEXTURE,cloth_uv)*COLOR;\n\tcloth.a*=step(0.0,cloth_uv.x)*step(0.0,cloth_uv.y)*step(cloth_uv.x,1.0)*step(cloth_uv.y,1.0);\n\tvec2 body_uv=(idle19_transition?original_pixel:body_pixel)/body_size;')
 t=t.replace('body_pixel.x):smoothstep(head_boundary-2.0,head_boundary+2.0,body_pixel.y)','original_pixel.x):smoothstep(head_boundary-2.0,head_boundary+2.0,original_pixel.y)')
 # CanvasItem COLOR already includes TEXTURE at unwarped UV. Preserve the
 # original squared garment color, but never multiply by unwarped alpha.
 t=t.replace('void fragment(){','varying vec4 idle19_vertex_tint;\nvoid vertex(){idle19_vertex_tint=COLOR;}\nvoid fragment(){',1)
 t=t.replace('vec4 cloth=texture(TEXTURE,cloth_uv)*COLOR;','vec4 cloth_sample=texture(TEXTURE,cloth_uv);\n\tvec4 cloth=idle19_active ? cloth_sample*cloth_sample*idle19_vertex_tint : cloth_sample*COLOR;')
 save('scripts/outfit_mask.gdshader',t)
 names=sorted(f.relative_to(S).as_posix() for f in S.rglob('*') if f.is_file())
 candidate=P/'candidate19.pck'
 if candidate.exists():
  rev=P/'revisions';rev.mkdir(exist_ok=True);tag=str(len(list(rev.glob('*.pck'))))
  candidate.rename(rev/('candidate19-'+tag+'.pck'))
  j=P/'candidate19.pck.idle19-journal.json'
  if j.exists():j.rename(rev/('journal-'+tag+'.json'))
 shutil.copy2(INSTALL/'DesktopFriends.pck',candidate);hotpatch_pack.SOURCE=S;hotpatch_pack.patch(candidate,names,'idle19')
 a=index(INSTALL/'DesktopFriends.pck');b=index(candidate)
 changed=sorted(n for n in a if a[n]!=b.get(n));added=sorted(set(b)-set(a))
 assert set(changed+added)==set(names) and set(a)<=set(b)
 audit={'baseline_sha256':BASE,'candidate_sha256':sha(candidate),'changed':changed,'added':added,'unexpected_changes':[],'untouched_entries':sum(a[n]==b[n] for n in a),'resources':{n:b[n] for n in names},'animal_pack_sha256':{f.name:sha(f) for f in (INSTALL/'animal-packs').glob('*.pck')}}
 (P/'patch-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
 print('CANDIDATE19',audit['candidate_sha256'],'changed',len(changed),'added',len(added),flush=True)
 (P/'PROGRESS.md').write_text('# Candidate19\nPack built; runtime validation pending. No installation.\n',encoding='utf-8')
if __name__=='__main__':main()
