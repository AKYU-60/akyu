"""Monte le film : etalonnage, titres, sous-titres, son -> mp4. Apres "--" : dossier du film, largeur des images, fichier de sortie"""
import bpy, sys, os, json, glob, shutil, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); film, w0, sortie = sys.argv[sys.argv.index("--") + 1:][:3]
D = os.path.join(HERE, film); src = os.path.join(D, "img" + w0); tmp = os.path.join(D, "montage"); os.makedirs(tmp, exist_ok=True); W, H = 1080, 1920
if os.name == "nt": import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # pas de veille tant que ce programme tourne
ov = json.load(open(os.path.join(D, "ov.json"))); meta = json.load(open(os.path.join(D, "meta.json"))); base = json.load(open(os.path.join(D, "scenes.json"))); N = len(ov)
have = sorted(int(os.path.basename(p)[:5]) for p in glob.glob(os.path.join(src, "*.jpg")))
if not have or have[0] > 1: raise SystemExit("images manquantes")
def lit(p):
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"
    if tuple(im.size) != (W, H): im.scale(W, H)
    a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(H, W, 4)
yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - W / 2, yy - H * .53); vig = (1 - .42 * np.clip((r - H * .3) / (H * .38), 0, 1))[..., None].astype(np.float32)
SEP = np.array([[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]], np.float32); LUM = np.array([.2126, .7152, .0722], np.float32)
cur = None; cache = {}; k = 0; gx = lambda a: a
for f in range(N):
    while k + 1 < len(have) and have[k + 1] <= f: k += 1
    out = os.path.join(tmp, f"{f:05d}.jpg")
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(os.path.join(src, f"{have[k]:05d}.jpg")): continue
    t = f / 24; si = next((i for i, s in enumerate(base) if t < s[1]), len(base) - 1)
    if cur != have[k]:
        a = lit(os.path.join(src, f"{have[k]:05d}.jpg"))[..., :3]; cur = have[k]
        q = a[::8, ::8]; q = np.clip(q - .72, 0, 1)                                   # leger halo autour des lumieres
        for ax in (0, 1):
            for _ in range(3): q = sum(np.roll(q, s, ax) for s in range(-5, 6)) / 11
        ix = np.clip(np.arange(W) / 8 - .4, 0, q.shape[1] - 1.001); iy = np.clip(np.arange(H) / 8 - .4, 0, q.shape[0] - 1.001); x0 = ix.astype(int); y0 = iy.astype(int); fx = (ix - x0)[None, :, None]; fy = (iy - y0)[:, None, None]
        b = (q[y0][:, x0] * (1 - fx) + q[y0][:, x0 + 1] * fx) * (1 - fy) + (q[y0 + 1][:, x0] * (1 - fx) + q[y0 + 1][:, x0 + 1] * fx) * fy
        a = a + b.astype(np.float32) * .55; l = (a @ LUM)[..., None]; img0 = np.clip(l + (a - l) * 1.10, 0, 1)
    a = img0
    if si in meta["sepia"]:
        a = a * .2 + (a @ SEP.T) * .8; m = 34; b = np.array([.96, .925, .847], np.float32); a = a.copy(); a[:m] = a[-m:] = b; a[:, :m] = a[:, -m:] = b
    if t > meta["gris"]: a = np.repeat((a @ LUM)[..., None], 3, 2) * .72
    a = a * vig if si not in meta["sepia"] else a
    for s, _ in base[1:]:
        if 0 <= t - s < .12: a = a + (1 - a) * .5 * (1 - (t - s) / .12)
    h = ov[f]
    if h not in cache: cache = {h: lit(os.path.join(D, "ov", h + ".png"))}
    o = cache[h]; a = a * (1 - o[..., 3:]) + o[..., :3] * (o[..., 3:] if meta.get("droit", 1) else 1)
    im = bpy.data.images.new("o", W, H); im.colorspace_settings.name = "Non-Color"; z = np.ones((H, W, 4), np.float32); z[..., :3] = np.clip(a, 0, 1); im.pixels.foreach_set(z.ravel()); im.filepath_raw = out; im.file_format = "JPEG"; im.save(quality=94); bpy.data.images.remove(im)
if "--images" in sys.argv: raise SystemExit
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.sequence_editor_create(); q = S.sequence_editor; st = q.strips
v = st.new_image("i", os.path.join(tmp, "00000.jpg"), 1, 1); [v.elements.append(f"{f:05d}.jpg") for f in range(1, N)]; v.frame_final_duration = N; st.new_sound("s", os.path.join(D, "son.flac"), 2, 1)
S.frame_start = 1; S.frame_end = N; R = S.render; R.fps = 24; R.resolution_x, R.resolution_y = W, H; R.use_sequencer = True; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
if hasattr(R.image_settings, "media_type"): R.image_settings.media_type = "VIDEO"
R.image_settings.file_format = "FFMPEG"; F = R.ffmpeg; F.format = "MPEG4"; F.codec = "H264"; F.constant_rate_factor = "HIGH"; F.ffmpeg_preset = "GOOD"; F.audio_codec = "AAC"; F.audio_bitrate = 256; F.audio_mixrate = 44100; R.filepath = os.path.join(HERE, sortie); R.use_file_extension = False
bpy.ops.render.render(animation=True)
with open(os.path.join(HERE, "journal.txt"), "a") as j: j.write(f"MONTAGE FINI {sortie} {len(have)} images\n")
