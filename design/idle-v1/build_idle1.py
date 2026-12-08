"""Read-only installed-source extraction + isolated, deterministic idle bank study.
Run with Python -B. Every write is constrained to this script's directory.
"""
from pathlib import Path
import io, json, hashlib, struct, math, time, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent.parent
INSTALL=ROOT.parent/'복슬복슬펫'/'0.33.0-small-preview'
IDS=['rabbit','otter','squirrel','hedgehog','raccoon','fox','bear','owl','cat','puppy','hamster','panda','red_panda','lamb','koala','penguin']
N=60; SIZE=256; COLS=8; SS=2
Y,X=np.mgrid[:256,:256].astype(np.float32)
# Individually positioned from inspect_adult.png / inspect_baby.png, opened at 2x.
# torso polygons include the head as a rigid-translation plateau; no face reshaping.
# part entries: kind, center x/y, radii x/y, hinge x/y, maximum angle radians.
CONFIG={
'rabbit': {'baby':dict(neck=164,body=[(62,15),(171,14),(201,99),(198,165),(176,211),(85,216),(67,172)],eyes=[(128,123,12,15),(173,117,8,13)],parts=[('ear',116,47,47,45,128,91,.018)],amp=1.5)},
'otter':{
'adult':dict(neck=140,body=[(63,37),(188,37),(216,104),(204,206),(177,225),(70,225),(52,155)],eyes=[(128,100,9,10),(184,94,7,9)],parts=[('tail',39,195,30,20,69,199,.035)],amp=1.7),
'baby':dict(neck=154,body=[(57,37),(190,37),(224,107),(200,210),(168,223),(66,223),(51,161)],eyes=[(125,110,10,11),(188,104,8,10)],parts=[('tail',36,192,31,22,69,198,.032)],amp=1.5)},
'squirrel':{
'adult':dict(neck=164,body=[(91,72),(172,73),(190,119),(188,171),(183,221),(91,224),(75,188)],eyes=[(124,133,7,8),(166,133,6,8)],parts=[('tail',47,133,40,49,76,181,.025),('ear',112,87,14,22,115,111,.028),('ear',156,87,12,19,155,110,-.023)],amp=1.5),
'baby':dict(neck=173,body=[(91,84),(174,84),(192,137),(182,176),(180,224),(89,225),(77,192)],eyes=[(123,146,7,8),(167,145,6,8)],parts=[('tail',48,144,38,48,78,185,.026),('ear',111,101,14,20,113,122,.026),('ear',157,104,13,19,156,123,-.022)],amp=1.4)},
'hedgehog':{
'adult':dict(neck=177,body=[(9,43),(91,39),(158,54),(211,91),(240,144),(229,195),(196,220),(48,219),(15,174)],eyes=[(153,153,10,10),(207,149,8,9)],parts=[],amp=1.4),
'baby':dict(neck=184,body=[(13,63),(81,62),(161,77),(204,105),(226,153),(211,203),(178,219),(39,217),(16,175)],eyes=[(132,164,10,10),(184,159,8,10)],parts=[],amp=1.2)},
'raccoon':{
'adult':dict(neck=165,body=[(76,71),(180,69),(202,132),(185,181),(183,225),(76,229),(67,174)],eyes=[(130,135,10,11),(169,132,8,10)],parts=[('tail',48,185,43,39,86,190,.020)],amp=1.7,sway=.45),
'baby':dict(neck=176,body=[(73,81),(180,80),(206,146),(185,184),(181,226),(76,228),(67,177)],eyes=[(132,145,11,12),(171,143,9,11)],parts=[('tail',48,189,43,38,87,193,.018)],amp=1.5,sway=.35)},
'fox':{
'adult':dict(neck=177,body=[(48,49),(161,44),(178,116),(186,152),(160,179),(162,221),(111,232),(86,199),(82,166),(49,135)],eyes=[(118,144,8,9),(159,141,7,9)],parts=[('ear',76,94,26,44,94,133,.018),('ear',163,87,22,45,149,132,-.018),('tail',70,193,29,27,102,210,.025)],amp=1.5)},
'bear':{
'adult':dict(neck=139,body=[(65,26),(173,24),(203,88),(203,176),(181,228),(67,229),(37,178),(44,136)],eyes=[(130,96,8,10),(175,94,7,9)],parts=[],amp=2.,sway=.6),
'baby':dict(neck=151,body=[(55,27),(177,15),(209,95),(201,182),(181,228),(63,228),(42,170),(47,133)],eyes=[(126,107,9,10),(178,102,8,10)],parts=[],amp=1.7,sway=.45)},
'owl':{
'adult':dict(neck=157,body=[(55,20),(192,21),(210,107),(211,170),(194,217),(57,218),(33,178),(43,116)],eyes=[(124,107,11,13),(175,105,9,12)],parts=[('tilt',131,89,79,70,137,149,.006)],amp=1.6),
'baby':dict(neck=156,body=[(50,19),(188,20),(211,100),(211,171),(191,218),(56,217),(34,168),(39,101)],eyes=[(119,116,12,14),(169,114,11,13)],parts=[('tilt',127,91,79,70,136,149,.006)],amp=1.4)},
'cat':{
'adult':dict(neck=164,body=[(77,40),(202,48),(215,109),(213,159),(184,187),(190,224),(61,227),(65,178),(65,116)],eyes=[(130,124,10,11),(181,126,8,10)],parts=[('tail',40,146,29,34,62,185,.028),('ear',105,70,25,33,105,99,.022),('ear',186,82,22,29,179,109,-.022)],amp=1.5),
'baby':dict(neck=172,body=[(71,53),(199,61),(211,121),(211,167),(187,193),(191,226),(61,225),(64,178),(63,120)],eyes=[(128,134,10,11),(179,138,8,10)],parts=[('tail',42,157,29,32,62,189,.026),('ear',101,81,24,30,104,111,.021),('ear',181,93,23,25,176,117,-.020)],amp=1.3)},
'puppy':{
'adult':dict(neck=162,body=[(74,66),(172,66),(216,128),(209,167),(176,195),(180,228),(67,226),(61,183),(57,137)],eyes=[(156,128,9,10),(203,126,6,9)],parts=[('ear',103,112,40,39,130,87,.018),('ear',224,134,17,24,211,112,-.018),('tail',53,164,19,30,67,186,.028)],amp=1.5),
'baby':dict(neck=177,body=[(74,77),(173,77),(215,143),(207,180),(181,209),(175,229),(70,226),(61,184),(61,143)],eyes=[(157,144,9,10),(205,140,7,9)],parts=[('ear',107,128,40,40,130,104,.017),('ear',224,149,17,25,209,125,-.017),('tail',58,180,20,29,76,200,.027)],amp=1.3)},
'hamster':{
'adult':dict(neck=151,body=[(54,25),(195,23),(219,108),(211,172),(193,227),(58,228),(49,180),(40,123)],eyes=[(126,102,12,13),(185,102,10,12)],parts=[],amp=1.2),
'baby':dict(neck=162,body=[(46,24),(198,23),(224,113),(212,181),(194,226),(55,227),(43,175),(36,118)],eyes=[(124,115,13,14),(191,113,11,14)],parts=[],amp=1.1)},
'panda':{
'adult':dict(neck=151,body=[(47,24),(199,23),(219,101),(210,168),(193,229),(57,231),(46,171),(39,104)],eyes=[(137,106,10,11),(186,99,8,10)],parts=[],amp=1.8,sway=.5),
'baby':dict(neck=163,body=[(45,24),(204,23),(232,108),(213,181),(190,229),(55,230),(39,170),(36,104)],eyes=[(138,119,11,12),(194,111,10,12)],parts=[],amp=1.6,sway=.4)},
'red_panda':{
'adult':dict(neck=154,body=[(70,53),(193,46),(212,113),(194,176),(190,229),(70,229),(69,172),(65,111)],eyes=[(133,122,7,8),(171,120,6,8)],parts=[('tail',49,165,44,50,88,195,.018),('ear',100,79,24,30,104,104,.020),('ear',171,72,22,29,168,99,-.020)],amp=1.6),
'baby':dict(neck=164,body=[(65,60),(192,54),(214,123),(193,184),(187,228),(70,229),(67,177),(62,119)],eyes=[(132,133,7,8),(171,132,6,8)],parts=[('tail',51,176,45,45,89,201,.018),('ear',94,87,24,31,103,116,.020),('ear',171,81,22,28,167,109,-.020)],amp=1.4)},
'lamb':{
'adult':dict(neck=155,body=[(85,38),(183,37),(215,102),(208,145),(194,201),(174,226),(70,221),(56,178),(73,130)],eyes=[(153,119,8,9),(196,117,7,9)],parts=[('ear',89,120,25,20,112,111,.025),('ear',222,120,20,20,206,108,-.025)],amp=1.5),
'baby':dict(neck=164,body=[(78,41),(189,43),(213,118),(210,151),(193,209),(174,226),(71,222),(56,179),(68,132)],eyes=[(149,133,8,9),(196,132,7,9)],parts=[('ear',84,133,26,19,108,121,.025),('ear',222,134,19,20,207,120,-.025)],amp=1.3)},
'koala':{
'adult':dict(neck=158,body=[(26,28),(94,16),(195,27),(230,88),(206,132),(200,178),(184,226),(67,229),(49,171),(51,121),(24,95)],eyes=[(129,113,8,10),(181,112,7,9)],parts=[],amp=1.6),
'baby':dict(neck=169,body=[(19,28),(95,16),(203,29),(230,91),(207,139),(201,181),(184,227),(67,229),(47,178),(42,128),(19,99)],eyes=[(123,127,9,10),(180,127,8,10)],parts=[],amp=1.4)},
'penguin':{
'adult':dict(neck=145,body=[(66,25),(177,24),(207,91),(203,147),(224,188),(186,218),(63,219),(30,182),(47,143),(48,82)],eyes=[(128,98,9,11),(181,96,7,10)],parts=[('tilt',132,89,78,64,139,139,.006)],amp=1.7),
'baby':dict(neck=157,body=[(52,26),(185,25),(213,97),(211,150),(225,191),(188,219),(61,219),(30,183),(43,140),(39,84)],eyes=[(125,115,10,12),(184,113,8,11)],parts=[('tilt',131,101,82,68,139,151,.006)],amp=1.5)}
}
CONFIG['fox']['baby']=CONFIG['fox']['adult'].copy()
CYCLES=dict(rabbit=4.8,otter=4.8,squirrel=4.2,hedgehog=5.2,raccoon=5.2,fox=4.8,bear=6.,owl=5.6,cat=4.8,puppy=4.4,hamster=3.6,panda=6.,red_panda=4.8,lamb=5.2,koala=6.,penguin=5.2)

