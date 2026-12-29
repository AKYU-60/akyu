"""Rend les images du film. Apres "--" : dossier du film, largeur hauteur echantillons images (ex. 0-1304:2 ou 10,50,90)
Les images deja calculees sont gardees : on peut arreter et relancer."""
import bpy, sys, os, json, gzip, time, base64, traceback
import numpy as np
if os.name == "nt": import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # pas de veille tant que ce programme tourne
from math import *
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
out, W, H, SPP, spec = sys.argv[sys.argv.index("--") + 1:][:5]
W, H, SPP = int(W), int(H), int(SPP); FILM = os.path.join(HERE, out); out = os.path.join(FILM, "img%d" % W)
D_ = json.load(gzip.open(os.path.join(FILM, "data.json.gz"), "rt")); FR = D_["frames"]; BASE = D_["base"]
# materiaux, spheres, tubes, poils : memes outils que la scene du bebe
helpers = open(os.path.join(HERE, "scene_bebe.py"), encoding="utf-8").read(); helpers = helpers[helpers.index("rng="):helpers.index("def head(")]
CV = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CI = CV.inverted()
def m3(a): return Matrix([[a[c * 4 + r] for c in range(4)] for r in range(4)])
def conv(a): return CV @ m3(a) @ CI
def log(s):
    print(s, flush=True)
    with open(os.path.join(HERE, "journal.txt"), "a", encoding="utf-8") as f: f.write(s + "\n")
def carte():
    p = bpy.context.preferences.addons["cycles"].preferences
    for k in ("OPTIX", "CUDA"):
        try: p.compute_device_type = k
        except TypeError: continue
        p.refresh_devices()
        if any(d.type == k for d in p.devices):
            for d in p.devices: d.use = d.type == k
            return "GPU"
    return "CPU"
