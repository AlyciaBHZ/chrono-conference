"""Render frames of one act.
blender -b --factory-startup --python render.py -- --act 1 [--range t0:t1[:every]] [--times 1.0,2.5] [--pct 100] [--samples 32] [--vert] --out DIR
--vert renders the 9:16 cut: 1080x1920 through the same act cameras, framed by ../vertical.py.
Frames are written as DIR/<global frame>.png (frame = round(t * 24)); existing frames are skipped unless --force."""
import bpy, sys, os, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import timeline as TL

a = sys.argv[sys.argv.index("--") + 1:]
opt = {}
i = 0
while i < len(a):
    k = a[i].lstrip("-")
    if k in ("force", "vert"): opt[k] = True; i += 1
    else: opt[k] = a[i + 1]; i += 2
act = int(opt["act"]); pct = int(opt.get("pct", 100)); samples = int(opt.get("samples", 32)); out = opt["out"]
os.makedirs(out, exist_ok=True)
seg = [s for s in TL.SEGMENTS if s[0] == act][0]
if "times" in opt:
    frames = [round(float(x) * TL.FPS) for x in opt["times"].split(",")]
else:
    r = opt.get("range", f"{seg[1]}:{seg[2]}").split(":")
    every = int(r[2]) if len(r) > 2 else 1
    frames = list(TL.frames(float(r[0]), float(r[1])))[::every]
mod = {1: "desk", 5: "desk", 2: "tree", 3: "line", 4: "gate", 6: "seal"}[act]
M = importlib.import_module(mod)
update = M.build(act, pct=pct, samples=samples)
if opt.get("vert"):
    import vertical as V
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = V.W, V.H
    cam = sc.camera; act_update = update

    def update(t):
        act_update(t)
        sh, sx, sy = V.camera(t, cam.data.sensor_width)
        cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = sh; cam.data.shift_x = sx; cam.data.shift_y = sy
t_all = time.time()
for f in frames:
    path = os.path.join(out, f"{f:05d}.png")
    if os.path.exists(path) and not opt.get("force"):
        continue
    t = f / TL.FPS
    update(t)
    bpy.context.scene.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} t={t:.3f} {time.time() - t0:.1f}s", flush=True)
print(f"DONE act {act}: {len(frames)} frames in {time.time() - t_all:.0f}s", flush=True)