FOOT_CONTACTS={'rabbit': {'baby': [(110, 225, 24, 12), (151, 224, 23, 12)]}, 'otter': {'adult': [(82, 220, 23, 12), (171, 220, 25, 12)], 'baby': [(82, 220, 24, 12), (173, 220, 25, 12)]}, 'squirrel': {'adult': [(105, 222, 22, 10), (155, 221, 23, 11)], 'baby': [(103, 222, 22, 10), (158, 221, 22, 10)]}, 'hedgehog': {'adult': [(70, 215, 22, 15), (114, 219, 22, 14), (184, 215, 27, 16)], 'baby': [(66, 217, 20, 13), (104, 221, 22, 12), (164, 216, 25, 15)]}, 'raccoon': {'adult': [(97, 220, 23, 13), (155, 220, 25, 13)], 'baby': [(98, 221, 24, 13), (155, 221, 24, 13)]}, 'fox': {'adult': [(120, 226, 17, 9), (145, 225, 13, 9)], 'baby': [(120, 226, 17, 9), (145, 225, 13, 9)]}, 'bear': {'adult': [(90, 219, 26, 14), (165, 219, 27, 14)], 'baby': [(88, 220, 27, 14), (166, 219, 28, 14)]}, 'owl': {'adult': [(92, 225, 22, 10), (164, 225, 22, 10)], 'baby': [(90, 225, 23, 10), (163, 225, 22, 10)]}, 'cat': {'adult': [(83, 220, 24, 14), (169, 221, 25, 13)], 'baby': [(83, 220, 25, 14), (168, 221, 25, 13)]}, 'puppy': {'adult': [(91, 215, 25, 16), (162, 223, 27, 14), (127, 213, 16, 10)], 'baby': [(90, 213, 25, 15), (158, 223, 28, 14), (125, 214, 16, 10)]}, 'hamster': {'adult': [(80, 222, 23, 10), (174, 222, 25, 10)], 'baby': [(78, 222, 25, 11), (175, 222, 26, 11)]}, 'panda': {'adult': [(80, 221, 28, 16), (176, 219, 28, 16)], 'baby': [(79, 221, 28, 16), (177, 219, 29, 16)]}, 'red_panda': {'adult': [(93, 220, 25, 14), (164, 220, 25, 14)], 'baby': [(93, 220, 25, 14), (162, 221, 25, 14)]}, 'lamb': {'adult': [(87, 215, 22, 15), (119, 211, 17, 11), (164, 219, 23, 15)], 'baby': [(87, 215, 22, 15), (119, 211, 17, 11), (165, 219, 23, 15)]}, 'koala': {'adult': [(89, 221, 26, 13), (164, 221, 26, 13)], 'baby': [(88, 221, 26, 13), (163, 221, 26, 13)]}, 'penguin': {'adult': [(93, 224, 27, 11), (166, 224, 26, 11)], 'baby': [(91, 225, 28, 11), (168, 225, 28, 11)]}}
for _s,_ages in FOOT_CONTACTS.items():
    for _age,_feet in _ages.items(): CONFIG[_s][_age]['feet']=_feet