SKIN = dict(bri=(.72, .016, .026), pfi=(.60, .010, .018), fra=(.72, .016, .026), fra2=(.72, .016, .026), you=(.72, .016, .026), fio=(.60, .010, .018), mam=(.42, .022, .035))
KIWI = {"kiw", "kiS", "kid", "bb", "pap", "pki"}; FEM = {"fra", "fra2", "you", "mam", "bri", "cle", "cl2"}
GENRE = {**{w: 1 for w in KIWI}, "mai": 2, "bbj": 2, "cit": 2, "cle": 3, "cl2": 3, "avo": 4, "avr": 4}   # 0 fraise, 1 kiwi, 2 citron, 3 clementine, 4 avocat
YS = (1.14, 1, 1.08, .96, 1.2)
def width(y, k): return (.9 + .2 * y - .1 * y * y, 1 + .02 * y, 1 - .06 * y * y, 1.03 + 0 * y, .92 - .22 * y - .04 * y * y)[int(k)]
def warp(d, k, R): w = width(d[..., 1], k) * R; return np.stack([d[..., 0] * w, d[..., 1] * R * YS[int(k)], d[..., 2] * w], -1)
def surf(x, y, k, R): yy = y / YS[int(k)] / R; w = width(yy, k) * R; return np.array([x, y, sqrt(max(0, 1 - yy * yy - (x / w) ** 2)) * w])
FORMES = dict(width=width, warp=warp, surf=surf)
def bosses(m, ech, force, tache=None):
    """Peau d'agrume : pores en relief et legeres variations de couleur."""
    N = m.node_tree.nodes; L = m.node_tree.links; p = next(x for x in N if x.type == "BSDF_PRINCIPLED"); c = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = ech; b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = force; b.inputs["Distance"].default_value = .012
    L.new(c.outputs["Object"], v.inputs["Vector"]); L.new(v.outputs["Distance"], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    if tache:
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 3.5; t.inputs["Detail"].default_value = 6; q = N.new("ShaderNodeValToRGB"); q.color_ramp.elements[0].position = .35; q.color_ramp.elements[1].position = .7; q.color_ramp.elements[0].color = (*tache[0], 1); q.color_ramp.elements[1].color = (*tache[1], 1); L.new(c.outputs["Object"], t.inputs["Vector"]); L.new(t.outputs[0], q.inputs[0]); L.new(q.outputs[0], p.inputs["Base Color"])
IRIS = dict(bri=(.03, .20, .07), cle=(.03, .14, .38), cl2=(.03, .14, .38), pki=(.05, .26, .03), fra=(.03, .20, .07), fra2=(.03, .20, .07), kiw=(.05, .26, .03), kiS=(.05, .26, .03))
R = .7

def merged(parts, m, par, name):
    v = []; f = []
    for V, F in parts:
        k = len(v); v.extend(V); f.extend([tuple(i + k for i in q) for q in F])
    return obj(name, v, f, m, par)

class Head:
    def __init__(s, who):
        s.k = k = GENRE.get(who, 0); s.fem = fem = who in FEM; s.who = who
        s.e = e = bpy.data.objects.new("tete_" + who, None); C.objects.link(e); s.all = []
        n0 = set(bpy.data.objects)
        if k == 2: sk = mat("citron", (.86, .55, .02), .34, .3, (1, .6, .1), coat=.35); bosses(sk, 34, .35, ((.80, .44, .012), (.93, .66, .04)))
        elif k == 3: sk = mat("clementine", (.90, .24, .01), .34, .3, (1, .4, .08), coat=.4); bosses(sk, 40, .4, ((.84, .18, .006), (.95, .30, .015)))
        elif k == 4: sk = mat("avocat", (.07, .15, .02), .42, .1, (.4, 1, .1), coat=.3); bosses(sk, 17, .75, ((.035, .085, .012), (.12, .22, .03)))
        elif k:
            sk = mat("kiwi", (.20, .095, .032), .75, .15, (1, .5, .2), bump=(40, .4))
        else:
            c = SKIN[who]; sk = mat("fraise", c, .27, .35, (1, .12, .06), coat=.55)
            N = sk.node_tree.nodes; L = sk.node_tree.links; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); rp = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange")
            mr.inputs["From Min"].default_value = -.8; mr.inputs["From Max"].default_value = .85
            L.new(tc.outputs["Object"], sx.inputs[0]); L.new(sx.outputs["Z"], mr.inputs[0]); L.new(mr.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], next(x for x in N if x.type == "BSDF_PRINCIPLED").inputs["Base Color"])
            el = rp.color_ramp.elements; el[0].color = (*[x * .8 for x in c], 1); el[1].color = (min(1, c[0] * 1.3), c[1] + .13, c[2] + .05, 1); q = el.new(.72); q.color = (*c, 1)
        s.sk = sk
        # crane, avec creux autour des graines
        n = 190; D = fib(n); P = warp(D, k, R); x, y = P[:, 0] / R, P[:, 1] / R; face = (D[:, 2] > 0) & (((x / .70) ** 2 + ((y - .16) / .40) ** 2 < 1) | ((x / .42) ** 2 + ((y + .46) / .27) ** 2 < 1))
        V, F = sphere(300, 210); v = warp(V, k, R)
        if not k:
            keep = ~face & (D[:, 1] < .86); d = np.full(len(v), 9.)
            for q in P[keep]: d = np.minimum(d, ((v - q) ** 2).sum(1))
            v = v - V * (.022 * R * np.exp(-d / (.047 * R) ** 2))[:, None]; parts = []
            for p, dd in zip(P[keep], D[keep]):
                dv = Vector(dd); dn = (Vector((0, -1, 0)) - dv * dv.dot(Vector((0, -1, 0)))).normalized(); sd = dv.cross(dn); ro = np.array(Matrix((sd, dn, dv)).transposed())
                parts.append(([B(q) for q in (LV * np.array((.021, .036, .016)) * R) @ ro.T + p - dd * .012 * R], LF))
            merged(parts, mat("graine", (.85, .55, .12), .3, .2, coat=.5), e, "graines")
        else: v = v * (1 + .006 * np.sin(V[:, 0:1] * 9 + 1) * np.sin(V[:, 1:2] * 7))
        s.h = obj("crane", [B(p) for p in v], F, sk, e); s.h.data.materials.append(cav)
        # bouche
        dark = lash if not fem else mat("levres", (.62, .05, .14) if who != "mam" else (.40, .03, .07), .28, .3, coat=.6)
        s.zc = surf(0, -.46 * R, k, R)[2]
        U = lambda nm, m: ell2(nm, m, e)
        s.cut = U("trou", cav); s.cut.hide_render = True
        s.mo = s.h.modifiers.new("b", "BOOLEAN"); s.mo.object = s.cut; s.mo.operation = "DIFFERENCE"; s.mo.solver = "EXACT"; s.mo.material_mode = "TRANSFER"
        s.ton = U("langue", tong); s.tee = U("dents", teeth)
        s.ring = tube([(0, 0, 0)] * 41, [.026 * R] * 41, dark if fem else sk, e); s.line = tube([(0, 0, 0)] * 13, [(.012 + .012 * (1 - u * u)) * R * (1.7 if fem else 1) for u in np.linspace(-1, 1, 13)], dark, e)
        # yeux
        irm = iris(IRIS.get(who, (.17, .08, .025))); s.eyes = []
        bw = .5 if fem else 1; bm = mat("sourcil", (.75, .73, .74), .8) if who == "mam" else mat("sourcil", (.05, .022, .01), .8) if k == 1 else lash
        half = [i for i, q in enumerate(SV) if q[1] >= -.02]; ix = {a: b for b, a in enumerate(half)}; hf = [tuple(ix[a] for a in q) for q in SF if all(a in ix for a in q)]
        for sg in (-1, 1):
            E = dict(s=sg, w=U("oeil", white), d=[(U("iris", irm), .70, .80), (U("pupille", black), .46, .93), (U("reflet", shine), .14, 1.03), (U("reflet2", shine), .06, 1.03)])
            lid = obj("paupiere", [B(q) for q in SV[half]], hf, sk, e); sm = lid.modifiers.new("s", "SOLIDIFY"); sm.thickness = .05; sm.offset = 1; E["lid"] = lid
            if fem:
                ps = []
                for i in range(5):
                    a = (-.10 if sg > 0 else pi + .10) + sg * i * .30; d0 = np.array((cos(a), .06, sin(a))); d0 /= np.linalg.norm(d0); up_ = np.array((cos(a) * .9, .55, sin(a) * .9 + .3)); up_ /= np.linalg.norm(up_)
                    for t in np.linspace(0, 1, 9): ps.append(([B(q) for q in LV * .042 * (1 - .8 * t) + d0 * 1.03 + d0 * .30 * t + (up_ - d0) * .30 * t * t], LF))
                E["cil"] = merged(ps, lash, e, "cils")
            E["b"] = tube([(0, 0, 0)] * 7, [q * R * bw for q in (.018, .042, .055, .058, .052, .036, .014)], bm, e); s.eyes.append(E)
        # feuilles ou poils
        if not k:
            leaf = mat("feuille", (.09, .30, .035), .42, .3, (.4, 1, .1), coat=.2, bump=(18, .35))
            s.lf = lf = bpy.data.objects.new("feuillage", None); C.objects.link(lf); lf.parent = e
            for i in range(11):
                a = 2 * pi * i / 11 + rng.normal() * .08; Ln = .70 + rng.random() * .22; v = []; f = []; nu, nv = 22, 9
                for u in np.linspace(0, 1, nu):
                    for w in np.linspace(-1, 1, nv):
                        th = .04 + u * Ln; wd = .215 * (sin(pi * min(1, u ** .62)) ** .8 if u < 1 else 0) * (1 - u * .25) + .02 * (1 - u); ph = a + w * wd / max(.16, sin(th)); q = warp(np.array([sin(th) * cos(ph), cos(th), sin(th) * sin(ph)]), False, R)
                        v.append(q * (1 + (.035 + .02 * (i % 2) + .05 * abs(w) * u + .19 * max(0, u - .55) ** 1.4 * (1 + .6 * sin(i * 2.1))) / R))
                for x_ in range(nu - 1):
                    for y_ in range(nv - 1): f.append((x_ * nv + y_, x_ * nv + y_ + 1, (x_ + 1) * nv + y_ + 1, (x_ + 1) * nv + y_))
                o = obj("feuille", [B(p) for p in v], f, leaf, lf); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .012; o.modifiers.new("ss", "SUBSURF").render_levels = 1
            if who != "mam": tube([(0, R * 1.1, 0), (.01, R * 1.24, 0), (.05, R * 1.36, .01), (.11, R * 1.45, .02)], [.055, .042, .038, .046], leaf, e)
        elif k > 1:
            top = YS[k] * R; ve = mat("feuille", (.07, .27, .03), .4, .3, (.4, 1, .1), coat=.25, bump=(18, .35)); s.lf = lf = bpy.data.objects.new("feuillage", None); C.objects.link(lf); lf.parent = e
            if k == 2: ell((0, top - .01, 0), (.17, .12, .17), sk, e); ell((0, -top + .02, 0), (.15, .10, .15), sk, e)
            tube([(0, top - .06, 0), (.01, top + .10, 0), (.04, top + .19, .01)], [.05, .036, .04], mat("tige", (.12, .10, .03), .6), e)
            if k in (2, 3) and who != "cit":
                for g_, ln in ((-1, .42), (1, .50)):
                    v = []; f = []
                    for a_ in np.linspace(0, 1, 16):
                        for b_ in np.linspace(-1, 1, 7): wd = .13 * sin(pi * a_ ** .8) if 0 < a_ < 1 else 0; v.append((g_ * a_ * ln, top + .07 + .20 * sin(a_ * 2.4) - .12 * a_ * a_ - .03 * (1 - b_ * b_), b_ * wd + .05 * a_))
                    for a_ in range(15):
                        for b_ in range(6): f.append((a_ * 7 + b_, a_ * 7 + b_ + 1, (a_ + 1) * 7 + b_ + 1, (a_ + 1) * 7 + b_))
                    o = obj("feuille", [B(p) for p in v], f, ve, lf); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .012; o.modifiers.new("ss", "SUBSURF").render_levels = 1
        else:
            hm = hairmat("poils", (.16, .075, .025), (.52, .30, .12)) if who != "pap" else hairmat("poils", (.13, .065, .025), (.40, .24, .11))
            D = fib(34000); D = D + rng.normal(size=D.shape) * .01; D /= np.linalg.norm(D, axis=1)[:, None]; P = warp(D, True, R); x, y = P[:, 0] / R, P[:, 1] / R; fr_ = D[:, 2] > 0
            eb = np.minimum(((x - .31) / .36) ** 2 + ((y - .17) / .41) ** 2, ((x + .31) / .36) ** 2 + ((y - .17) / .41) ** 2); mb = (x / .30) ** 2 + ((y + .45) / .15) ** 2
            ok = ~(fr_ & ((eb < 1) | (mb < 1))); near = np.where(fr_, np.clip((np.minimum(eb, mb) - 1) / 1.4, 0, 1), 1)
            if who in ("kiw", "pki"): ok &= ~((y > .42) & (y < .72))
            if who == "pap": ok &= ~(y > .62)
            D, P, near = D[ok], P[ok], near[ok]
            hairs("fuzz", P * .995, D + rng.normal(size=D.shape) * .28, (.030 + .050 * near) * (.7 + .6 * rng.random(len(P))), .0024, hm, e)
            if who in ("kid", "kiS", "bb"):
                tf = np.array([[rng.normal() * .05, 1, rng.normal() * .05] for _ in range(420)]); tf /= np.linalg.norm(tf, axis=1)[:, None]; hairs("tuft", warp(tf, True, R), tf * np.array([5, 1, 5]) + rng.normal(size=tf.shape) * .12, .09 + .06 * rng.random(420), .003, hm, e, .5)
        s.all = [o for o in bpy.data.objects if o not in n0 and o is not s.cut]
    def show(s, on):
        for o in s.all: o.hide_render = not on
    def pose(s, a, t):
        s.show(True); k = s.k; e = s.e; q = a["op"] if a["op"] > .1 else 0; w_ = .012 * sin(t * 9.5 + len(s.who)) * (q > 0); e.matrix_world = conv(a["m"]) @ Matrix.Diagonal((1 - .022 * q - w_, 1 - .022 * q - w_, 1 + .045 * q + w_, 1)); P = lambda o, p, r, rot=None: setattr(o, "matrix_basis", CV @ Matrix.Translation(Vector(p)) @ ((rot.to_4x4()) if rot else Matrix()) @ Matrix.Diagonal((*r, 1)) @ CI)
        if k != 1: z = 1 + .035 * sin(t * 5.1 + 1) + .05 * q * sin(t * 19); s.lf.scale = (1 + (1 - z) * .4, 1 + (1 - z) * .4, z); s.lf.rotation_euler = (.03 * sin(t * 3.7), .03 * sin(t * 4.3), 0); s.lf.location = (0, 0, .69 * (1 - z) )
        def pts(o, Q):
            for q, p in zip(o.data.splines[0].points, Q): q.co = (*B(p), 1)
        op = a["op"]; w = (.215 + .04 * abs(a["smile"]) - .02 * op); o = .05 + .19 * op; open_ = op > .1
        s.mo.show_render = s.mo.show_viewport = open_
        for q in (s.ton, s.tee, s.ring): q.hide_render = not open_
        s.line.hide_render = open_
        if open_:
            P(s.cut, (0, -.46 * R, s.zc - .02 * R), (w * R, o * R, .26 * R)); P(s.ton, (0, -.46 * R - o * R * .72, s.zc - .13 * R), (w * R * .72, o * R * .5, .16 * R)); P(s.tee, (0, -.46 * R + o * R * .92, s.zc - .10 * R), (w * R * .70, o * R * .30, .10 * R))
            pts(s.ring, [surf(cos(t) * w * R, -.46 * R + sin(t) * o * R, k, R) + np.array([0, 0, -.006 * R]) for t in np.linspace(0, 2 * pi, 41)])
        else: pts(s.line, [surf((u * w + a["smirk"] * .04) * R, (-.45 + (u * u - .4) * .13 * a["smile"] + a["smirk"] * u * .06) * R, k, R) + np.array([0, 0, .008 * R]) for u in np.linspace(-1, 1, 13)])
        bl = sin(a["bt"] / .16 * pi) if a["bt"] < .16 else 0; lid = (a["lid"] - .35) * (1 - bl) + 1.5 * bl
        for E in s.eyes:
            g = E["s"]; p = surf(g * .31 * R, .17 * R, k, R); p[2] -= .10 * R; ey = 1 + (a["eye"] - 1) * .55; r = np.array([.265, .315, .23]) * R * ey; P(E["w"], p, r)
            dr = Vector((a["lx"] - g * .03, a["ly"], 1)).normalized(); rot = Vector((0, 0, 1)).rotation_difference(dr).to_matrix(); rn = np.array(rot)
            for j, (ob, rr, z) in enumerate(E["d"]): P(ob, p + rn @ np.array([(0, 0, z), (0, 0, z), (.19, .24, z - .05), (-.2, -.2, z - .06)][j]) * r, (r[0] * rr, r[1] * rr * .92, r[2] * .13), rot)
            L_ = CV @ Matrix.Translation(Vector(p)) @ Matrix.Diagonal((*(r * 1.075), 1)) @ Matrix.Rotation(lid, 4, "X") @ CI; E["lid"].matrix_basis = L_
            if "cil" in E: E["cil"].matrix_basis = L_
            Q = []
            for u in np.linspace(-1, 1, 7): q = surf((g * .33 + u * .17) * R, (.60 + a["raise"] * .10 + (a["eye"] - 1) * .3 + .05 * (1 - u * u) + a["brow"] * u * g * .11) * R, k, R); q[2] += .035 * R; Q.append(q)
            pts(E["b"], Q)

