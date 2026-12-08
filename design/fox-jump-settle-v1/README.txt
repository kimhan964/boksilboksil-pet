FOX ADULT JUMP SETTLE - IMAGE MODEL INPUTS AND CANDIDATE BAKER

ref_pair.jpg: LEFT=original14, RIGHT=idle; native registered endpoint PNGs are included unchanged.
1024x512 RGB, magenta matte, shared feet line y452. JPEG quality65,28119 bytes.
To preserve >=60px margins, figures are363px/376px tall rather than420px; a420px figure cannot fit512px with60px top/bottom margins.

POSE DIFFERENCE (screen coordinates):
Left: more frontal/symmetric face, lower head, upright ears, compact torso and closer-set hind paws; tail tucked closer on screen-left.
Right: head higher with a slight screen-right turn/tilt, ears more upright/asymmetric, broader taller torso, hind paws farther apart, tail fuller/farther screen-left.
Keep both hind paws on the ground, the red bow, cream muzzle/chest/tail-tip, and dark line weight. Forepaws stay hanging naturally; no extra paws.
Key A should bridge torso/stance and head height; key B should already nearly match the right-hand idle pose and tail spread.

USAGE (run from this directory; absolute input paths also work):
python build_settle.py key_A.png --out candidate_one
python build_settle.py key_A.png key_B.png --out candidate_two
Actual Python available here: C:/Users/rlagk/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe

Inputs: one pose per image,1024x1024 or1024x512, magenta background. A then B are temporal order.
The widest near-all-magenta column gap is rotated to the border using horizontal np.roll before keying.
--crop-a X Y W H and --crop-b X Y W H optionally isolate a pose from a multi-panel output.
--eyes-a X1 Y1 X2 Y2 / --eyes-b ... override eye detection; coordinates refer to saved key_N_unwrapped.png AFTER crop and unwrap.
Eye separation determines uniform scale, eye midpoint anchors x, and the existing opaque foot row anchors y.
Scale/eye height/clipping checks refuse malformed registration; do not change the reference endpoints to make an output fit.

One key uses phases[0,2,4]; two use[0,1,3,4]. Existing RIFE interpolate() + magenta key_flow produce phases1..4.
Four cels cover the existing first120ms recovery slot; the final cel is byte-identical idle and supports the following120ms idle hold.
Outputs under the requested new subdirectory: adult-jump-settle-candidate.png (1024x256 RGBA),contact_sheet.png,candidate.json,individual cels,registered/unwrapped/keyed inputs,RIFE working files.
Writing outside this design directory or over an occupied output directory is refused. No installed files,manifest switches,game assets or saves are changed.
Exit0 means heuristic score passes; exit2 means a candidate was written but ghost/clipping scores reject it. Both require visual review; scores are not a guarantee against ghosting.
Metrics match the previous bake: alpha.05-.9 inside a5x5-eroded foreground, eye-like dark components and outline components versus endpoint baselines.

VALIDATION:
Both one-key wide-input and two-key square/horizontally-wrapped-input paths executed local RIFE successfully.
Synthetic inputs reused the existing endpoints; generated interpolation was correctly flagged for ghost pixels (144 and158), not approved as new art.
Final cel RGBA exactly equals idle in both runs. These validation atlases are test fixtures, not proposed game assets.