def write_json(path,data):
    path=Path(path); assert path.resolve().is_relative_to(OUT)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(data): return hashlib.sha256(data).hexdigest()
class Pack:
    def __init__(self,path):
        self.path=path; self.f=path.open('rb'); h=self.f.read(100)
        assert h[:4]==b'GDPC'
        version=struct.unpack_from('<I',h,4)[0]
        self.base=struct.unpack_from('<Q',h,24)[0]
        self.f.seek(struct.unpack_from('<Q',h,32)[0] if version>=3 else 96)
        n=struct.unpack('<I',self.f.read(4))[0];self.entries={}
        for _ in range(n):
            l=struct.unpack('<I',self.f.read(4))[0]
            name=self.f.read(l).rstrip(b'\0').decode()
            off,size=struct.unpack('<QQ',self.f.read(16));self.f.read(20)
            self.entries[name]=(off+self.base,size)
    def get(self,name):
        if name not in self.entries:return None
        off,size=self.entries[name]; self.f.seek(off);return self.f.read(size)
    def close(self):self.f.close()

def source_key(s,age):
    if s=='rabbit':return 'assets/rabbit-frame-pilot-v9/'+age+'-idle.png'
    if s=='fox':return 'assets/fennec-v1/adult-idle.png'
    return 'assets/walk-v14/'+s+'/'+age+'-idle.png'