def ell2(n, m, par): return obj(n, [B(p) for p in SV], SF, m, par)
HANDS = {}; DEC = set()
def handmesh(fist, sg):
    if (fist, sg) not in HANDS:
        v = []; f = []
        def blob(a, b, r1, r2, n=10):
            for t in np.linspace(0, 1, n): c = np.array(a) * (1 - t) + np.array(b) * t; k = len(v); v.extend([tuple(x) for x in LV * (r1 * (1 - t) + r2 * t) + c]); f.extend([tuple(i + k for i in q) for q in LF])
        blob((0, -.03, 0), (0, .09, 0), .066, .082)
        for j in range(4):
            x = (j - 1.5) * .046; l = (.10, .125, .12, .09)[j if sg > 0 else 3 - j]
            if fist: blob((x, .13, .01), (x, .15, .07), .034, .033); blob((x, .15, .07), (x * .95, .09, .105), .033, .03)
            else: blob((x, .12, 0), (x * 1.25, .12 + l * .6, .012), .033, .031); blob((x * 1.25, .12 + l * .6, .012), (x * 1.3, .12 + l, .045), .031, .027)
        blob((-sg * .05, .03, .02), (-sg * .115, .09, .05), .036, .032); blob((-sg * .115, .09, .05), (-sg * (.06 if fist else .12), .135, .09 if fist else .07), .032, .028)
        me = bpy.data.meshes.new("main"); me.from_pydata([B(p) for p in v], [], f); HANDS[fist, sg] = me
    return HANDS[fist, sg]

