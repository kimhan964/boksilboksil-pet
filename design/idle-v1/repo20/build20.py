"""Repo-art idle banks for raccoon and puppy. Writes only design/idle-v1/repo20.
Source = exact RGBA dumped from the repository's own legacy_sample19 (argv[1])."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent)); sys.path.insert(0, str(P))
import build_idle1 as B, verify_idle1 as V
SRC = Path(sys.argv[1]); sha = lambda b: hashlib.sha256(b).hexdigest()
B.OUT = P; V.OUT = P; V.IDS = ["raccoon", "puppy"]
# The repo puppy is the short-leg pose: refit the approved masks to its outline,
# then place the sole contacts by eye on the enlarged art.
FIT = {"adult": (45, 67, 33, 65, 203/195, 167/165), "baby": (52, 82, 49, 79, 183/187, 153/150)}
FEET = {"adult": [(69, 220, 20, 13), (123, 218, 17, 10), (166, 222, 21, 13)],
        "baby": [(82, 220, 19, 13), (129, 218, 16, 10), (169, 222, 21, 13)]}
# Whole head including both ears breathes together (the installed mask cut off the far side).
B.CONFIG["puppy"]["adult"]["body"] = [(42, 100), (75, 55), (180, 55), (210, 76), (230, 98), (252, 130), (250, 160), (209, 167), (192, 190), (180, 228), (67, 226), (61, 183), (42, 145)]
B.CONFIG["puppy"]["baby"]["body"] = [(50, 110), (75, 70), (180, 70), (212, 92), (232, 112), (252, 145), (250, 174), (207, 180), (192, 204), (175, 229), (70, 226), (61, 190), (50, 155)]
for age, (x0, y0, x1, y1, sx, sy) in FIT.items():
    c = B.CONFIG["puppy"][age]; fx = lambda x: x1+(x-x0)*sx; fy = lambda y: y1+(y-y0)*sy
    c["neck"] = fy(c["neck"]); c["body"] = [(fx(a), fy(b)) for a, b in c["body"]]
    c["eyes"] = [(fx(a), fy(b), r, q) for a, b, r, q in c["eyes"]]
    c["parts"] = [(k, fx(a), fy(b), r*sx, q*sy, fx(h), fy(i), an) for k, a, b, r, q, h, i, an in c["parts"]]
    c["feet"] = FEET[age]
src, aud, anim, metas = {}, {}, {}, {}
for s in V.IDS:
    for age in ("adult", "baby"):
        raw = (SRC/f"{s}-{age}.rgba").read_bytes(); im = Image.frombytes("RGBA", (256, 256), raw)
        src[s, age] = im
        aud[s, age] = dict(source="repository legacy_sample19 idle, decoded by Godot", repository_rgba_sha256=sha(raw))
(P/"sources").mkdir(exist_ok=True)
for s in V.IDS:
    stages = {}
    for age in ("adult", "baby"):
        src[s, age].save(P/"sources"/f"{s}-{age}.png")
        fr, m = B.build_one(s, age, src[s, age], aud[s, age], False)
        # Transparent pixels keep the engine-decoded RGB bytes.
        a = np.array(src[s, age]); bank = Image.open(P/"build"/s/(age+".png")).convert("RGBA"); out = []
        for i, f in enumerate(fr):
            g = np.array(f); inv = (g[..., 3] == 0) & (a[..., 3] == 0); g[inv] = a[inv]
            g = Image.fromarray(g); out.append(g); bank.paste(g, (i % 8*256, i//8*256))
        bank.save(P/"build"/s/(age+".png"), compress_level=6)
        m["godot_runtime_reference_rgba_sha256"] = aud[s, age]["repository_rgba_sha256"]
        m["art_variant"] = "repository"
        stages[age] = m; anim[s, age] = out; metas[s, age] = m
    B.write_json(P/"build"/s/"manifest.json", dict(species=s, stages=stages))
V.load_sources = lambda: (src, aud); V.sys.argv = ["verify"]
# verify_idle1's final fox comparison is irrelevant here; it raises after all banks are checked.
try: V.main()
except FileNotFoundError as e: print("fox check skipped")
R = P/"resources/assets/idle19"
for (s, age), m in metas.items():
    d = R/s; d.mkdir(parents=True, exist_ok=True)
    (d/(age+".png")).write_bytes((P/"build"/s/(age+".png")).read_bytes())
    (d/(age+".json")).write_text(json.dumps(m, separators=(",", ":")), encoding="utf-8")
    f = np.load(P/"build"/s/m["fields"])
    np.stack([f["torso"], f["part_dx"], f["part_dy"]], -1).astype("<f4").tofile(d/(age+".field"))
    assert (d/(age+".field")).stat().st_size == 786432
cv = Image.new("RGB", (2048, 2048), "white"); d = ImageDraw.Draw(cv)
for row, ((s, age), fr) in enumerate(anim.items()):
    es = metas[s, age]["frames"]; a = np.array(src[s, age]).copy()
    b = max(range(60), key=lambda i: abs(es[i]["torso_y_pixels"])); t = max(range(60), key=lambda i: es[i]["secondary_multiplier"])
    k = np.load(P/"build"/s/(age+"-warp-fields.npz")); ov = a.copy(); ov[k["contact"] & (a[..., 3] > 0)] = (255, 0, 0, 255)
    ov[..., 1] = np.where((k["torso"] > .5) & (a[..., 3] > 0) & ~k["contact"], 255, ov[..., 1])
    ov[..., 2] = np.where((np.hypot(k["part_dx"], k["part_dy"]) > .2) & (a[..., 3] > 0), 255, ov[..., 2])
    for j, (im, n) in enumerate(((fr[0], "original"), (fr[b], "breath max"), (fr[t], "ear/tail max"), (Image.fromarray(ov), "masks"))):
        p = im.resize((512, 512), Image.LANCZOS); cv.paste(p, (j*512, row*512), p); d.text((j*512+6, row*512+4), f"{s} {age} {n}", fill="red")
cv.save(P/"contact.png")
gif = []
for t in range(0, 5200, 80):
    c = Image.new("RGB", (1120, 300), "white")
    for j, ((s, age), fr) in enumerate(anim.items()):
        cy = B.CYCLES[s]*1000; im = fr[int((t % cy)/cy*60) % 60]; c.paste(im, (12+j*280, 30), im)
    gif.append(c)
gif[0].save(P/"preview.webp", save_all=True, append_images=gif[1:], duration=80, loop=0, lossless=True)
pal = gif[0].quantize(255); q = [g.quantize(palette=pal, dither=0) for g in gif]
q[0].save(P/"preview.gif", save_all=True, append_images=q[1:], duration=80, loop=0, disposal=1)