def load_sources():
    main=Pack(INSTALL/'DesktopFriends.pck')
    storage=json.loads(main.get('assets/image-storage.json'))
    sources={}; audits={}
    for s in IDS:
        other=Pack(INSTALL/'animal-packs'/('pet-'+s+'.pck')) if s!='rabbit' else None
        for age in ['adult','baby']:
            key=source_key(s,age); meta=storage.get('res://'+key)
            physical=meta['file'].removeprefix('res://') if meta else key
            payload=main.get(physical);where='DesktopFriends.pck'
            if payload is None and other:
                payload=other.get(physical);where='animal-packs/pet-'+s+'.pck'
            assert payload is not None,(s,age,physical)
            stored=Image.open(io.BytesIO(payload)).convert('RGBA')
            if meta:
                installed=Image.new('RGBA',tuple(meta['size']))
                installed.paste(stored,tuple(meta['offset']))
            else:installed=stored
            local=Image.open(ROOT/key).convert('RGBA')
            assert local.size==installed.size
            a=np.array(local);b=np.array(installed)
            visible=(a[:,:,3]>0)|(b[:,:,3]>0)
            rgba_equal=bool(np.array_equal(a,b))
            visible_equal=bool(np.array_equal(a[visible],b[visible]))
            print('SOURCE',s,age,'RGBA_EQUAL',rgba_equal,'VISIBLE_EQUAL',visible_equal,'MAX_DIFF',int(np.abs(a.astype(int)-b.astype(int)).max()),flush=True)
            (OUT/'sources').mkdir(exist_ok=True)
            installed.save(OUT/'sources'/(s+'-'+age+'.png'))
            # Decode the actual installed canvas, including transparent bytes.
            sources[s,age]=installed
            audits[s+'/'+age]=dict(source_path=key,pack=where,pack_entry=physical,
                packed_file_sha256=sha(payload),installed_rgba_sha256=sha(installed.tobytes()),
                repository_file_sha256=sha((ROOT/key).read_bytes()),
                repository_rgba_sha256=sha(local.tobytes()),rgba_equal=rgba_equal,
                visible_rgba_equal=visible_equal,transparent_only_difference=(not rgba_equal and visible_equal))
        if other:other.close()
    main.close()
    return sources,audits