def material(i):
    if i not in MATS:
        a = BASE["mats"][i]; c = a["c"]
        if "map" in a:
            m = bpy.data.materials.new("neon"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); im = bpy.data.images.new("t", 512, 256); p = os.path.join(bpy.app.tempdir, f"t{i}.png"); open(p, "wb").write(base64.b64decode(a["map"].split(",")[1])); im = bpy.data.images.load(p)
            t = N.new("ShaderNodeTexImage"); t.image = im; em = N.new("ShaderNodeEmission"); em.inputs[1].default_value = 2.4; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); o = N.new("ShaderNodeOutputMaterial")
            L.new(t.outputs[0], em.inputs[0]); L.new(t.outputs[1], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        elif "e" in a: m = mat("lueur", tuple(a["e"][:3]), .3, emit=a["e"][3] * 1.3)
        else:
            cloth = a["r"] >= .85 and not a["m"]
            m = mat("m", tuple(c), a["r"], sheen=.35 if cloth else 0, metal=a["m"], bump=(90, .5) if cloth else None, coat=.25 if a["r"] < .6 and not a["m"] else 0)
        MATS[i] = m
    return MATS[i]
def eau():
    m = mat("larme", (.62, .85, 1), .02, trans=.72, coat=1, emit=.10); next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["IOR"].default_value = 1.33; return m
def parquet():
    m = mat("parquet", (.3, .13, .06), .32, coat=.3); N = m.node_tree.nodes; L = m.node_tree.links; t = N.new("ShaderNodeTexBrick"); c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], t.inputs["Vector"])
    for k_, v in dict(Color1=(.33, .15, .065, 1), Color2=(.22, .09, .038, 1), Mortar=(.05, .02, .01, 1), Scale=1.0).items(): t.inputs[k_].default_value = v
    t.inputs["Brick Width"].default_value = 2.2; t.inputs["Row Height"].default_value = .28; t.inputs["Mortar Size"].default_value = .006; L.new(t.outputs[0], next(x for x in N if x.type == "BSDF_PRINCIPLED").inputs["Base Color"]); return m
