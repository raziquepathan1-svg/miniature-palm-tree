"""RS13: brainstem control of breathing: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
REAL ZOOM: every scene dives (z>=1.9) into the parts it names + one magnifier circle; check_zoom() stops the render otherwise.
House style: owner art (art/r1/d01-d15) + continuous camera, glows, flowing particles, word-by-word captions.
Owner pictures are portrait/square/landscape: each is fitted into the left two thirds (labels on the right).

    python3 osm_heart9.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs14")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs14"
sys.path.insert(0, str(HERE.parent / "heart"))
import board as B  # noqa: E402

B.BS = 2.0                                # sharper pictures for deep zooms (owner 18 Dec: "zooming")

B.FONT[0] = B.SC
import osm_hanat as HA  # noqa: E402
import osm_brain as OB  # noqa: E402
import osm_neuron as NU  # noqa: E402
from osm_ear2 import Cine, P as P0  # noqa: E402
from osm_cell import Stage, LX  # noqa: E402

MAROON, PURPLE, BLUE_T, GOLD_T, GREEN_T = OB.MAROON, OB.PURPLE, OB.BLUE_T, OB.GOLD_T, OB.GREEN_T
LILAC = OB.LILAC
OXY, DEOXY, WARN, LYMPH, HORM = (205, 40, 45), (55, 95, 200), (200, 40, 40), (90, 170, 110), (220, 160, 40)
PINK = (250, 220, 220)
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_axial", 4: "p04_appendicular", 5: "p05_bone_shapes", 6: "p06_long_bone", 7: "p07_baby_skull", 8: "p08_fusion", 9: "p09_support", 10: "p10_protection", 11: "p11_movement", 12: "p12_blood_factory", 13: "p13_calcium_bank", 14: "p14_remodeling", 15: "p15_fracture", 16: "p16_osteoporosis", 17: "p17_healthy_bones", 18: "p18_warning", 19: "p02b_plain"}
EID = "rs14"
SHORT_TITLES = {1: "Why Do Babies Have More Bones Than Adults?", 2: "Is Your Skeleton Really Alive?"}
SHORT_Q = {1: "Did you know you were born with nearly 300 bones?", 2: "Have you ever broken a bone? Which one?"}
BOX_W, BOX_H, BOX_CX = 900, 740, 470      # picture box (canvas px of 1376x768), left of the label column


_PREP = {}


def prep(n):
    """owner picture -> paper tone made pure white, empty margins trimmed (bigger anatomy). Returns (img, x0, y0)."""
    if n not in _PREP:
        import numpy as np
        a = np.asarray(Image.open(ART / f"{FILES[n]}.jpg").convert("RGB")).astype(np.float32)
        lo = a.min(axis=2)
        k = np.clip((lo - 215) / 25, 0, 1)[..., None]                 # near-white paper -> white
        a = a * (1 - k) + 255 * k
        ys, xs = np.where(lo < 222)
        x0, y0 = max(0, xs.min() - 24), max(0, ys.min() - 24)
        x1, y1 = min(a.shape[1], xs.max() + 24), min(a.shape[0], ys.max() + 24)
        _PREP[n] = (Image.fromarray(a.astype(np.uint8)).crop((x0, y0, x1, y1)), x0, y0)
    return _PREP[n]


def fit(n):
    w, h = prep(n)[0].size
    s = min(BOX_W / w, BOX_H / h)
    return s, BOX_CX - w * s / 2, (768 - h * s) / 2


def shot(n):
    im = prep(n)[0].convert("RGBA")
    s, ox, oy = fit(n)
    U = 2                                                    # 2x canvas: keeps detail for deep zooms
    can = Image.new("RGBA", (1376 * U, 768 * U), (255, 255, 255, 255))
    can.paste(im.resize((round(im.width * s * U), round(im.height * s * U)), Image.LANCZOS), (round(ox * U), round(oy * U)))
    return can


def mk(n):
    """point mapper for picture n: original-pixel (x, y) -> board point."""
    s, ox, oy = fit(n)
    _, cx0, cy0 = prep(n)
    return lambda x, y: P0(0, 0, ox + (x - cx0) * s, oy + (y - cy0) * s)


def push(bd, t, z, dur, cy=540):
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def beat(cv, t0, t1, p, period=0.85, r=60, col=(240, 110, 110)):
    """heartbeat pulse: about 70 a minute."""
    k = 0
    while t0 + period * k < t1:
        cv.glow(t0 + period * k, p, 0.35, r, col)
        k += 1


AIR = (80, 150, 225)
SURF = (210, 170, 50)
WARMC = (235, 140, 60)
VIEW_R = LX - 20                       # right edge of any zoomed view: the label column is never cut


def build(check=True):
    sc, t0 = NU.load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)
    st = {"free": 0.0, "mags": []}

    def cam_ok(cx, cy, z):
        vw, vh = 1920 / z, 1080 / z
        return min(max(cx, vw / 2), VIEW_R - vw / 2), min(max(cy, vh / 2), 1080 - vh / 2)

    def dive(pt, tc, hold=1.8, z=2.0):
        """REAL zoom: push into the part as it is named, hold, glide back out. Returns when labels may appear."""
        t_in = max(tc - 0.9, st["free"])
        if t_in > tc + 0.3:                                   # no room: skip the dive, label straight away
            return tc
        cx, cy = cam_ok(pt[0], pt[1], z)
        bd.camera(t_in, cx, cy, z, 0.9)
        bd.camera(t_in + 0.9 + hold, 960, 540, 1.0, 0.8)
        cv.glow(t_in + 0.6, pt, hold + 0.4, 70, (255, 235, 150))
        st["free"] = t_in + 0.9 + hold + 0.85
        return t_in + 0.9 + hold + 0.85

    def part(name, pt, y, tc, col, size=36, z=2.0, hold=1.8):
        t = dive(pt, tc, hold, z)
        g.label(name, pt, y, t, col, size)

    def mag(n, px, pt, tc, col=AIR, half=110, r=200, z=1.9, hold=2.6):
        """magnifier circle out of the part, then the camera dives into it."""
        from PIL import ImageDraw as D
        im, ax, ay = prep(n)
        im = im.convert("RGBA")
        x, y = px[0] - ax, px[1] - ay
        crop = im.crop((x - half, y - half, x + half, y + half)).resize((700, 700), Image.LANCZOS)
        m = Image.new("L", (700, 700), 0); D.Draw(m).ellipse((8, 8, 692, 692), fill=255)
        out = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); out.paste(crop, (0, 0), m)
        D.Draw(out).ellipse((8, 8, 692, 692), outline=col + (255,), width=16)
        cx = min(max(pt[0], r + 20), VIEW_R - r - 10)
        cy = min(max(pt[1], r + 20), 1060 - r)
        t_in = max(tc - 0.5, st["free"])
        it = kit[3](out, cx, cy, w=2 * r, t=t_in, dur=0.5)
        zx, zy = cam_ok(cx, cy, z)
        bd.camera(t_in + 0.4, zx, zy, z, 1.0)
        bd.camera(t_in + 1.4 + hold, 960, 540, 1.0, 0.8)
        bd.erase(t_in + 1.4 + hold + 0.3, [it], 0.5)
        st["free"] = t_in + 1.4 + hold + 0.85
        st["mags"].append(t_in)
        return st["free"]

    def new(n, t, dur=0.6):
        g.picture(shot(n), t, dur)
        st["free"] = max(st["free"], t + 2.0)                # let the dive settle before the next zoom

    def drift(s):
        if st["free"] < s.start + s.dur - 3.5:
            bd.camera(st["free"], 960, 520, 1.05, s.start + s.dur - 2.2 - st["free"])

    def close(s, pt):
        """end of scene: labels off; the next picture dives into pt (Stage auto-dive)."""
        drift(s)
        g.last_part = pt

    def flow(pts, a, b, col=AIR, period=1.2, r=9, n=3):
        cv.flow(pts, a, b, period, col, r, n)

    def wave(pts, a, b, col=(120, 200, 170), step=0.18, r=40):
        """travelling glow along pts, again and again: cilia beat / mucus moving."""
        k, T = 0, a
        while T < b:
            cv.glow(T, pts[k % len(pts)], 0.5, r, col)
            k += 1; T += step

    FOOD = (220, 150, 70)
    LEAF = (70, 150, 90)

    VOICE = (230, 170, 60)
    MUCUS = (150, 170, 60)
    MUSC = (200, 80, 90)
    BONE = (180, 140, 70)
    MARROW = (200, 70, 70)
    SKULLC = (200, 150, 30)
    SPINEC = (140, 100, 190)
    RIBC = (210, 100, 130)
    ARMC = (80, 120, 200)
    LEGC = (90, 150, 80)
    CALC = (120, 140, 170)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("nearly 300 bones at birth", p(470, 420), 170, s.t("born"), SKULLC, 26, z=1.9, hold=0.8)
    mag(1, (500, 330), p(500, 330), s.t("today"), BONE, half=90, hold=1.4)
    g.say("adult: about 206", LX, 260, 36, ARMC, s.t("six") - 0.2)
    g.say("WHERE did the rest go?", LX, 330, 34, PURPLE, s.t("where") - 0.2)
    for n, cue, nxt, label, col in ((2, "first", mk(2)(490, 230), "1  EVERY region, counted", SPINEC),
                                    (9, "jobs", mk(9)(510, 250), "2  the 5 JOBS of bone", GREEN_T),
                                    (14, "alive", mk(14)(290, 350), "3  why bones are ALIVE", PURPLE),
                                    (18, "warning", mk(18)(330, 440), "4  the WARNING signs", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 34, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP: regions + counts  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    g.say("206 BONES", LX, 130, 44, BONE, s.t("adult") - 0.2)
    mag(2, (490, 85), p(490, 85), s.t("skull"), SKULLC, half=70, hold=1.2)
    g.label("SKULL 22", p(490, 85), 200, st["free"] - 0.3, SKULLC, 28)
    g.say("EARS 6  +  HYOID 1", LX, 250, 26, SKULLC, s.t("ears") - 0.2)
    part("SPINE 26", p(490, 300), 300, s.t("spine"), SPINEC, 28, z=1.9, hold=0.6)
    part("RIBS + BREASTBONE 25", p(450, 230), 350, s.t("ribs"), RIBC, 24, z=1.9, hold=0.6)
    part("SHOULDERS + ARMS 64", p(380, 300), 400, s.t("shoulders"), ARMC, 24, z=1.8, hold=0.6)
    part("HIPS + LEGS 62", p(460, 500), 450, s.t("hips"), LEGC, 26, z=1.8, hold=0.7)
    close(s, mk(3)(450, 220))

    # ================= AXIAL  (p03)
    s = sc["axial"]; p = mk(3)
    new(3, s.start)
    g.say("the AXIAL skeleton", LX, 140, 38, SKULLC, s.t("axial") - 0.2)
    part("the SKULL", p(470, 75), 210, s.t("skull"), SKULLC, 26, z=2.0, hold=0.6)
    mag(3, (450, 220), p(450, 220), s.t("ribs"), SKULLC, half=100, hold=1.4)
    g.label("SPINE + RIBS + BREASTBONE", p(450, 220), 280, st["free"] - 0.3, SKULLC, 22)
    g.say("= 80 bones", LX, 360, 36, BONE, s.t("eighty") - 0.2)
    g.say("guards brain, heart + lungs", LX, 420, 24, MAROON, s.t("guard") - 0.2)
    close(s, mk(4)(310, 420))

    # ================= APPENDICULAR  (p04)
    s = sc["limbs"]; p = mk(4)
    new(4, s.start)
    g.say("the APPENDICULAR skeleton", LX, 140, 30, ARMC, s.t("appendicular") - 0.2)
    part("shoulder blades + collarbones", p(440, 165), 210, s.t("blades"), ARMC, 22, z=2.0, hold=0.6)
    part("hip bones + legs", p(440, 380), 260, s.t("legs"), ARMC, 22, z=1.9, hold=0.6)
    g.say("= 126 bones, for MOVEMENT", LX, 320, 28, BONE, s.t("movement") - 0.2)
    mag(4, (310, 420), p(310, 420), s.t("hands"), ARMC, half=70, hold=1.6)
    g.label("HANDS + FEET: over HALF", p(310, 420), 400, st["free"] - 0.3, ARMC, 24)
    close(s, mk(5)(150, 400))

    # ================= FIVE SHAPES  (p05)
    s = sc["shapes"]; p = mk(5)
    new(5, s.start)
    g.say("5 bone SHAPES", LX, 120, 40, BONE, s.t("five") - 0.2)
    mag(5, (150, 400), p(150, 400), s.t("long"), BONE, half=110, hold=1.2)
    g.label("1 LONG: levers", p(150, 400), 200, st["free"] - 0.3, BONE, 24)
    part("2 SHORT: support", p(270, 385), 250, s.t("short"), ARMC, 22, z=2.2, hold=0.5)
    part("3 FLAT: shields", p(460, 370), 300, s.t("flat"), SKULLC, 22, z=2.0, hold=0.5)
    part("4 IRREGULAR: odd shapes", p(670, 380), 350, s.t("irregular"), SPINEC, 22, z=2.2, hold=0.5)
    part("5 SESAMOID: in a tendon", p(850, 370), 400, s.t("sesamoid"), LEGC, 22, z=2.2, hold=0.7)
    close(s, mk(6)(160, 330))

    # ================= INSIDE A LONG BONE  (p06)
    s = sc["inside"]; p = mk(6)
    new(6, s.start)
    g.say("INSIDE a long bone", LX, 140, 36, BONE, s.t("open") - 0.2)
    part("COMPACT bone: hard shell", p(500, 320), 210, s.t("compact"), BONE, 22, z=2.0, hold=0.6)
    mag(6, (160, 330), p(160, 330), s.t("spongy"), MARROW, half=100, hold=1.4)
    g.label("SPONGY bone + RED marrow", p(160, 330), 260, st["free"] - 0.3, MARROW, 22)
    part("YELLOW marrow: fat", p(500, 370), 320, s.t("yellow"), SKULLC, 22, z=2.2, hold=0.6)
    part("GROWTH PLATE", p(800, 330), 380, s.t("growth"), GREEN_T, 24, z=2.3, hold=0.8)
    close(s, mk(7)(445, 200))

    # ================= BABY SKULL  (p07)
    s = sc["babyskull"]; p = mk(7)
    new(7, s.start)
    g.say("a NEWBORN skull", LX, 140, 36, SKULLC, s.t("newborn") - 0.2)
    part("separate PLATES", p(330, 380), 210, s.t("plates"), BONE, 24, z=1.9, hold=0.6)
    mag(7, (445, 200), p(445, 200), s.t("soft"), MARROW, half=90, hold=1.6)
    g.label("SOFT SPOT", p(445, 200), 280, st["free"] - 0.3, MARROW, 28)
    g.say("fits through birth + brain grows", LX, 340, 22, PURPLE, s.t("squeeze") - 0.2)
    g.say("closes by ~18 months to 2 years", LX, 400, 22, GREEN_T, s.t("closes") - 0.2)
    close(s, mk(8)(240, 250))

    # ================= FUSION  (p08)
    s = sc["fusion"]; p = mk(8)
    new(8, s.start)
    g.say("pieces JOIN as you grow", LX, 140, 32, BONE, s.t("join") - 0.2)
    mag(8, (240, 250), p(240, 250), s.t("three"), RIBC, half=110, hold=1.4)
    g.label("3 separate bones", p(240, 250), 230, st["free"] - 0.3, RIBC, 24)
    part("FUSED: one hip bone", p(670, 400), 300, s.t("fuse"), BONE, 24, z=1.9, hold=0.7)
    g.say("ANATOMY done", LX, 400, 28, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 450, 34, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(9)(510, 250))

    # ================= JOB 1 SUPPORT  (p09)
    s = sc["support"]; p = mk(9)
    new(9, s.start)
    g.say("JOB 1: SUPPORT", LX, 140, 40, GREEN_T, s.t("support") - 0.2)
    g.say("the FRAME for your body", LX, 210, 26, BONE, s.t("frame") - 0.2)
    mag(9, (510, 250), p(510, 250), s.t("spine"), BONE, half=100, hold=1.4)
    g.label("SPINE carries your weight", p(510, 250), 290, st["free"] - 0.3, BONE, 22)
    part("LEG bones", p(500, 560), 360, s.t("leg"), BONE, 24, z=1.9, hold=0.7)
    close(s, mk(10)(220, 280))

    # ================= JOB 2 PROTECTION  (p10)
    s = sc["protect"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 2: PROTECTION", LX, 140, 38, GREEN_T, s.t("protection") - 0.2)
    mag(10, (220, 280), p(220, 280), s.t("helmet"), RIBC, half=100, hold=1.4)
    g.label("SKULL: a helmet", p(220, 280), 220, st["free"] - 0.3, SKULLC, 26)
    part("RIB CAGE: heart + lungs", p(720, 370), 290, s.t("cage"), MARROW, 24, z=1.9, hold=0.7)
    g.say("BENDS when you breathe", LX, 360, 26, ARMC, s.t("bends") - 0.2)
    close(s, mk(11)(360, 300))

    # ================= JOB 3 MOVEMENT  (p11)
    s = sc["move"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 3: MOVEMENT", LX, 140, 38, GREEN_T, s.t("movement") - 0.2)
    g.say("bones = LEVERS", LX, 210, 30, BONE, s.t("levers") - 0.2)
    mag(11, (360, 300), p(360, 300), s.t("biceps"), MUSC, half=100, hold=1.4)
    g.label("BICEPS pulls", p(360, 300), 280, st["free"] - 0.3, MUSC, 26)
    part("ELBOW = the hinge", p(420, 600), 350, s.t("hinge"), SKULLC, 24, z=1.9, hold=0.7)
    close(s, mk(12)(380, 320))

    # ================= JOB 4 BLOOD  (p12)
    s = sc["blood"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 4: MAKING BLOOD", LX, 140, 36, GREEN_T, s.t("blood") - 0.2)
    mag(12, (380, 320), p(380, 320), s.t("factory"), MARROW, half=100, hold=1.4)
    g.label("RED MARROW factory", p(380, 320), 220, st["free"] - 0.3, MARROW, 26)
    g.say("MILLIONS of red cells a second", LX, 290, 24, MARROW, s.t("millions") - 0.2)
    part("WHITE cells + PLATELETS", p(720, 470), 350, s.t("white"), PURPLE, 22, z=2.0, hold=0.8)
    close(s, mk(13)(230, 560))

    # ================= JOB 5 CALCIUM  (p13)
    s = sc["calcium"]; p = mk(13)
    new(13, s.start)
    g.say("JOB 5: STORING MINERALS", LX, 140, 32, GREEN_T, s.t("minerals") - 0.2)
    mag(13, (230, 560), p(230, 560), s.t("ninety"), CALC, half=90, hold=1.4)
    g.label("99% of your CALCIUM", p(230, 560), 220, st["free"] - 0.3, CALC, 26)
    part("released into BLOOD", p(560, 420), 290, s.t("releases"), MARROW, 22, z=2.0, hold=0.7)
    g.say("a calcium BANK", LX, 360, 34, BONE, s.t("bank") - 0.2)
    close(s, mk(14)(290, 350))

    # ================= REMODELING  (p14)
    s = sc["remodel"]; p = mk(14)
    new(14, s.start)
    g.say("your bones are ALIVE", LX, 140, 38, PURPLE, s.t("alive") - 0.2)
    mag(14, (290, 350), p(290, 350), s.t("osteoclasts"), SPINEC, half=110, hold=1.4)
    g.label("OSTEOCLASTS: clear old bone", p(290, 350), 220, st["free"] - 0.3, SPINEC, 22)
    part("OSTEOBLASTS: build new bone", p(640, 330), 290, s.t("osteoblasts"), ARMC, 22, z=2.0, hold=0.8)
    g.say("renews most of it in ~10 YEARS", LX, 370, 24, GREEN_T, s.t("ten") - 0.3)
    close(s, mk(15)(280, 410))

    # ================= FRACTURE  (p15)
    s = sc["fracture"]; p = mk(15)
    new(15, s.start)
    g.say("a FRACTURE", LX, 140, 40, WARN, s.t("fracture") - 0.2)
    mag(15, (280, 410), p(280, 410), s.t("crack"), WARN, half=90, hold=1.4)
    g.label("crack or BREAK", p(280, 410), 220, st["free"] - 0.3, WARN, 26)
    g.say("pain, SWELLING, bruising", LX, 280, 24, MAROON, s.t("swells") - 0.2)
    part("HEALED: new bone bridge", p(600, 360), 340, s.t("bridge"), GREEN_T, 22, z=2.0, hold=0.8)
    g.say("~6 to 8 WEEKS", LX, 420, 32, GREEN_T, s.t("weeks") - 0.3)
    close(s, mk(16)(690, 360))

    # ================= OSTEOPOROSIS  (p16)
    s = sc["osteo"]; p = mk(16)
    new(16, s.start)
    g.say("OSTEOPOROSIS", LX, 140, 40, WARN, s.t("osteoporosis") - 0.2)
    part("HEALTHY honeycomb", p(260, 360), 210, s.t("faster"), BONE, 22, z=1.9, hold=0.6)
    mag(16, (690, 360), p(690, 360), s.t("thin"), WARN, half=110, hold=1.4)
    g.label("THIN, bigger HOLES", p(690, 360), 280, st["free"] - 0.3, WARN, 26)
    g.say("often SILENT, no pain", LX, 350, 26, MAROON, s.t("silent") - 0.2)
    g.say("until a HIP, WRIST or SPINE breaks", LX, 410, 22, WARN, s.t("hip") - 0.2)
    close(s, mk(17)(200, 470))

    # ================= KEEP BONES STRONG  (p17)
    s = sc["strong"]; p = mk(17)
    new(17, s.start)
    g.say("keep bones STRONG", LX, 140, 38, GREEN_T, s.t("strong") - 0.2)
    mag(17, (200, 470), p(200, 470), s.t("calcium"), CALC, half=110, hold=1.4)
    g.label("CALCIUM + VITAMIN D", p(200, 470), 220, st["free"] - 0.3, CALC, 24)
    part("WEIGHT BEARING exercise", p(510, 520), 290, s.t("weight"), GREEN_T, 22, z=1.9, hold=0.7)
    g.say("NO smoking, LIMIT alcohol", LX, 360, 24, MAROON, s.t("smoke") - 0.2)
    g.say("BONE DENSITY test?", LX, 420, 28, PURPLE, s.t("density") - 0.2)
    close(s, mk(18)(330, 440))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("a MINOR fall breaks a bone", LX, 175, 22, BLUE_T, s.t("minor") - 0.2)
    g.say("LOSING HEIGHT", LX, 215, 22, BLUE_T, s.t("height") - 0.2)
    g.say("new BACK PAIN that stays", LX, 255, 22, BLUE_T, s.t("back") - 0.2)
    mag(18, (330, 440), p(330, 440), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 320, 38, WARN, s.t("emergency") - 0.2)
    g.say("bone THROUGH the skin", LX, 375, 22, WARN, s.t("pokes") - 0.2)
    g.say("limb BENT or out of place", LX, 415, 22, WARN, s.t("bent") - 0.2)
    g.say("COLD, PALE or NUMB", LX, 455, 22, WARN, s.t("pale") - 0.2)
    g.say("HEAVY bleeding", LX, 495, 22, WARN, s.t("bleeding") - 0.2)
    g.say("head, NECK or BACK injury", LX, 535, 22, WARN, s.t("neck") - 0.2)
    part("call for help", p(520, 240), 680, s.t("local"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(19)(420, 70))

    # ================= RECAP  (p02b plain)
    s = sc["recap"]; p = mk(19)
    new(19, s.start)
    g.say("206 BONES: AXIAL + LIMBS, 5 shapes", LX, 150, 22, BONE, s.t("shapes") - 0.2)
    part("SUPPORT, PROTECT, MOVE", p(420, 380), 210, s.t("support"), GREEN_T, 22, z=1.8, hold=0.8)
    g.say("make BLOOD + store CALCIUM", LX, 270, 24, MARROW, s.t("blood") - 0.2)
    g.say("ALIVE: rebuilding every day", LX, 320, 26, PURPLE, s.t("alive") - 0.3)
    mag(19, (420, 70), p(420, 70), s.t("next"), SKULLC, half=90, hold=1.4)
    g.say("NEXT: the SKULL, all 22 bones", LX, 560, 28, PURPLE, s.t("skull") - 0.3)

    bd.total = t0
    if check:
        check_zoom(bd, sc, st["mags"])
    return bd, sc


def check_zoom(bd, sc, mags):
    """OWNER RULE (18 Dec 2026): no scene without a REAL zoom (>= 1.8x) AND a magnifier circle. Stops the render."""
    bad = []
    for v in sc.values():
        a, b = v.start - 1.2, v.start + v.dur
        z = [c for c in bd.cam if a <= c[0] < b and c[3] >= 1.8]
        m = [t for t in mags if a <= t < b]
        if not z or not m:
            bad.append(f"{v.id}: zooms={len(z)} magnifiers={len(m)}")
    if bad:
        raise SystemExit("ZOOM CHECK FAILED (owner rule):\n  " + "\n  ".join(bad))
    print("zoom check OK:", len(sc), "scenes, every one with a deep zoom + magnifier")


def build_short(n):
    sc, t0 = NU.load(EP / f"short{n}")
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    def zoom(pt, a, b, z=2.0):
        cx = min(max(pt[0], 960 / z), VIEW_R - 960 / z); cy = min(max(pt[1], 540 / z), 1080 - 540 / z)
        bd.camera(a, cx, cy, z, 1.0)
        bd.camera(b, 960, 540, 1.0, 0.8)

    if n == 1:
        p = mk(1)
        s = sc["case"]
        g.picture(shot(1), 0.0, 0.3)
        g.say("MORE BONES?", LX, 200, 52, (200, 150, 30), 0.2)
        zoom(p(480, 400), 0.6, s.start + s.dur + 0.3, 2.0)
        s = sc["answer"]
        zoom(p(500, 330), s.t("newborn") - 0.3, s.t("adult") - 0.3, 2.4)
        cv.glow(s.t("three"), p(500, 330), 2.0, 60, (200, 150, 30))
        g.label("BABY: nearly 300", p(500, 330), 420, s.t("three") - 0.3, (200, 150, 30), 30)
        g.say("ADULT: about 206", LX, 560, 44, BLUE_T, s.t("adult") - 0.2)
        s = sc["why"]
        g.picture(shot(8), s.t("separate") - 0.4, 0.3)
        p = mk(8)
        zoom(p(240, 380), s.t("separate") - 0.2, s.t("grow") - 0.2, 2.2)
        zoom(p(670, 400), s.t("grow") - 0.2, s.start + s.dur + 0.3, 2.2)
        g.label("3 PIECES", p(240, 380), 560, s.t("hip") - 0.2, (210, 100, 130), 34)
        g.say("FUSE into ONE", LX, 720, 46, GREEN_T, s.t("fuse") - 0.2)
        s = sc["loop"]
        g.say("NEVER stop rebuilding?", LX, 820, 36, PURPLE, s.t("rebuilding") - 0.3)
    else:
        p = mk(14)
        s = sc["case"]
        g.picture(shot(14), 0.0, 0.3)
        g.say("ALIVE?", LX, 200, 60, PURPLE, 0.2)
        zoom(p(460, 350), 0.6, s.start + s.dur + 0.3, 1.8)
        s = sc["answer"]
        zoom(p(640, 330), s.t("living") - 0.3, s.start + s.dur + 0.3, 2.3)
        g.label("LIVING tissue", p(640, 330), 420, s.t("living") - 0.3, (80, 120, 200), 32)
        s = sc["why"]
        zoom(p(290, 350), s.t("osteoclasts") - 0.3, s.t("osteoblasts") - 0.3, 2.4)
        cv.glow(s.t("osteoclasts"), p(290, 350), 2.0, 60, (140, 100, 190))
        g.say("CLEAR old bone", LX, 560, 42, (140, 100, 190), s.t("osteoclasts"))
        zoom(p(640, 330), s.t("osteoblasts") - 0.3, s.t("inside") - 0.3, 2.4)
        g.say("BUILD new bone", LX, 640, 42, (80, 120, 200), s.t("osteoblasts"))
        g.picture(shot(12), s.t("inside") - 0.4, 0.3)
        p = mk(12)
        zoom(p(380, 320), s.t("inside") - 0.2, s.start + s.dur + 0.3, 2.3)
        g.label("MILLIONS of blood cells", p(380, 320), 740, s.t("millions") - 0.3, (200, 70, 70), 30)
        s = sc["loop"]
        g.say("HOW LONG does it take?", LX, 820, 36, PURPLE, s.t("long") - 0.3)
    bd.total = t0
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"{EID}_story{n}")
    top = Image.new("RGBA", (1080, 1920), (255, 255, 255, 0))
    d = ImageDraw.Draw(top)
    lines, cur = [], ""
    for w in SHORT_TITLES[n].upper().split():
        if len(cur + " " + w) > 14:
            lines.append(cur.strip())
            cur = w
        else:
            cur += " " + w
    lines.append(cur.strip())
    size = 96 if len(lines) <= 3 else 80
    y = 600 - (size + 18) * len(lines) + (size + 18) // 2 - 20
    for ln in lines:
        Pk.btext(d, (540, y), ln, size, Pk.MAROON, "mm")
        y += size + 18
    d.rounded_rectangle((170, 1380, 910, 1490), radius=55, fill=Pk.MAROON)
    d.text((540, 1435), "FULL VIDEO ON THE CHANNEL", font=Pk.f(44), fill=(255, 255, 255), anchor="mm", stroke_width=1, stroke_fill=(255, 255, 255))
    d.text((540, 1600), "THE ANATOMY UNFOLDED", font=Pk.f(46), fill=(150, 120, 130), anchor="mm")
    ov = OUT / f"{EID}_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"{EID}_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS[EID] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, EID, n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"{EID}_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"{EID}_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, EID, sting_after="hook")  # cold open: hook + preview, then the 2 s logo
        import captions
        captions.burn(f, OUT / f"final_{EID}.mp4", EP, intro=0, gap=("hook", NU.STING))
        print("done ->", OUT / f"final_{EID}.mp4")