def polygon_mask(points):
    im=Image.new('L',(256,256));ImageDraw.Draw(im).polygon([tuple(p) for p in points],fill=255)
    return np.array(im.filter(ImageFilter.GaussianBlur(6)),dtype=np.float32)/255

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def pulse(t,a,b):
    if not a<t<b:return 0.
    u=(t-a)/(b-a)
    return float(math.sin(math.pi*u)**4)
def params(i,cfg):
    t=i/(N-1)
    return dict(breath=pulse(t,.10,.58)*cfg['amp'],secondary=pulse(t,.58,.88),
        sway=pulse(t,.25,.74)*cfg.get('sway',0),
        blink=pulse(t,.72,.86),
        freeze=not (.10<t<.88))
def fields(cfg,source):
    alpha=np.array(source)[:,:,3]
    bottom=int(np.where(alpha>127)[0].max())
    lock_start=bottom-11
    # Entire sole-contact band, including transparent pixels, is byte-locked.
    contact=Y>=lock_start
    foot_taper=smooth((lock_start-Y)/22)
    for cx,cy,rx,ry in cfg['feet']:
        radius=np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2)
        contact|=radius<=1.
        foot_taper*=smooth((radius-1.)/.65)
    torso=polygon_mask(cfg['body'])*smooth((lock_start-Y)/(lock_start-cfg['neck']))*foot_taper
    torso[torso<.0005]=0
    partx=np.zeros_like(X);party=np.zeros_like(Y)
    masks=[]
    for kind,cx,cy,rx,ry,hx,hy,angle in cfg['parts']:
        r=np.sqrt(((X-cx)/rx)**2+((Y-cy)/ry)**2)
        mask=smooth((1.05-r)/.4)*foot_taper
        # This is a smooth rotational field, not a cut-out pasted over the body.
        dx=-(Y-hy)*angle*mask;dy=(X-hx)*angle*mask
        partx+=dx;party+=dy
        masks.append(dict(kind=kind,center=[cx,cy],radii=[rx,ry],hinge=[hx,hy],angle_max=angle))
    return torso,partx,party,contact,lock_start,masks

def interp(a,x,y):
    h,w=a.shape[:2];x=np.clip(x,0,w-1.001);y=np.clip(y,0,h-1.001)
    x0=x.astype(np.int32);y0=y.astype(np.int32);fx=(x-x0)[...,None];fy=(y-y0)[...,None]
    return ((a[y0,x0]*(1-fx)+a[y0,x0+1]*fx)*(1-fy)+(a[y0+1,x0]*(1-fx)+a[y0+1,x0+1]*fx)*fy)

def prepare_up(a):
    f=a.astype(np.float32)/255.; f[:,:,:3]*=f[:,:,3:4]
    return np.stack([np.array(Image.fromarray(f[:,:,c]).resize((512,512),Image.Resampling.BICUBIC)) for c in range(4)],axis=-1)