def bitume():
    m = mat("bitume", (.015, .018, .028), .12, coat=.6); N = m.node_tree.nodes; L = m.node_tree.links; t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.3; t.inputs["Detail"].default_value = 8; r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .4; r.inputs["From Max"].default_value = .62; r.inputs["To Min"].default_value = .03; r.inputs["To Max"].default_value = .42
    c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], t.inputs["Vector"]); L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], next(x for x in N if x.type == "BSDF_PRINCIPLED").inputs["Roughness"]); return m

def build(si):
    """Construit tout ce qui apparait dans la scene si."""
    global S, C, MATS, HEADS, OBJ, LIG, CAM, RAIN
    bpy.ops.wm.read_factory_settings(use_empty=True); dev = carte(); S = bpy.context.scene; C = S.collection; MATS = {}; HEADS = {}; OBJ = {}; HANDS.clear()
    globals().update(S=S, C=C); exec(helpers, globals()); globals().update(FORMES)
    fr = [F for F in FR if F["s"] == si]; sets = {BASE["objs"][int(i)]["own"][4:] for F in fr[::6] for i in F["o"] if BASE["objs"][int(i)]["own"].startswith("set:")}; ids = sorted({int(i) for F in fr for i in F["o"]}); mesh = {}; wat = eau(); DEC.clear()
    for i in ids:
        o = BASE["objs"][i]; g = BASE["geo"][o["g"]]; A = BASE["mats"][o["m"]]; own = o["own"]
        if o["hand"]:
            fist = o["hand"] > 0 and (own in ("kiw", "kiS", "mam", "mai", "bri", "avr") or (own == "fio" and "street" in sets)); me = handmesh(fist, o["hand"]).copy(); me.materials.append(mat("main", tuple(A["c"]), .38, .3, (1, .2, .1), coat=.15)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            q = bpy.data.objects.new("main", me); m = q.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .009; m.use_smooth_shade = True; m = q.modifiers.new("s", "SMOOTH"); m.iterations = 6; m.factor = .6
        else:
            if (o["g"], o["m"], o["tear"]) not in mesh:
                p = np.array(g["p"]).reshape(-1, 3); idx = np.array(g["i"] if g["i"] else range(len(p))).reshape(-1, 3); a = p[idx]; idx = idx[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9]
                me = bpy.data.meshes.new("g"); me.from_pydata([B(x) for x in p], [], idx.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([B(x) for x in np.array(g["n"]).reshape(-1, 3)])
                ext = np.ptp(p, axis=0) if len(p) else np.zeros(3); big = ext[0] > 11 and ext[1] < .3
                if A.get("map") is None and len(p) == 4: me_uv = None
                if "map" in A:
                    uv = me.uv_layers.new(); u4 = [(0, 1), (1, 1), (0, 0), (1, 0)]
                    for lp in me.loops: uv.data[lp.index].uv = u4[lp.vertex_index]
                m = wat if o["tear"] else parquet() if own in ("set:apt", "set:mairie", "set:portes", "set:resto") and big else bitume() if own == "set:street" and ext[0] > 30 else material(o["m"])
                if own == "set:hosp" and ext[1] > 7: m = mat("mur", (.12, .30, .32), .9, bump=(6, .1))
                me.materials.append(m); mesh[o["g"], o["m"], o["tear"]] = me
            q = bpy.data.objects.new(own, mesh[o["g"], o["m"], o["tear"]])
        if own == "set:apt" and not o["hand"] and abs(ext[1] - 4.6) < .01: DEC.add(i)
        C.objects.link(q); q.hide_render = True; OBJ[i] = q
        if own == "set:street" and "map" in A and A["a"] < 1: del OBJ[i]     # faux reflets : le sol mouille reflechit vraiment
    for w in sorted({k for F in fr for k in F["h"]}): HEADS[w] = Head(w)
    if "hosp" in sets:
        for _ in range(34):
            c = [(1, .55, .16), (1, .75, .4), (.3, .6, 1), (1, .2, .3)][rng.integers(4)]; o = ell((-1.7 + rng.random() * 1.4, 1.95 + rng.random() * 1.55, -1.71), (.017,) * 3, mat("l", c, emit=9), None, None, True); o.name = "bokeh"
    if "hosp" in sets:
        for x_, z_ in ((-.75, 1.35), (.75, 1.35), (-.75, -1.3), (.75, -1.3)): tube([(x_, .3, z_), (x_, .0, z_)], [.05, .05], mat("pied", (.6, .62, .65), .3, metal=1)).name = "bokeh_pied"
    RAIN = None
    if "street" in sets:
        me = bpy.data.meshes.new("pluie"); n = len(BASE["rain"]); v = np.zeros((n * 3, 3)); me.from_pydata(v.tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)]); m = mat("pluie", (.45, .62, 1), .3, emit=.9); me.materials.append(m); RAIN = bpy.data.objects.new("pluie", me); C.objects.link(RAIN)
    LIG = []
    for i, (n, ty) in enumerate((("cle", "AREA"), ("contre", "AREA"), ("p1", "POINT"), ("p2", "POINT"), ("face", "AREA"))):
        l = bpy.data.lights.new(n, ty); o = bpy.data.objects.new(n, l); C.objects.link(o); LIG.append(o)
        if ty == "AREA": l.size = (2.2, 1.2, 0, 0, 3)[i]
        else: l.shadow_soft_size = .18
    S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; bg = S.world.node_tree.nodes.get("Background") or S.world.node_tree.nodes.new("ShaderNodeBackground")
    col, st = dict(street=((.02, .03, .075), .7), past=((.5, .6, .75), .55), apt=((.24, .17, .13), .55), mairie=((.30, .24, .17), .6), portes=((.30, .24, .17), .5), resto=((.20, .11, .08), .5), maison=((.42, .60, .85), .75)).get(next(iter(sets - {"gym"}), ""), ((.10, .14, .2), .6)); bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
    cd = bpy.data.cameras.new("c"); CAM = bpy.data.objects.new("c", cd); C.objects.link(CAM); S.camera = CAM; cd.sensor_fit = "VERTICAL"; cd.lens_unit = "FOV"; cd.angle = radians(32); cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.6
    r = S.render; r.engine = "CYCLES"; r.resolution_x = W; r.resolution_y = H; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 98; r.use_persistent_data = True; c = S.cycles; c.device = dev; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = dev == "GPU"; c.max_bounces = 6; c.sample_clamp_indirect = 5
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .5 if "street" in sets else .1 if sets & {"past", "maison"} else .25
    return dev

