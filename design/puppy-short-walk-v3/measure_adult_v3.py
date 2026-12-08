"""Read old/new banks; save quantitative review only under this directory."""
import json, numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from evaluate_candidates import ROOT,OUT,cel,paw,lab,head,white
def erode(m,n=3): return np.array(Image.fromarray(m.astype('uint8')*255).filter(ImageFilter.MinFilter(n)))>0
def dilate(m,n=3): return np.array(Image.fromarray(m.astype('uint8')*255).filter(ImageFilter.MaxFilter(n)))>0
def masks(im):
 a=np.array(im);r,g,b=a[:,:,:3].astype(float).transpose(2,0,1);yy,xx=np.mgrid[:256,:256];o=a[:,:,3]>=242
 return {'face':erode(o&(xx>=118)&(xx<220)&(yy>=95)&(yy<165)&(r>205)&(g>180)&(b>135)&(r-g<70)&(g-b<85)),
 'collar':erode(o&(xx>=70)&(xx<220)&(yy>=145)&(yy<200)&(r>150)&(g<90)&(b<90))}
def diff(a,b,roi=None):
 a=np.array(a).astype(float);b=np.array(b).astype(float);mask=(a[:,:,3]>12.75)|(b[:,:,3]>12.75)
 if roi is not None: mask &=roi
 pa=np.dstack((a[:,:,:3]*a[:,:,3:4]/255,a[:,:,3]));pb=np.dstack((b[:,:,:3]*b[:,:,3:4]/255,b[:,:,3]))
 return {'union_mae_0_255':float(np.abs(pa-pb)[mask].mean()),'union_rmse_0_255':float(np.sqrt(((pa-pb)[mask]**2).mean())),'changed_rgba_pixels':int(np.any(a!=b,axis=2)[mask].sum())}
def outline(im):
 a=np.array(im);sil=a[:,:,3]>=128;inner=sil&~erode(sil,9);perim=sil&~erode(sil,3);dark=(a[:,:,:3].max(axis=2)<85)&(a[:,:,3]>=230);roi=np.zeros_like(sil);roi[:165]=True
 return float((dark&inner&roi).sum()/max(1,(perim&roi).sum()))
def paw_center(im,left,right):
 a=np.array(im)[:,:,3];coords=np.argwhere(a[200:,left:right]>=128)
 if len(coords)==0:return None,None
 bottom=int(coords[:,0].max()+200);row=a[bottom-3,left:right]>=128;d=np.diff(np.r_[False,row,False].astype(int));starts=np.flatnonzero(d==1);ends=np.flatnonzero(d==-1);i=np.argmax(ends-starts)
 return float(left+(starts[i]+ends[i]-1)/2),bottom
old=Image.open(ROOT/'assets/walk-v14/puppy/adult-short-v2.png').convert('RGBA')
new=Image.open(ROOT/'assets/walk-v14/puppy/adult-short-v3.png').convert('RGBA')
banks={'v2':[cel(old,i) for i in range(60)],'v3':[cel(new,i) for i in range(60)]}
refs=[banks['v2'][i] for i in [30,48]];mm=[masks(im) for im in refs];fixed={k:mm[0][k]&mm[1][k] for k in mm[0]}
fixedreport={}
for i in range(3):
 im=Image.open(OUT/'candidates'/f'cand{i}_registered.png').convert('RGBA');a=np.array(im);row={}
 for name,m in fixed.items():
  ref=np.concatenate([np.array(im)[:,:,:3][m].astype(float) for im in refs]);rgb=a[:,:,:3][m].astype(float);delta=rgb.mean(axis=0)-ref.mean(axis=0)
  row[name]={'pixels':int(m.sum()),'mean_rgb':rgb.mean(axis=0).tolist(),'reference_mean_rgb':ref.mean(axis=0).tolist(),'delta_rgb_vector':delta.tolist(),'delta_rgb_norm':float(np.linalg.norm(delta)),'delta_e76':float(np.linalg.norm(lab(rgb).mean(axis=0)-lab(ref).mean(axis=0))),'median_rgb':np.median(rgb,axis=0).tolist(),'iqr_rgb':(np.percentile(rgb,75,axis=0)-np.percentile(rgb,25,axis=0)).tolist(),'opacity_retained':float((a[:,:,3][m]>=242).mean())}
 row['outline_band_dark_area_per_perimeter']=outline(im);row['head']=head(im);row['ground_row_alpha_128']=int(np.argwhere(a[:,:,3]>=128)[:,0].max());fixedreport[str(i)]=row