def warp(a,up,dx,dy,contact):
    if not np.any(dx) and not np.any(dy):return a.copy()
    hi_dx=np.array(Image.fromarray(dx).resize((512,512),Image.Resampling.BICUBIC))
    hi_dy=np.array(Image.fromarray(dy).resize((512,512),Image.Resampling.BICUBIC))
    yy,xx=np.mgrid[:512,:512].astype(np.float32)
    mapped=interp(up,xx-2*hi_dx,yy-2*hi_dy)
    low=np.stack([np.array(Image.fromarray(mapped[:,:,c].astype(np.float32)).resize((256,256),Image.Resampling.LANCZOS)) for c in range(4)],axis=-1)
    low=np.clip(low,0,1); al=low[:,:,3:4]
    rgb=np.divide(low[:,:,:3],al,out=np.zeros_like(low[:,:,:3]),where=al>1e-6)
    result=np.rint(np.clip(np.concatenate([rgb,al],axis=-1),0,1)*255).astype(np.uint8)
    identity=(np.abs(dx)+np.abs(dy))<1e-7
    result[identity|contact]=a[identity|contact]
    return result

def blink_variant(a,eyes,amount):
    """Compress existing eye pixels; fill vacated eye area from local fur samples.
    No drawn eyelid line, generated face, or different-species donor is used.
    """
    if amount<.001:return a
    result=a.copy()
    for cx,cy,rx,ry in eyes:
        # Rounded eye-local support with individually inspected centers/radii.
        l=max(0,int(cx-rx-3));r=min(256,int(cx+rx+4))
        top=max(0,int(cy-ry-3));bot=min(256,int(cy+ry+4))
        patch=a[top:bot,l:r].copy();hh,ww=patch.shape[:2]
        yy,xx=np.mgrid[top:bot,l:r].astype(np.float32)
        radius=((xx-cx)/(rx+1.8))**2+((yy-cy)/(ry+1.8))**2
        mask=smooth((1.12-radius)/.25)
        # Surrounding upper/lower skin/patch color, individually eye-local.
        bg_top=np.median(a[max(0,top-2):top+1,l:r,:3],axis=0)
        bg_bot=np.median(a[bot-1:min(256,bot+2),l:r,:3],axis=0)
        frac=np.clip((yy-top)/max(1,hh-1),0,1)[...,None]
        bg=bg_top[None]*(1-frac)+bg_bot[None]*frac
        scale=1-.83*amount
        sy=cy+(yy-cy)/scale
        src=interp(a.astype(np.float32),xx,sy)
        inside=(np.abs(sy-cy)<ry+1)
        compress=np.where(inside[:,:,None],src[:,:,:3],bg)
        mixed=patch[:,:,:3]*(1-mask[:,:,None])+compress*mask[:,:,None]
        result[top:bot,l:r,:3]=np.rint(np.clip(mixed,0,255)).astype(np.uint8)
    return result