def aim(o, p, t): o.location = B(p); o.rotation_euler = (Vector(B(t)) - Vector(B(p))).to_track_quat("-Z", "Y").to_euler()
def frame(f, path):
    F = FR[f]; si = F["s"]; t = f / 24
    for o in OBJ.values(): o.hide_render = True
    for h in HEADS.values(): h.show(False)
    for i, a in F["o"].items():
        o = OBJ.get(int(i))
        if o is None: continue
        o.hide_render = False
        if len(a) == 32:
            h = m3(a[:16]); g = m3(a[16:]).to_3x3(); g.normalize(); sc = h.to_scale()[0] / (.1 if BASE["objs"][int(i)]["own"] != "kiw" else .125); o.matrix_world = CV @ Matrix.LocRotScale(h.to_translation(), g.to_quaternion(), Vector((sc,) * 3)) @ CI
        elif BASE["objs"][int(i)]["tear"]: o.matrix_world = conv(a) @ Matrix.Translation((0, -.55, 0)) @ Matrix.Diagonal((1.35, 1.35, 1.35, 1))
        else: o.matrix_world = conv(a)
    for i in DEC: OBJ[i].location.y += .012; OBJ[i].scale.x = 1.05
    for w, a in F["h"].items(): HEADS[w].pose(a, t)
    st = next((BASE["objs"][int(i)]["own"][4:] for i in F["o"] if BASE["objs"][int(i)]["own"].startswith("set:")), "")
    hosp = any(BASE["objs"][int(i)]["own"] == "set:hosp" for i in F["o"])
    for o in bpy.data.objects:
        if o.name.startswith("bokeh"): o.hide_render = not hosp
    if RAIN:
        r = np.array(BASE["rain"]); y = 7 * (1 - ((r[:, 1] + t * r[:, 3]) % 1)); v = np.stack([np.stack([r[:, 0] + d, -r[:, 2], y + e], -1) for d, e in ((-.004, -.17), (.004, -.17), (0, .17))], 1); RAIN.data.vertices.foreach_set("co", v.ravel().astype(np.float32)); RAIN.data.update()
    cm = CV @ m3(F["cam"]); CAM.matrix_world = cm; cp = CI @ cm.to_translation(); fw = CI.to_3x3() @ (cm.to_3x3() @ Vector((0, 0, -1)))
    foc = min((Vector(a["m"][12:15]) for a in F["h"].values()), key=lambda q: (q - cp).length, default=cp + fw * 9); CAM.data.dof.focus_distance = max(.5, (foc - cp).dot(fw) - .5)
    (kc, kr, p1, p2) = F["L"]; al = 1 if si != 9 else 1
    for o, l, e in ((LIG[0], kc, 130 if st in ("past", "maison") else 230), (LIG[1], kr, 75), (LIG[2], p1, 7), (LIG[3], p2, 7)):
        o.data.color = l[:3]; o.data.energy = l[3] * e
        q = Vector(l[4:7]) + (Vector((foc.x, 0, foc.z)) if e > 50 else Vector()); aim(o, q, foc)
    aim(LIG[4], cp + Vector((1.2, .6, 0)), foc); LIG[4].data.energy = dict(street=45, gym=40).get(st, 70); LIG[4].data.color = (.8, .88, 1)
    S.cycles.seed = 1; S.render.filepath = path; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)

