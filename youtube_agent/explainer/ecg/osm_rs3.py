"""RS3: the epiglottis: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs3")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs3"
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
FILES = {1: "p01_head", 2: "p02_close", 3: "p03_shape", 4: "p04_larynx", 5: "p05_cartilage", 6: "p06_bend", 7: "p07_vallecula",
         8: "p08_entrance", 9: "p09_lining", 10: "p10_breath", 11: "p11_swallow1", 12: "p12_swallow2", 13: "p13_cough", 14: "p14_epiglottitis",
         15: "p15_tripod", 16: "p16_hook"}
EID = "rs3"
SHORT_TITLES = {1: "Why Do You Cough When Food Goes the Wrong Way?", 2: "Why Would Someone Lean Forward to Breathe?"}
SHORT_Q = {1: "When did food last go down the wrong way for you?", 2: "Had you ever heard of epiglottitis before?"}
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

    # ================= HOOK + PREVIEW  (cold open, owner 19 Dec 2026: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(16)
    new(16, 0.0, 0.4)
    g.say("< 1 SECOND", LX, 170, 48, WARN, s.t("second") - 0.2)
    g.say("one wrong move -> LUNGS", LX, 250, 34, MAROON, s.t("lungs") - 0.2)
    flow([p(x, y) for x, y in ((150, 220), (300, 200), (450, 230), (510, 320), (490, 450), (470, 600))], 0.4, s.t("meet"))
    mag(16, (500, 390), p(500, 390), s.t("fails"), LEAF, half=90, hold=1.6)
    g.say("THE EPIGLOTTIS", LX, 400, 44, PURPLE, s.t("epiglottis") - 0.2)
    # preview: fast zoom-through cuts to the best moments of this video
    for n, cue, nxt, label, col in ((4, "first", mk(4)(580, 410), "1  how it is BUILT", BLUE_T),
                                    (12, "then", mk(12)(520, 430), "2  the LID it closes", GREEN_T),
                                    (13, "cough", mk(13)(560, 220), "3  the COUGH rescue", AIR),
                                    (15, "warning", mk(15)(530, 130), "4  the WARNING sign", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 40, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)                      # clean frame before the logo

    # ================= MAP  (p01)
    s = sc["map"]; p = mk(1)
    g.auto_zoom, _az = False, g.auto_zoom
    new(1, s.start)
    g.auto_zoom = _az
    part("behind the TONGUE", p(470, 455), 220, s.t("behind"), MAROON, 30, z=2.1, hold=1.2)
    mag(1, (475, 470), p(475, 470), s.t("epiglottis"), LEAF, half=80, hold=1.8)
    g.say("THE EPIGLOTTIS", LX, 330, 40, GREEN_T, s.t("epiglottis") + 1.0)
    g.say("airway: FORWARD", LX, 420, 30, BLUE_T, s.t("forward") - 0.2)
    g.say("food pipe: BACK", LX, 480, 30, FOOD, s.t("back") - 0.2)
    close(s, p(475, 470))

    # ================= CLOSE  (p02)
    s = sc["close"]; p = mk(2)
    new(2, s.start)
    part("TONGUE", p(300, 240), 200, s.t("tongue"), MAROON, 30, z=1.9, hold=1.0)
    part("LARYNX opening (air)", p(450, 430), 300, s.t("larynx"), BLUE_T, 30, z=2.2, hold=1.2)
    part("ESOPHAGUS (food)", p(575, 480), 400, s.t("esophagus"), FOOD, 30, z=2.2, hold=1.0)
    mag(2, (505, 140), p(505, 140), s.t("upright"), LEAF, half=90, hold=1.6)
    g.label("EPIGLOTTIS: open door", p(505, 140), 520, st["free"] - 0.3, GREEN_T, 30)
    flow([p(x, y) for x, y in ((560, 60), (540, 200), (480, 330), (460, 450), (470, 600))], s.t("upright"), s.start + s.dur - 1.0)
    close(s, p(505, 140))

    # ================= SHAPE  (p03)
    s = sc["shape"]; p = mk(3)
    new(3, s.start)
    g.say("LEAF shaped", LX, 150, 40, GREEN_T, s.t("leaf") - 0.2)
    part("free UPPER EDGE", p(245, 120), 250, s.t("upper"), GREEN_T, 30, z=2.2, hold=1.0)
    part("narrow STALK", p(245, 600), 350, s.t("stalk"), MAROON, 30, z=2.2, hold=1.0)
    part("FRONT: faces tongue", p(240, 300), 450, s.t("front"), MAROON, 28, z=1.9, hold=0.8)
    part("BACK: faces airway", p(620, 320), 530, s.t("back"), BLUE_T, 28, z=1.9, hold=0.8)
    mag(3, (580, 330), p(580, 330), s.t("membrane"), PURPLE, half=90, hold=1.6)
    g.say("moist MUCOUS MEMBRANE", LX, 640, 28, PURPLE, s.t("membrane") + 0.8)
    close(s, p(245, 600))

    # ================= ATTACH  (p04)
    s = sc["attach"]; p = mk(4)
    new(4, s.start)
    part("STALK attached here", p(580, 410), 200, s.t("attached"), GREEN_T, 30, z=2.4, hold=1.4)
    part("THYROID cartilage", p(450, 450), 300, s.t("thyroid"), BLUE_T, 30, z=1.9, hold=1.0)
    g.say("= ADAM'S APPLE", LX, 380, 30, BLUE_T, s.t("apple") - 0.2)
    part("CRICOID ring", p(480, 640), 470, s.t("cricoid"), PURPLE, 30, z=2.1, hold=1.0)
    mag(4, (550, 215), p(550, 215), s.t("hyoid"), GOLD_T, half=100, hold=1.6)
    g.label("HYOID BONE", p(550, 215), 580, st["free"] - 0.3, GOLD_T, 30)
    close(s, p(490, 130))

    # ================= CARTILAGE  (p05)
    s = sc["cartilage"]; p = mk(5)
    new(5, s.start)
    g.say("ELASTIC CARTILAGE", LX, 150, 40, PURPLE, s.t("elastic") - 0.2)
    part("cells in POCKETS", p(480, 320), 260, s.t("pockets"), MAROON, 30, z=2.4, hold=1.2)
    mag(5, (390, 470), p(390, 470), s.t("fibers"), PURPLE, half=110, hold=1.6)
    g.label("ELASTIC FIBERS", p(330, 450), 380, st["free"] - 0.3, PURPLE, 30)
    g.say("same as your OUTER EAR", LX, 500, 30, GREEN_T, s.t("ear") - 0.2)
    close(s, p(480, 320))

    # ================= BEND  (p06)
    s = sc["bend"]; p = mk(6)
    new(6, s.start)
    g.say("BENDS + SPRINGS BACK", LX, 150, 36, GREEN_T, s.t("bend") - 0.2)
    part("upright", p(230, 220), 260, s.t("watch"), GREEN_T, 30, z=2.0, hold=0.8)
    part("tips BACK + DOWN", p(650, 270), 360, s.t("tips"), MAROON, 30, z=2.2, hold=1.2)
    mag(6, (740, 190), p(740, 190), s.t("rises"), LEAF, half=90, hold=1.4)
    g.say("thousands of times a day", LX, 500, 28, PURPLE, s.t("thousands") - 0.2)
    for k in range(6):
        cv.glow(s.t("watch") + 1.2 * k, p(230, 220) if k % 2 == 0 else p(650, 270), 0.8, 90, (150, 220, 160))
    close(s, p(230, 220))

    # ================= VALLECULA  (p07)
    s = sc["vallecula"]; p = mk(7)
    new(7, s.start)
    part("TONGUE base", p(400, 170), 200, s.t("tongue"), MAROON, 30, z=1.9, hold=0.8)
    part("VALLECULAE (pockets)", p(560, 330), 300, s.t("valleculae"), FOOD, 30, z=2.4, hold=1.4)
    mag(7, (240, 330), p(240, 330), s.t("catch"), FOOD, half=80, hold=1.4)
    part("LARYNX opening", p(410, 480), 450, s.t("opening"), BLUE_T, 30, z=2.0, hold=0.8)
    part("VOCAL CORDS", p(460, 450), 540, s.t("cords"), PURPLE, 30, z=2.4, hold=1.0)
    close(s, p(400, 300))

    # ================= ENTRANCE  (p08)
    s = sc["entrance"]; p = mk(8)
    new(8, s.start)
    part("EPIGLOTTIS", p(400, 190), 200, s.t("side"), GREEN_T, 30, z=1.9, hold=0.8)
    part("ARYEPIGLOTTIC FOLD", p(620, 450), 300, s.t("aryepiglottic"), MAROON, 28, z=2.3, hold=1.2)
    g.say("RING around the airway", LX, 400, 30, PURPLE, s.t("ring") - 0.2)
    mag(8, (410, 440), p(410, 440), s.t("glottis"), BLUE_T, half=100, hold=1.6)
    g.label("GLOTTIS", p(410, 440), 520, st["free"] - 0.3, BLUE_T, 34)
    close(s, p(410, 440))

    # ================= LINING  (p09)
    s = sc["lining"]; p = mk(9)
    new(9, s.start)
    part("FRONT: flat LAYERS", p(250, 330), 200, s.t("flat"), MAROON, 30, z=2.2, hold=1.2)
    part("BACK: CILIA", p(670, 290), 300, s.t("cilia"), BLUE_T, 30, z=2.4, hold=1.2)
    mag(9, (770, 370), p(770, 370), s.t("mucus"), GREEN_T, half=90, hold=1.4)
    g.say("+ MUCUS traps dust", LX, 400, 30, GREEN_T, s.t("dust") - 0.2)
    g.say("ANATOMY done", LX, 560, 32, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 630, 38, PURPLE, s.t("physiology") - 0.2)
    wave([p(x, 290) for x in range(510, 840, 40)], s.t("cilia"), s.start + s.dur - 1.0)
    close(s, p(670, 380))

    # ================= BREATHING  (p10)
    s = sc["breathing"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 1: LET AIR IN", LX, 140, 38, BLUE_T, s.t("job") - 0.2)
    part("epiglottis UPRIGHT", p(470, 430), 250, s.t("upright"), GREEN_T, 30, z=2.3, hold=1.2)
    mag(10, (460, 520), p(460, 520), s.t("larynx"), AIR, half=100, hold=1.4)
    g.say("-> LARYNX -> TRACHEA", LX, 380, 30, BLUE_T, s.t("trachea") - 0.2)
    g.say("~20,000 breaths a day", LX, 460, 30, PURPLE, s.t("twenty") - 0.2)
    flow([p(x, y) for x, y in ((120, 290), (260, 240), (400, 230), (470, 280), (490, 400), (480, 520), (490, 630))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(470, 430))

    # ================= SWALLOW 1  (p11)
    s = sc["swallow"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 2: PROTECT THE AIRWAY", LX, 140, 32, FOOD, s.t("job") - 0.2)
    part("food ball pushed BACK", p(430, 280), 230, s.t("pushes"), FOOD, 28, z=2.1, hold=1.0)
    g.say("starts a REFLEX", LX, 320, 30, PURPLE, s.t("reflex") - 0.2)
    part("LARYNX lifts UP + FORWARD", p(370, 540), 400, s.t("lifts"), BLUE_T, 28, z=2.3, hold=1.2)
    mag(11, (380, 450), p(380, 450), s.t("feel"), BLUE_T, half=100, hold=1.6)
    g.say("feel it: swallow now", LX, 560, 30, GREEN_T, s.t("fingers") - 0.2)
    flow([p(x, y) for x, y in ((520, 300), (460, 290), (410, 320), (390, 420))], s.start + 0.5, s.start + s.dur - 1.0, FOOD)
    close(s, p(380, 450))

    # ================= SWALLOW 2  (p12)
    s = sc["swallow2"]; p = mk(12)
    new(12, s.start)
    part("EPIGLOTTIS swings DOWN", p(520, 430), 200, s.t("swings"), GREEN_T, 28, z=2.5, hold=1.4)
    g.say("like a LID", LX, 300, 34, GREEN_T, s.t("lid") - 0.2)
    part("VOCAL CORDS close", p(450, 545), 380, s.t("cords"), BLUE_T, 28, z=2.3, hold=1.0)
    g.say("breathing PAUSES", LX, 460, 30, WARN, s.t("pauses") - 0.2)
    mag(12, (530, 470), p(530, 470), s.t("slides"), FOOD, half=100, hold=1.6)
    g.say("-> ESOPHAGUS", LX, 560, 32, FOOD, s.t("esophagus") - 0.2)
    g.say("lid OPENS, you breathe", LX, 640, 30, BLUE_T, s.t("opens") - 0.2)
    flow([p(x, y) for x, y in ((500, 320), (520, 400), (540, 480), (550, 600))], s.t("slides"), s.start + s.dur - 1.0, FOOD)
    close(s, p(520, 430))

    # ================= COUGH  (p13)
    s = sc["cough"]; p = mk(13)
    new(13, s.start)
    part("a CRUMB slips past", p(440, 295), 200, s.t("crumb"), FOOD, 28, z=2.4, hold=1.2)
    g.say("lining: very SENSITIVE", LX, 300, 30, WARN, s.t("sensitive") - 0.2)
    g.say("COUGH REFLEX", LX, 380, 38, WARN, s.t("cough") - 0.2)
    part("vocal cords CLOSE", p(440, 410), 470, s.t("close"), BLUE_T, 28, z=2.2, hold=1.0)
    mag(13, (560, 220), p(560, 220), s.t("burst"), AIR, half=110, hold=1.6)
    g.say("BLAST of air -> out", LX, 570, 32, BLUE_T, s.t("blasts") - 0.2)
    for k in range(6):
        cv.glow(s.t("crumb") + 1.0 * k, p(440, 295), 0.5, 70, (240, 90, 90))
    flow([p(x, y) for x, y in ((390, 620), (410, 480), (450, 350), (520, 250), (620, 150))], s.t("burst"), s.start + s.dur - 1.0, AIR)
    close(s, p(440, 295))

    # ================= EPIGLOTTITIS  (p14)
    s = sc["epiglottitis"]; p = mk(14)
    new(14, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.start + 0.3)
    part("NORMAL epiglottis", p(470, 280), 230, s.t("epiglottitis"), BLUE_T, 28, z=2.1, hold=1.0)
    part("EPIGLOTTITIS: swollen", p(485, 560), 330, s.t("swells"), WARN, 28, z=2.5, hold=1.4)
    mag(14, (485, 560), p(485, 560), s.t("block"), WARN, half=70, hold=1.6)
    g.say("past: CHILDREN (Hib)", LX, 470, 28, MAROON, s.t("hib") - 0.2)
    g.say("Hib VACCINE -> rare in kids", LX, 530, 28, GREEN_T, s.t("vaccine") - 0.2)
    g.say("now more in ADULTS", LX, 590, 28, PURPLE, s.t("adults") - 0.2)
    for k in range(5):
        cv.glow(s.t("swells") + 1.2 * k, p(485, 560), 0.6, 80, (240, 100, 90))
    close(s, p(485, 560))

    # ================= TRIPOD  (p15)
    s = sc["tripod"]; p = mk(15)
    new(15, s.start)
    g.say("SIGNS COME ON FAST", LX, 140, 36, WARN, s.t("fast") - 0.2)
    g.say("severe sore throat, fever", LX, 210, 26, MAROON, s.t("severe") - 0.2)
    g.say("painful swallowing, DROOLING", LX, 260, 26, MAROON, s.t("drooling") - 0.2)
    g.say("MUFFLED voice", LX, 310, 26, MAROON, s.t("muffled") - 0.2)
    g.say("high-pitched breathing in", LX, 360, 26, MAROON, s.t("pitched") - 0.2)
    part("sits up, LEANS FORWARD", p(450, 280), 460, s.t("lean"), BLUE_T, 28, z=2.0, hold=1.2)
    mag(15, (530, 130), p(530, 130), s.t("easier"), BLUE_T, half=80, hold=1.4)
    g.say("MEDICAL EMERGENCY", LX, 600, 40, WARN, s.t("emergency") - 0.2)
    close(s, p(530, 130))

    # ================= WARNING  (back to the close view)
    s = sc["warning"]; p = mk(2)
    new(2, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("often cough/choke when eating", LX, 180, 24, BLUE_T, s.t("often") - 0.2)
    g.say("food feels STUCK", LX, 225, 24, BLUE_T, s.t("stuck") - 0.2)
    g.say("painful swallowing > few days", LX, 270, 24, BLUE_T, s.t("painful") - 0.2)
    mag(2, (505, 140), p(505, 140), s.t("emergency") - 0.4, WARN, half=90, hold=1.8)
    g.say("EMERGENCY", LX, 360, 38, WARN, s.t("emergency") - 0.2)
    g.say("drooling + can't swallow", LX, 420, 26, WARN, s.t("drooling") - 0.2)
    g.say("muffled voice / noisy breathing", LX, 470, 26, WARN, s.t("muffled") - 0.2)
    g.say("CHOKING: can't speak/cough/breathe", LX, 520, 24, WARN, s.t("choking") - 0.2)
    g.say("call your local emergency number", LX, 600, 24, WARN, s.t("local") - 0.2)
    part("epiglottis + airway", p(450, 430), 700, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, p(505, 140))

    # ================= RECAP  (p16)
    s = sc["recap"]; p = mk(16)
    new(16, s.start)
    part("ELASTIC CARTILAGE leaf", p(500, 390), 150, s.t("elastic"), GREEN_T, 26, z=2.2, hold=1.0)
    g.say("attached to THYROID cartilage", LX, 230, 24, BLUE_T, s.t("thyroid") - 0.2)
    g.say("OPEN for breathing", LX, 290, 26, BLUE_T, s.t("open") - 0.2)
    g.say("LID when you swallow", LX, 340, 26, FOOD, s.t("lid") - 0.2)
    mag(16, (500, 390), p(500, 390), s.t("cough"), LEAF, half=90, hold=1.4)
    g.say("backup: your COUGH", LX, 410, 28, WARN, s.t("cough") + 0.8)
    g.say("NEXT: the LARYNX", LX, 620, 38, PURPLE, s.t("larynx") - 0.3)
    g.say("your voice box", LX, 690, 28, MAROON, s.t("voice") - 0.3)
    flow([p(x, y) for x, y in ((150, 220), (300, 200), (450, 230), (510, 320), (490, 450), (470, 600))], s.t("larynx"), s.start + s.dur)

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
        p = mk(13)
        s = sc["case"]
        g.picture(shot(13), 0.0, 0.3)
        g.say("WRONG WAY?", LX, 200, 52, WARN, 0.2)
        g.say("why so HARD?", LX, 300, 44, MAROON, s.t("hard") - 0.3)
        s = sc["answer"]
        g.say("EPIGLOTTIS = lid", LX, 420, 36, GREEN_T, s.t("epiglottis") - 0.3)
        zoom(p(440, 295), s.t("crumb") - 0.6, s.start + s.dur + 2.0, 2.5)
        g.label("a CRUMB slips past", p(440, 295), 520, s.t("crumb") + 0.6, WARN, 34)
        for k in range(10):
            cv.glow(s.t("crumb") + 0.9 * k, p(440, 295), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("COUGH REFLEX", LX, 640, 44, WARN, s.t("cough") - 0.3)
        zoom(p(560, 220), s.t("burst") - 0.3, s.start + s.dur - 0.3, 2.2)
        s = sc["loop"]
        g.say("special CARTILAGE?", LX, 780, 38, PURPLE, s.t("cartilage") - 0.3)
    else:
        p = mk(14)
        s = sc["case"]
        g.picture(shot(14), 0.0, 0.3)
        g.say("LEANING FORWARD", LX, 200, 46, WARN, 0.2)
        g.say("just to BREATHE?", LX, 290, 42, MAROON, s.t("breathe") - 0.3)
        s = sc["answer"]
        g.say("EPIGLOTTITIS", LX, 410, 44, WARN, s.t("epiglottitis") - 0.3)
        zoom(p(470, 280), s.t("flap") - 0.6, s.t("swells") - 0.2, 2.1)
        zoom(p(485, 560), s.t("swells"), s.start + s.dur + 1.0, 2.6)
        g.label("SWOLLEN", p(485, 560), 500, s.t("swells") + 0.6, WARN, 38)
        for k in range(8):
            cv.glow(s.t("swells") + 1.0 * k, p(485, 560), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("drooling - muffled voice", LX, 610, 30, MAROON, s.t("drooling") - 0.3)
        g.say("CALL EMERGENCY", LX, 690, 40, WARN, s.t("emergency") - 0.3)
        s = sc["loop"]
        zoom(p(470, 280), s.start, s.start + s.dur - 0.5, 1.9)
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