def build_one(s,age,im,audit,blink_enabled=True):
    cfg=CONFIG[s][age]; a=np.array(im)
    torso,px,py,contact,lock_start,partmeta=fields(cfg,im)
    folder=OUT/'build'/s;folder.mkdir(parents=True,exist_ok=True)
    Image.fromarray(np.rint(torso*65535).astype(np.uint16)).save(folder/(age+'-torso-mask.png'))
    Image.fromarray((contact*255).astype(np.uint8)).save(folder/(age+'-contact-mask.png'))
    # Export exact vector fields to allow the same clothing transform later.
    np.savez_compressed(folder/(age+'-warp-fields.npz'),torso=torso,part_dx=px,part_dy=py,contact=contact)
    bank=Image.new('RGBA',(2048,2048));frames=[];entries=[]
    upbase=prepare_up(a)
    colorlo=np.stack([np.array(Image.fromarray(a[:,:,c]).filter(ImageFilter.MinFilter(9))) for c in range(3)],-1)
    colorhi=np.stack([np.array(Image.fromarray(a[:,:,c]).filter(ImageFilter.MaxFilter(9))) for c in range(3)],-1)
    for i in range(N):
        p=params(i,cfg)
        if not blink_enabled:p['blink']=0.
        dx=torso*p['sway']+px*p['secondary']
        dy=-torso*p['breath']+py*p['secondary']
        b=blink_variant(a,cfg['eyes'],p['blink'])
        up=prepare_up(b) if p['blink']>.001 else upbase
        f=warp(b,up,dx,dy,contact)
        if not blink_enabled:
            f[:,:,:3]=np.minimum(np.maximum(f[:,:,:3],colorlo),colorhi)
        f[contact]=a[contact]
        if i in (0,59) or p['freeze']:f=a.copy()
        frame=Image.fromarray(f);frames.append(frame);bank.paste(frame,(i%8*256,i//8*256))
        entries.append(dict(index=i,time_seconds=round(i*CYCLES[s]/N,6),
            torso_y_pixels=-p['breath'],torso_x_pixels=p['sway'],
            secondary_multiplier=p['secondary'],blink_amount=p['blink'],
            maximum_warp_pixels=float(np.hypot(dx,dy).max()),original_hold=bool(np.array_equal(f,a))))
    bank.save(folder/(age+'.png'),compress_level=6)
    return frames,dict(file=age+'.png',count=60,columns=8,cell_size=[256,256],
        cycle_seconds=CYCLES[s],fps=60/CYCLES[s],loop=True,
        original_hold_frames=[e['index'] for e in entries if e['original_hold']],
        source=audit,origin=[128,232],contact_lock_y=lock_start,contact_ellipses=cfg['feet'],
        mask_points=cfg['body'],head_translation_plateau_y=cfg['neck'],
        part_masks=partmeta,eyes=cfg['eyes'],
        blink_method='existing-eye vertical compression with local fur fill' if blink_enabled else 'omitted after enlarged QA',
        blink_status='omitted: visible fur-color boundary and highlight residue' if not blink_enabled else 'candidate',
        donor_status='No same-age donor approved in this pass; donor search not exhaustive',
        no_new_drawing=True,head_scale=1.,supersample=2,
        torso_mask=age+'-torso-mask.png',fields=age+'-warp-fields.npz',
        clothing_transform='dx=torso*torso_x_pixels; dy=torso*torso_y_pixels; apply before cape/vest/sweater overlay; never use ear/tail field',
        frames=entries)

def font(size):
    p=Path('C:/Windows/Fonts/arial.ttf')
    return ImageFont.truetype(str(p),size) if p.exists() else ImageFont.load_default(size=size)
def contacts(allframes,metas):
    for age in ['adult','baby']:
        canvas=Image.new('RGB',(2048,16*550+52),'white');d=ImageDraw.Draw(canvas)
        for col,name in enumerate(['ORIGINAL / FRAME 0','BREATH MAX','BLINK MAX / OMITTED','EAR / TAIL / WEIGHT MAX']):
            d.text((col*512+12,8),name,fill='#222222',font=font(18))
        for row,s in enumerate(IDS):
            frames=allframes[s,age];meta=metas[s,age]
            es=meta.get('frames',[])
            inds=[0,max(range(60),key=lambda i:abs(es[i]['torso_y_pixels'])) if es else 0,
                max(range(60),key=lambda i:es[i]['blink_amount']) if es else 49,
                max(range(60),key=lambda i:es[i]['secondary_multiplier']+abs(es[i]['torso_x_pixels'])) if es else 0]
            for col,i in enumerate(inds):
                im=frames[i].resize((512,512),Image.Resampling.NEAREST)
                x=col*512;y=52+row*550
                d.text((x+8,y),s+' / '+age+(' NO BLINK' if meta.get('blink_method','').startswith('omitted') and col==2 else '')+(' EXISTING' if s=='rabbit' and age=='adult' else ' PREVIEW ONLY' if s=='hedgehog' else '')+' / f'+str(i),fill='#222222',font=font(16))
                canvas.paste(im,(x,y+30),im)
        canvas.save(OUT/('contact_'+age+'.png'))
        # Smaller individual groups for opening at native 2x detail.
        for row in range(0,16,4):
            canvas.crop((0,52+row*550,2048,52+(row+4)*550)).save(OUT/('contact_'+age+'_'+str(row//4+1)+'.png'))

def previews(allframes,metas):
    duration=7200;step=80;timeline=list(range(0,duration,step))
    rendered=[]
    # 8 species across, two ages paired vertically, 4 rows = 32 pets.
    for t in timeline:
        canvas=Image.new('RGB',(1280,720),'#fff');d=ImageDraw.Draw(canvas)
        for j,s in enumerate(IDS):
            for k,age in enumerate(['adult','baby']):
                cycle=metas[s,age].get('cycle_seconds',4.8)
                age_time=t/1000-.4
                active=0<=age_time<cycle
                phase=age_time/cycle if active else 0.
                idx=int(phase*60)%60
                if s=='rabbit' and age=='adult':
                    phases=metas[s,age].get('phases',[])
                    if phases:idx=max(i for i,p in enumerate(phases) if p<=phase)
                im=allframes[s,age][idx].resize((144,144),Image.Resampling.LANCZOS)
                x=j%8*160;y=(j//8*2+k)*180
                d.text((x+5,y+3),s+(' *' if s=='hedgehog' else '')+' '+age,fill='#333333',font=font(12))
                canvas.paste(im,(x+8,y+23),im)
        rendered.append(canvas)
    rendered[0].save(OUT/'idle_preview.webp',save_all=True,append_images=rendered[1:],duration=step,loop=0,lossless=True,quality=100,method=4)
    # One fixed palette avoids frame-to-frame palette flicker.
    palette=rendered[0].quantize(colors=255)
    gif=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in rendered]
    gif[0].save(OUT/'idle_preview.gif',save_all=True,append_images=gif[1:],duration=step,loop=0,optimize=False,disposal=1)

def main():
    started=time.time()
    sources,audits=load_sources();write_json(OUT/'source_audit.json',audits)
    allframes={};metas={}; summary={}
    omit=json.loads((OUT/'qa_omit_blink.json').read_text()) if (OUT/'qa_omit_blink.json').exists() else []
    for s in IDS:
        stage_meta={}
        for age in ['adult','baby']:
            if s=='rabbit' and age=='adult':
                im=sources[s,age]; frames=[im.crop((i%8*256,i//8*256,i%8*256+256,i//8*256+256)) for i in range(60)]
                pack=Pack(INSTALL/'DesktopFriends.pck')
                m=json.loads(pack.get('assets/rabbit-frame-pilot-v9/manifest.json'))['stages']['adult']['sequences']['idle'];pack.close()
                allframes[s,age]=frames;metas[s,age]=dict(existing=True,cycle_seconds=4.8,phases=m.get('phases',[]));continue
            if s=='fox' and age=='baby':
                frames=allframes[s,'adult'];m=json.loads(json.dumps(metas[s,'adult']))
                m['file']='baby.png';m['source']=audits[s+'/'+age];m['shared_with']='adult'
                (OUT/'build'/s/'baby.png').write_bytes((OUT/'build'/s/'adult.png').read_bytes())
            else:frames,m=build_one(s,age,sources[s,age],audits[s+'/'+age],s+'/'+age not in omit)
            allframes[s,age]=frames;metas[s,age]=m;stage_meta[age]=m
            print('BUILT',s,age,flush=True)
            (OUT/'PROGRESS.md').write_text('# Idle v1 progress\nLast saved: '+s+'/'+age+'\nElapsed seconds: '+str(round(time.time()-started))+'\nCore banks saved incrementally. Visual review pending.\n',encoding='utf-8')
        summary[s]=dict(species=s,preview_only=True,hedgehog_install_decision='USER ONLY' if s=='hedgehog' else None,stages=stage_meta,
            omissions=['No new rabbit adult bank; existing installed motion is previewed.'] if s=='rabbit' else
            ['Adult/baby share the installed adult fennec master and identical banks.'] if s=='fox' else
            ['Tail/ear gesture not requested or not safely isolated; torso breath only.'] if not CONFIG[s]['adult']['parts'] else [])
        write_json(OUT/'build'/s/'manifest.json',summary[s])
    write_json(OUT/'manifest.json',dict(schema='idle-v1-study-1',runtime_modified=False,bank_count=31,frame_count=60,
        species=IDS,stages=summary,premultiplied_alpha=True,inverse_warp=True,preview_seconds=7.2))
    contacts(allframes,metas);print('CONTACTS SAVED',flush=True)
    previews(allframes,metas);print('PREVIEWS SAVED',round(time.time()-started),flush=True)
    (OUT/'PROGRESS.md').write_text('# Idle v1 progress\nAll 31 banks, manifests, contacts and 7.2-second GIF/lossless WebP saved.\nVisual QA and numerical verification pending.\nElapsed seconds: '+str(round(time.time()-started))+'\n',encoding='utf-8')

if __name__=='__main__': main()
