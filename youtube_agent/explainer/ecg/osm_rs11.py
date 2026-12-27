"""RS11: the diaphragm: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs11")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs11"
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
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_parachute", 4: "p04_central_tendon", 5: "p05_attachments", 6: "p06_openings", 7: "p07_phrenic", 8: "p08_right_higher", 9: "p09_contract", 10: "p10_syringe", 11: "p11_relax", 12: "p12_belly_breathing", 13: "p13_helpers", 14: "p14_hiccup", 15: "p15_hiatal_hernia", 16: "p16_paralysis", 17: "p17_shoulder_pain", 18: "p18_warning"}
EID = "rs11"
SHORT_TITLES = {1: "Why Do You Get Hiccups?", 2: "Why Can Your Shoulder Hurt from Your Diaphragm?"}
SHORT_Q = {1: "What is your trick to stop hiccups?", 2: "Did you know your shoulder could feel your diaphragm?"}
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
    NERVE = (200, 160, 30)
    PLEU = (90, 150, 210)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("ONE hidden muscle", p(430, 560), 170, s.t("muscle"), MUSC, 28, z=1.9, hold=0.8)
    mag(1, (430, 560), p(430, 560), s.t("parachute"), MUSC, half=90, hold=1.4)
    g.say("like a PARACHUTE", LX, 260, 36, MUSC, s.t("parachute") + 0.3)
    g.say("THE DIAPHRAGM", LX, 340, 48, PURPLE, s.t("meet") - 0.2)
    for n, cue, nxt, label, col in ((4, "first", mk(4)(470, 300), "1  shape, doors + NERVE", MUSC),
                                    (9, "pulls", mk(9)(430, 580), "2  how it PULLS air in", BLUE_T),
                                    (14, "hiccups", mk(14)(490, 340), "3  why you get HICCUPS", GOLD_T),
                                    (18, "warning", mk(18)(400, 520), "4  the WARNING signs", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 38, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    mag(2, (420, 375), p(420, 375), s.t("sheet"), MUSC, half=90, hold=1.4)
    g.label("DIAPHRAGM: chest | belly", p(420, 375), 170, st["free"] - 0.3, MUSC, 26)
    part("ABOVE: lungs + heart", p(330, 250), 250, s.t("above"), OXY, 24, z=1.9, hold=0.7)
    part("BELOW: liver + stomach", p(330, 440), 320, s.t("liver"), GOLD_T, 24, z=1.9, hold=0.7)
    close(s, mk(3)(460, 200))

    # ================= PARACHUTE  (p03)
    s = sc["parachute"]; p = mk(3)
    new(3, s.start)
    g.say("a DOME", LX, 140, 40, MUSC, s.t("dome") - 0.2)
    mag(3, (460, 200), p(460, 200), s.t("curves"), MUSC, half=90, hold=1.4)
    g.label("top curves UP under the lungs", p(460, 200), 230, st["free"] - 0.3, MUSC, 24)
    part("edges fan DOWN to the ribs", p(450, 520), 320, s.t("edges"), GOLD_T, 24, z=2.0, hold=0.9)
    close(s, mk(4)(470, 300))

    # ================= CENTRAL TENDON  (p04)
    s = sc["tendon"]; p = mk(4)
    new(4, s.start)
    g.say("seen from ABOVE", LX, 140, 32, PURPLE, s.t("above") - 0.2)
    part("outer ring: MUSCLE", p(200, 350), 210, s.t("ring"), MUSC, 26, z=2.0, hold=0.7)
    mag(4, (470, 300), p(470, 300), s.t("central"), GOLD_T, half=90, hold=1.6)
    g.label("CENTRAL TENDON", p(470, 300), 290, st["free"] - 0.3, GOLD_T, 28)
    g.say("contracts = pulls on the center", LX, 380, 24, BLUE_T, s.t("contracts") - 0.2)
    close(s, mk(5)(600, 380))

    # ================= ATTACHMENTS  (p05)
    s = sc["attach"]; p = mk(5)
    new(5, s.start)
    g.say("holds on in 3 PLACES", LX, 140, 32, MAROON, s.t("three") - 0.2)
    part("FRONT: tip of the breastbone", p(540, 310), 210, s.t("front"), GOLD_T, 22, z=2.0, hold=0.7)
    part("SIDES: lower 6 ribs", p(570, 430), 280, s.t("sides"), OXY, 24, z=2.0, hold=0.7)
    mag(5, (620, 570), p(620, 570), s.t("crura"), MUSC, half=90, hold=1.6)
    g.label("CRURA grip the spine", p(620, 570), 360, st["free"] - 0.3, MUSC, 26)
    close(s, mk(6)(385, 305))

    # ================= OPENINGS  (p06)
    s = sc["openings"]; p = mk(6)
    new(6, s.start)
    g.say("3 DOORS", LX, 140, 40, PURPLE, s.t("doors") - 0.2)
    mag(6, (385, 305), p(385, 305), s.t("vena"), PLEU, half=70, hold=1.4)
    g.label("INFERIOR VENA CAVA", p(385, 305), 220, st["free"] - 0.3, PLEU, 26)
    part("ESOPHAGUS (food pipe)", p(500, 340), 300, s.t("esophagus"), OXY, 24, z=2.3, hold=0.7)
    part("AORTA", p(485, 460), 380, s.t("aorta"), WARN, 28, z=2.3, hold=0.9)
    close(s, mk(7)(380, 150))

    # ================= PHRENIC  (p07)
    s = sc["phrenic"]; p = mk(7)
    new(7, s.start)
    g.say("PHRENIC NERVES", LX, 140, 38, NERVE, s.t("phrenic") - 0.2)
    mag(7, (380, 150), p(380, 150), s.t("neck"), NERVE, half=70, hold=1.4)
    g.label("from the NECK: C3, C4, C5", p(380, 150), 230, st["free"] - 0.3, NERVE, 24)
    part("down BESIDE the heart", p(520, 400), 310, s.t("beside"), OXY, 24, z=2.0, hold=0.7)
    g.say("C3, 4, 5 keeps the", LX, 400, 30, PURPLE, s.t("rhyme") + 0.6)
    g.say("DIAPHRAGM ALIVE", LX, 450, 36, PURPLE, s.t("alive") - 0.4)
    close(s, mk(8)(330, 370))

    # ================= RIGHT HIGHER  (p08)
    s = sc["right"]; p = mk(8)
    new(8, s.start)
    mag(8, (330, 370), p(330, 370), s.t("right"), MUSC, half=90, hold=1.4)
    g.label("RIGHT dome: HIGHER", p(330, 370), 160, st["free"] - 0.3, MUSC, 26)
    part("pushed up by the LIVER", p(330, 450), 240, s.t("liver"), GOLD_T, 24, z=2.0, hold=0.7)
    g.say("ANATOMY done", LX, 360, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 420, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(9)(430, 580))

    # ================= CONTRACT  (p09)
    s = sc["contract"]; p = mk(9)
    new(9, s.start)
    g.say("BREATHE IN = it CONTRACTS", LX, 140, 30, BLUE_T, s.t("contracts") - 0.2)
    mag(9, (430, 580), p(430, 580), s.t("flattens"), MUSC, half=100, hold=1.6)
    g.label("FLATTENS + moves DOWN", p(430, 580), 230, st["free"] - 0.3, MUSC, 26)
    part("chest TALLER, lungs bigger", p(330, 300), 310, s.t("taller"), OXY, 24, z=1.9, hold=0.7)
    g.say("quiet breathing: does MOST of the work", LX, 400, 22, PURPLE, s.t("quiet") - 0.2)
    close(s, mk(10)(230, 400))

    # ================= SYRINGE  (p10)
    s = sc["syringe"]; p = mk(10)
    new(10, s.start)
    g.say("like a SYRINGE", LX, 140, 38, BLUE_T, s.t("syringe") - 0.2)
    mag(10, (330, 380), p(330, 380), s.t("space"), BLUE_T, half=90, hold=1.4)
    g.label("change the SPACE inside", p(330, 380), 230, st["free"] - 0.3, BLUE_T, 24)
    g.say("more space: LOWER pressure, air IN", LX, 310, 22, GREEN_T, s.t("lower") - 0.2)
    part("less space: air pushed OUT", p(780, 110), 380, s.t("pushed"), MUSC, 22, z=2.0, hold=0.9)
    close(s, mk(11)(430, 500))

    # ================= RELAX  (p11)
    s = sc["relax"]; p = mk(11)
    new(11, s.start)
    g.say("BREATHE OUT = it RELAXES", LX, 140, 30, GREEN_T, s.t("relaxes") - 0.2)
    part("lungs RECOIL", p(330, 330), 220, s.t("recoil"), OXY, 26, z=1.9, hold=0.7)
    mag(11, (430, 500), p(430, 500), s.t("rises"), MUSC, half=100, hold=1.4)
    g.label("the dome RISES", p(430, 500), 300, st["free"] - 0.3, MUSC, 26)
    part("air flows OUT", p(500, 70), 380, s.t("flows"), BLUE_T, 24, z=2.0, hold=0.6)
    g.say("NO effort needed", LX, 460, 30, GREEN_T, s.t("effort") - 0.2)
    close(s, mk(12)(330, 370))

    # ================= BELLY  (p12)
    s = sc["belly"]; p = mk(12)
    new(12, s.start)
    g.say("why your BELLY moves", LX, 140, 34, MAROON, s.t("belly") - 0.2)
    mag(12, (330, 370), p(330, 370), s.t("presses"), MUSC, half=80, hold=1.6)
    g.label("organs pushed DOWN, belly RISES", p(330, 370), 240, st["free"] - 0.3, MUSC, 22)
    part("try it: hand on your belly", p(150, 330), 330, s.t("hand"), GREEN_T, 24, z=2.0, hold=0.9)
    close(s, mk(13)(420, 550))

    # ================= HELPERS  (p13)
    s = sc["helpers"]; p = mk(13)
    new(13, s.start)
    g.say("COUGH, SNEEZE, LAUGH, STRAIN", LX, 140, 26, PURPLE, s.t("cough") - 0.2)
    part("sneeze", p(620, 230), 220, s.t("sneeze"), BLUE_T, 26, z=2.0, hold=0.6)
    mag(13, (420, 550), p(420, 550), s.t("works"), MUSC, half=90, hold=1.6)
    g.label("+ BELLY MUSCLES", p(420, 550), 300, st["free"] - 0.3, MUSC, 26)
    g.say("raises the PRESSURE for a strong push", LX, 390, 22, GOLD_T, s.t("pressure") - 0.2)
    close(s, mk(14)(490, 340))

    # ================= HICCUP  (p14)
    s = sc["hiccup"]; p = mk(14)
    new(14, s.start)
    g.say("HICCUPS", LX, 140, 42, GOLD_T, s.t("hiccup") - 0.2)
    part("a sudden SPASM", p(520, 620), 220, s.t("spasm"), WARN, 26, z=2.0, hold=0.8)
    mag(14, (490, 340), p(490, 340), s.t("vocal"), GOLD_T, half=70, hold=1.6)
    g.label("VOCAL CORDS snap SHUT", p(490, 340), 300, st["free"] - 0.3, GOLD_T, 24)
    g.say("= the HIC sound", LX, 380, 30, MAROON, s.t("sound") - 0.2)
    g.say("most stop within MINUTES", LX, 450, 26, GREEN_T, s.t("stop") - 0.2)
    close(s, mk(15)(590, 360))

    # ================= HIATAL HERNIA  (p15)
    s = sc["hernia"]; p = mk(15)
    new(15, s.start)
    g.say("HIATAL HERNIA", LX, 140, 38, WARN, s.t("hernia") - 0.2)
    mag(15, (590, 360), p(590, 360), s.t("opening"), WARN, half=80, hold=1.6)
    g.label("stomach pushes UP into the chest", p(590, 360), 230, st["free"] - 0.3, WARN, 22)
    part("healthy", p(230, 150), 310, s.t("small"), GREEN_T, 24, z=2.0, hold=0.6)
    g.say("larger ones: HEARTBURN", LX, 390, 28, MAROON, s.t("heartburn") - 0.2)
    close(s, mk(16)(430, 200))

    # ================= PARALYSIS  (p16)
    s = sc["paralysis"]; p = mk(16)
    new(16, s.start)
    g.say("phrenic nerve INJURED", LX, 140, 32, WARN, s.t("injured") - 0.2)
    mag(16, (430, 200), p(430, 200), s.t("surgery"), NERVE, half=70, hold=1.4)
    g.label("nerve FADED", p(430, 200), 220, st["free"] - 0.3, NERVE, 26)
    part("one side goes LIMP", p(330, 470), 300, s.t("limp"), MUSC, 24, z=2.0, hold=0.7)
    part("lung can't FILL well", p(320, 300), 370, s.t("fill"), OXY, 24, z=1.9, hold=0.7)
    g.say("SHORT of breath, worse LYING DOWN", LX, 450, 22, WARN, s.t("short") - 0.2)
    close(s, mk(17)(620, 350))

    # ================= SHOULDER  (p17)
    s = sc["shoulder"]; p = mk(17)
    new(17, s.start)
    g.say("a STRANGE one", LX, 140, 34, PURPLE, s.t("strange") - 0.2)
    mag(17, (620, 350), p(620, 350), s.t("shoulder"), NERVE, half=80, hold=1.6)
    g.label("felt at the SHOULDER TIP", p(620, 350), 230, st["free"] - 0.3, NERVE, 24)
    part("same nerve roots in the NECK", p(500, 230), 310, s.t("neck"), NERVE, 22, z=2.0, hold=0.7)
    g.say("the brain MIXES up the signal", LX, 400, 24, MAROON, s.t("mixes") - 0.2)
    close(s, mk(18)(400, 520))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("hiccups for more than 2 DAYS", LX, 175, 22, BLUE_T, s.t("hiccups") - 0.2)
    g.say("heartburn OFTEN", LX, 215, 24, BLUE_T, s.t("heartburn") - 0.2)
    g.say("short of breath lying FLAT", LX, 255, 22, BLUE_T, s.t("lying") - 0.2)
    mag(18, (400, 520), p(400, 520), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 320, 38, WARN, s.t("emergency") - 0.2)
    g.say("SUDDEN severe chest / upper belly pain", LX, 375, 20, WARN, s.t("sudden") - 0.2)
    g.say("trouble breathing, getting WORSE", LX, 415, 22, WARN, s.t("trouble") - 0.2)
    g.say("chest PAIN or PRESSURE to arm/jaw", LX, 455, 22, WARN, s.t("pressure") - 0.2)
    g.say("severe pain + vomiting, can't swallow", LX, 495, 22, WARN, s.t("vomiting") - 0.2)
    g.say("call your local emergency number", LX, 560, 24, WARN, s.t("local") - 0.2)
    part("calling for help", p(540, 250), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(2)(420, 375))

    # ================= RECAP  (p02)
    s = sc["recap"]; p = mk(2)
    new(2, s.start)
    g.say("a DOME + central tendon", LX, 150, 26, MUSC, s.t("dome") - 0.2)
    g.say("3 doors: vena cava, esophagus, aorta", LX, 200, 22, PURPLE, s.t("doors") - 0.2)
    g.say("PHRENIC nerves: C3, 4, 5", LX, 250, 24, NERVE, s.t("phrenic") - 0.2)
    part("flattens = IN, relaxes = OUT", p(420, 375), 310, s.t("flattens"), BLUE_T, 22, z=2.0, hold=0.8)
    mag(2, (330, 250), p(330, 250), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: HEMOGLOBIN", LX, 560, 30, PURPLE, s.t("hemoglobin") - 0.3)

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
        p = mk(14)
        s = sc["case"]
        g.picture(shot(14), 0.0, 0.3)
        g.say("WHY HICCUPS?", LX, 200, 52, GOLD_T, 0.2)
        s = sc["answer"]
        zoom(p(520, 610), s.t("diaphragm") - 0.3, s.start + s.dur + 0.3, 2.2)
        g.label("DIAPHRAGM twitches", p(520, 610), 420, s.t("twitches") - 0.3, (200, 80, 90), 30)
        s = sc["why"]
        zoom(p(490, 340), s.t("vocal") - 0.4, s.start + s.dur + 0.3, 2.6)
        cv.glow(s.t("snap"), p(490, 340), 2.0, 60, (230, 170, 60))
        g.label("VOCAL CORDS SNAP SHUT", p(490, 340), 560, s.t("vocal") - 0.1, GOLD_T, 28)
        g.say("= HIC!", LX, 720, 48, WARN, s.t("hic") - 0.2)
        s = sc["loop"]
        g.say("why your SHOULDER?", LX, 820, 36, BLUE_T, s.t("shoulder") - 0.3)
    else:
        p = mk(17)
        s = sc["case"]
        g.picture(shot(17), 0.0, 0.3)
        g.say("SHOULDER PAIN?", LX, 200, 50, WARN, 0.2)
        zoom(p(620, 350), 0.6, s.start + s.dur + 0.3, 2.2)
        s = sc["answer"]
        g.picture(shot(7), s.t("diaphragm") - 0.4, 0.3)
        p = mk(7)
        zoom(p(380, 150), s.t("phrenic") - 0.3, s.start + s.dur + 0.3, 2.4)
        g.label("PHRENIC nerve from the NECK", p(380, 150), 420, s.t("phrenic") - 0.1, (200, 160, 30), 28)
        s = sc["why"]
        g.picture(shot(17), s.t("nerves") - 0.4, 0.3)
        p = mk(17)
        zoom(p(500, 230), s.t("nerves") - 0.2, s.t("irritated") - 0.3, 2.3)
        zoom(p(620, 350), s.t("irritated") - 0.3, s.start + s.dur + 0.3, 2.6)
        g.label("felt at the SHOULDER TIP", p(620, 350), 600, s.t("tip") - 0.4, (200, 160, 30), 28)
        s = sc["loop"]
        g.say("the RHYME?", LX, 820, 40, BLUE_T, s.t("rhyme") - 0.3)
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