VOIX = [(0.7, [0.14, 0.5, 0.36, 0.33, 0.22, 0.1, 0.24, 0.47, 0.88, 0.71, 0.55, 0.55, 0.72, 0.73, 0.54, 0.55, 1.0, 1.0, 0.83, 0.49, 0.54, 1.0, 0.96, 0.92, 0.78, 0.24, 0.09, 0.01, 0.01]), (2.08, [0.07, 0.59, 0.64, 0.81, 0.72, 0.74, 0.42, 0.07, 0.07, 0.34, 0.81, 0.95, 0.87, 0.67, 0.21, 0.11, 0.1, 0.05, 0.01, 0.01, 0.04, 0.08, 0.38, 0.63, 0.64, 1.0, 0.29, 0.06, 0.01, 0.11, 0.19, 0.65, 1.0, 1.0, 0.8, 0.42, 0.98, 1.0, 0.87, 0.7, 0.54, 0.32, 0.23, 0.09, 0.01, 0.01])]
def bebe(n, path):
    """Scene du bebe : script d'origine, bouche de Fraisio calee sur VOIX."""
    fait = os.path.join(HERE, "final", f"{n:04d}.png")
    if W == 1080 and os.path.exists(fait): import shutil; shutil.copy(fait, path); return   # deja calculee sur le PC
    ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a)))); cl = lambda q, d: sin(pi * (q - d) / .25) if d < q < d + .25 else 0
    q = n / 24; k = 0
    for d, v in VOIX:
        i = int((q - d) * 24 + 1e-6)
        if 0 <= i < len(v): k = min(1, (v[i] + v[min(i + 1, len(v) - 1)]) * .55)
    g = ss(.35, .75, q); bl = cl(q, .12) + cl(q, 2.2) + cl(q, 3.9)
    A = dict(fx=.012 * sin(q * 37) * k, fy=.02 * k + .012 * sin(q * 4), fnod=.10 - .09 * k, froll=.05 * sin(q * 5.2) + .03 * k * sin(q * 23), mo=.10 + .17 * k, mw=.185 + .025 * k, flx=.05 * sin(q * 3), flid=-1.0 + 2.3 * cl(q, 1.75),
        by=.012 * sin(q * 5), broll=.07 + .06 * sin(q * 2.6), byaw=.10 * sin(q * 1.9), blx=.02 + .16 * sin(q * 2.1), bly=.06 + .16 * ss(1.2, 1.6, q) * (1 - ss(2.6, 2.9, q)), blid=-1.0 + 2.4 * bl, bbrow=.35 * ss(1.2, 1.6, q), cy=1.36 + .42 * g, cz=4.7 + 2.05 * g - .25 * ss(.9, 3.8, q), ty=1.10 + .56 * g)
    src = open(os.path.join(HERE, "scene_bebe.py"), encoding="utf-8").read(); i = src.index("bpy.ops.wm.read_factory"); j = src.index(";", i)
    bpy.ops.wm.read_factory_settings(use_empty=True); dev = carte(); exec(compile(src[:i] + src[j + 1:], "scene_bebe.py", "exec"), dict(W=W, H=H, SPP=SPP, OUT=path, A=A, DEVICE=dev))

def liste(s):
    if "-" in s: s, st = (s.split(":") + ["1"])[:2]; a, b = map(int, s.split("-")); return list(range(a, b, int(st)))
    return [int(x) for x in s.split(",")]
try:
    os.makedirs(out, exist_ok=True); cur = None; fin = time.time() + float(os.environ.get("MAXI", 1e9))
    for f in (x for x in liste(spec) if x < len(FR)):
        p = os.path.join(out, f"{f:05d}.jpg")
        if os.path.exists(p): continue
        if time.time() > fin: log("PAUSE"); break
        t0 = time.time()
        if out.find("p1") > 0 and FR[f]["s"] == 1: bebe(f - 118, p); cur = None; log(f"image {f} {time.time() - t0:.1f}s"); continue
        if cur != FR[f]["s"]: cur = FR[f]["s"]; dev = build(cur); log(f"scene {cur} construite {dev} {time.time() - t0:.1f}s"); t0 = time.time()
        frame(f, p); log(f"image {f} {time.time() - t0:.1f}s")
    else: log("FILM FINI " + spec)
except Exception: log("ERREUR " + traceback.format_exc()); raise
