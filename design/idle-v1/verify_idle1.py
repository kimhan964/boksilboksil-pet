"""Independent PNG/contact/alpha/color audit; no Godot, writes only idle-v1."""
from pathlib import Path
import json,hashlib,sys,io
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from build_idle1 import load_sources,IDS,CONFIG
def maximum_local(a,size,minimum=False):
    return np.array(Image.fromarray(a).filter(ImageFilter.MinFilter(size) if minimum else ImageFilter.MaxFilter(size)))
def interior_holes(alpha):
    im=Image.fromarray(np.where(alpha>=128,255,0).astype(np.uint8))
    ImageDraw.floodfill(im,(0,0),128)
    return np.array(im)==0

def main():
    installed,audits=load_sources()
    report={}; failures=[]
    for s in IDS:
        m=json.loads((OUT/'build'/s/'manifest.json').read_text(encoding='utf-8'))
        for age,meta in m['stages'].items():
            key=s+'/'+age
            bank=np.array(Image.open(OUT/'build'/s/meta['file']).convert('RGBA'))
            source=np.array(installed[s,age])
            assert bank.shape==(2048,2048,4),(key,bank.shape)
            cels=[bank[i//8*256:i//8*256+256,i%8*256:i%8*256+256] for i in range(60)]
            alpha=source[:,:,3]
            contact=np.arange(256)[:,None]>=meta['contact_lock_y']
            contact=np.broadcast_to(contact,(256,256)).copy()
            yy,xx=np.mgrid[:256,:256]
            for cx,cy,rx,ry in meta['contact_ellipses']:
                contact|=((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1
            dilation=maximum_local(alpha,9)>0
            opaque_core=maximum_local(alpha,9,True)>=250
            original_hole_envelope=maximum_local((interior_holes(alpha)*255).astype(np.uint8),9)>0
            border=np.zeros((256,256),bool);border[[0,-1],:]=True;border[:,[0,-1]]=True
            # Local convex color envelope: interpolation may mix nearby source
            # colors but may not introduce colors outside a 4px source neighborhood.
            lo=np.stack([maximum_local(source[:,:,c],9,True) for c in range(3)],-1).astype(int)-8
            hi=np.stack([maximum_local(source[:,:,c],9) for c in range(3)],-1).astype(int)+8
            eye=np.zeros((256,256),bool); yy,xx=np.mgrid[:256,:256]
            for cx,cy,rx,ry in meta['eyes']:eye|=((xx-cx)/(rx+7))**2+((yy-cy)/(ry+7))**2<1
            changed_contacts=0;edge_new=0;outside=0;holes=0;color_bad=0
            max_area=0;adjacent_rgba=[];unique=set();new_enclosed=0
            areasource=int((alpha>127).sum())
            for i,a in enumerate(cels):
                unique.add(hashlib.sha256(a.tobytes()).hexdigest())
                changed_contacts=max(changed_contacts,int(np.any(a!=source,axis=2)[contact].sum()))
                edge_new=max(edge_new,int(((a[:,:,3]>0)&(alpha==0)&border).sum()))
                outside=max(outside,int(((a[:,:,3]>8)&~dilation).sum()))
                holes=max(holes,int(((a[:,:,3]<200)&opaque_core).sum()))
                new_enclosed=max(new_enclosed,int((interior_holes(a[:,:,3])&~original_hole_envelope).sum()))
                max_area=max(max_area,abs(int((a[:,:,3]>127).sum())-areasource)/areasource)
                rgb=a[:,:,:3].astype(int)
                bad=np.any((rgb<lo)|(rgb>hi),axis=2)&opaque_core&~eye&(a[:,:,3]>250)
                color_bad=max(color_bad,int(bad.sum()))
                if i:adjacent_rgba.append(int(np.any(a!=cels[i-1],axis=2).sum()))
            # Reconstruct exported low-res geometric field to measure physical
            # adjacent/loop movement, separately from eye compression.
            fields=np.load(OUT/'build'/s/meta['fields'])
            ds=[]
            for frame in meta['frames']:
                dx=fields['torso']*frame['torso_x_pixels']+fields['part_dx']*frame['secondary_multiplier']
                dy=fields['torso']*frame['torso_y_pixels']+fields['part_dy']*frame['secondary_multiplier']
                ds.append(np.stack([dx,dy],-1))
            max_move=max(float(np.linalg.norm(ds[i]-ds[i-1],axis=2).max()) for i in range(60))
            max_warp=max(float(np.linalg.norm(v,axis=2).max()) for v in ds)
            r=dict(size_ok=True,frame0_rgba_identical=np.array_equal(cels[0],source),
                frame59_rgba_identical=np.array_equal(cels[-1],source),
                foot_contact_changed_pixels=changed_contacts,unique_frames=len(unique),
                last_first_changed_pixels=int(np.any(cels[-1]!=cels[0],axis=2).sum()),
                max_adjacent_geometric_movement_px=round(max_move,6),max_absolute_warp_px=round(max_warp,6),
                max_adjacent_changed_pixels=max(adjacent_rgba),new_border_pixels=edge_new,
                alpha_outside_4px_source_envelope=outside,new_opaque_core_holes=holes,new_enclosed_hole_pixels=new_enclosed,
                max_silhouette_area_relative_change=round(max_area,6),
                max_color_envelope_violations_excluding_blink=color_bad,
                blink_method=meta['blink_method'],source_rgba_sha256=hashlib.sha256(source.tobytes()).hexdigest(),
                bank_sha256=hashlib.sha256((OUT/'build'/s/meta['file']).read_bytes()).hexdigest())
            r['pass']=bool(r['frame0_rgba_identical'] and r['frame59_rgba_identical'] and changed_contacts==0 and edge_new==0 and outside==0 and holes==0 and new_enclosed==0 and max_move<=.9 and max_warp<=2.6 and max_area<=.035 and color_bad<=32 and len(unique)>=20)
            if not r['pass']:failures.append(key)
            report[key]=r
            print(key,'PASS' if r['pass'] else 'FAIL','unique',len(unique),'foot',changed_contacts,'move',round(max_move,3),'holes',holes,'color',color_bad,'area',round(max_area,4),flush=True)
    fox_equal=(OUT/'build/fox/adult.png').read_bytes()==(OUT/'build/fox/baby.png').read_bytes()
    result=dict(all_pass=not failures and fox_equal,failures=failures,fox_identical=fox_equal,
        limits=dict(adjacent_geometric_px=.9,absolute_warp_px=2.6,alpha_envelope_px=4,silhouette_area=.035,color_envelope_tolerance=8,color_violation_pixels=32),
        notes=['Eye compression is measured separately from body displacement; local skin fill is allowed only in eye masks.',
               'Checks are pixel/field checks, not a claim of runtime or clothing compatibility.',
               'Original alpha holes and speckles are preserved; new holes tested in previously opaque core.'],
        banks=report)
    (OUT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('ALL_PASS',result['all_pass'])
    return 0 if result['all_pass'] else 1
if __name__=='__main__':sys.exit(main())