metadata=json.loads((ROOT/'assets/walk-v14/puppy/manifest.json').read_text(encoding='utf8'))['stages']['adult'];scale=110*.73/metadata['reference_height'];stride=metadata['stride'];curve=np.array(metadata['travel_curve'])
allmetrics={}
for bank,ims in banks.items():
 rows=[]
 for i in range(31,48):
  im=ims[i];a=np.array(im);rows.append({'frame':i,**paw(im),'ground_row_alpha_128':int(np.argwhere(a[:,:,3]>=128)[:,0].max()),'previous_diff':diff(ims[i-1],im)})
 diffs=[{'from':i-1,'to':i,**diff(ims[i-1],ims[i])} for i in range(31,49)]
 upper=np.zeros((256,256),bool);upper[50:190,30:244]=True
 udiffs=[{'from':i-1,'to':i,**diff(ims[i-1],ims[i],upper)} for i in range(31,49)]
 contacts=[]
 for win in metadata['contact_windows']:
  fr=list(range(win[0],win[1]+1));xs=np.array([paw_center(ims[i%60],win[2],win[3])[0] for i in fr]);world=xs+stride*curve[fr];contacts.append({'window':win,'residual_atlas_px':float(np.ptp(world)),'residual_screen_px':float(np.ptp(world)*scale)})
 bridge={}
 for label,left,right in [('near_fore',120,180),('near_hind',48,98)]:
  rowsb=[]
  for i in range(30,49):
   x,y=paw_center(ims[i],left,right);rowsb.append({'frame':i,'x':x,'bottom':y,'world_x':x+stride*curve[i]})
  bridge[label]={'rows':rowsb,'range_atlas_px':float(np.ptp([r['world_x'] for r in rowsb])),'range_screen_px':float(np.ptp([r['world_x'] for r in rowsb])*scale),'caution':'NOT a planted-foot residual: broad ROI changes paw identity after approximately frame42. Full30..48 range is geometry only.'}
 allmetrics[bank]={'frames_31_47':rows,'summary':{'soft_pixels_sum':sum(r['soft_pixels'] for r in rows),'soft_pixels_mean':float(np.mean([r['soft_pixels'] for r in rows])),'soft_pixels_max':max(r['soft_pixels'] for r in rows),'interior_soft_pixels_sum':sum(r['interior_soft_pixels'] for r in rows),'interior_soft_pixels_mean':float(np.mean([r['interior_soft_pixels'] for r in rows])),'interior_soft_pixels_max':max(r['interior_soft_pixels'] for r in rows),'interior_alpha_deficit_sum':sum(r['interior_alpha_deficit'] for r in rows),'ground_range':[min(r['ground_row_alpha_128'] for r in rows),max(r['ground_row_alpha_128'] for r in rows)],'ground_std':float(np.std([r['ground_row_alpha_128'] for r in rows])),'adjacent_diff_max':max(diffs,key=lambda d:d['union_mae_0_255']),'upper_body_diff_max':max(udiffs,key=lambda d:d['union_mae_0_255'])},'adjacent_diffs':diffs,'upper_body_diffs':udiffs,'reliable_contacts':contacts,'bridge_geometry':bridge}
stance={}
for bank,ims in banks.items():
 rows=[]
 for i in range(30,41):
  x,y=paw_center(ims[i],120,190)
  rows.append({'frame':i,'x_canvas':x,'bottom_row':y,'body_travel_canvas':float(stride*curve[i]),'world_x_screen':float((x+stride*curve[i])*scale)})
 stance[bank]={'frames':rows,'range_screen_px_30_39':float(np.ptp([r['world_x_screen'] for r in rows[:10]])),'range_screen_px_30_40':float(np.ptp([r['world_x_screen'] for r in rows])),'paw_forward_canvas_30_40':rows[-1]['x_canvas']-rows[0]['x_canvas'],'caution':'v2 lifts/occludes partway through this interval; v3 remains at ground232 through40'}
decision={'activate':False,'chosen_candidate_for_review':0,'adult_manifest_unchanged':True,'baby_unchanged':True,'contact_curve_changed':False,'reasons':['unwrap seam notch and vertical shoulder edge','ghosts recur at43-44','adjacent difference and ground variation worsened','planted front foot moves forward; any monotonic travel curve cannot anchor it'],'contact_analysis':stance,'minimum_v3_drift_with_any_nondecreasing_travel_px':float(8*scale),'reliable_windows_0_30_and48_60_unchanged':True}
(OUT/'decision.json').write_text(json.dumps(decision,indent=2),encoding='utf8')

report={'metric_definition':{'paw_roi':'x=32..219,y=200..239; alpha .05<a<.9; interior = silhouette alpha>.05 eroded2px (5x5)','diff':'mean absolute difference of premultiplied RGBA on union alpha>.05, 0..255; transitions30->31 through47->48','screen_scale':scale,'fixed_palette_masks':'intersection of cream-face/red-collar masks from original30+48, eroded1px; same coordinates for every candidate','outline_proxy':'opaque maxRGB<85 in inner4px silhouette band / inner1px perimeter, y<165'},'fixed_palette':fixedreport,'reference_outline_proxy':[outline(im) for im in refs],'banks':allmetrics}
(OUT/'quality_metrics.json').write_text(json.dumps(report,indent=2),encoding='utf8')
# Compact per-frame comparison is also readable without a JSON viewer.
lines=['frame,v2_soft,v3_soft,v2_interior_soft,v3_interior_soft,v2_ground,v3_ground,v2_prev_diff,v3_prev_diff']
for a,b in zip(allmetrics['v2']['frames_31_47'],allmetrics['v3']['frames_31_47']):
 lines.append(','.join(map(str,[a['frame'],a['soft_pixels'],b['soft_pixels'],a['interior_soft_pixels'],b['interior_soft_pixels'],a['ground_row_alpha_128'],b['ground_row_alpha_128'],round(a['previous_diff']['union_mae_0_255'],5),round(b['previous_diff']['union_mae_0_255'],5)])))
(OUT/'frame_metrics.csv').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(json.dumps({'fixed_palette':fixedreport,'reference_outline_proxy':report['reference_outline_proxy'],'summaries':{k:v['summary'] for k,v in allmetrics.items()},'contacts':{k:v['reliable_contacts'] for k,v in allmetrics.items()},'bridge_ranges':{k:{name:{q:data[q] for q in ['range_atlas_px','range_screen_px']} for name,data in v['bridge_geometry'].items()} for k,v in allmetrics.items()}},indent=2))
