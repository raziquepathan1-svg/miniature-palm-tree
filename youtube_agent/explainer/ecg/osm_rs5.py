"""RS5: the trachea: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs5")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs5"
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
FILES = {1: "p01_hook", 2: "p02_neck", 3: "p03_front", 4: "p04_rings", 5: "p05_cross", 6: "p06_trachealis", 7: "p07_wall", 8: "p08_lining", 9: "p09_carina", 10: "p10_bronchi", 11: "p11_airflow", 12: "p12_trap", 13: "p13_escalator", 14: "p14_cough", 15: "p15_swallow", 16: "p16_croup", 17: "p17_smoke", 18: "p18_object"}
EID = "rs5"
SHORT_TITLES = {1: "Why Do Inhaled Peanuts End Up in the Right Lung?", 2: "Why Does Croup Make a Barking Cough?"}
SHORT_Q = {1: "Did you know your two lung tubes are not the same?", 2: "Has a child in your family ever had croup?"}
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

    VOICE = (230, 170, 60)
    MUCUS = (150, 170, 60)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    flow([p(x, y) for x, y in ((690, 110), (560, 230), (520, 350), (500, 450), (500, 570), (420, 620))], 0.3, s.t("meet"))
    mag(1, (510, 420), p(510, 420), s.t("ridges"), BLUE_T, half=90, hold=1.4)
    g.say("RINGS that never collapse", LX, 170, 34, BLUE_T, s.t("rings") - 0.2)
    g.say("THE TRACHEA", LX, 260, 48, PURPLE, s.t("trachea") - 0.2)
    g.say("your WINDPIPE", LX, 330, 34, MAROON, s.t("windpipe") - 0.2)
    for n, cue, nxt, label, col in ((4, "first", mk(4)(450, 350), "1  how it is BUILT", BLUE_T),
                                    (15, "soft", mk(15)(510, 440), "2  the SOFT back wall", FOOD),
                                    (13, "hairs", mk(13)(420, 380), "3  the dirt ESCALATOR", GREEN_T),
                                    (16, "warning", mk(16)(660, 380), "4  the WARNING sign", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 40, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    part("LARYNX (voice box)", p(570, 360), 180, s.t("larynx"), PURPLE, 28, z=2.0, hold=0.8)
    mag(2, (615, 520), p(615, 520), s.t("neck"), BLUE_T, half=90, hold=1.4)
    g.label("THE TRACHEA", p(615, 520), 270, st["free"] - 0.3, BLUE_T, 34)
    part("ESOPHAGUS behind", p(665, 470), 360, s.t("esophagus"), FOOD, 28, z=2.2, hold=0.8)
    part("SPINE", p(720, 420), 440, s.t("spine"), GOLD_T, 26, z=1.9, hold=0.6)
    part("SPLITS in the chest", p(610, 650), 520, s.t("splits"), GREEN_T, 28, z=2.1, hold=0.8)
    flow([p(x, y) for x, y in ((420, 200), (520, 260), (570, 360), (610, 480), (615, 600), (610, 660))], s.start + 0.5, s.start + s.dur - 0.8)
    close(s, p(450, 350))

    # ================= FRONT  (p03)
    s = sc["front"]; p = mk(3)
    new(3, s.start)
    g.say("a straight TUBE", LX, 140, 38, BLUE_T, s.t("straight") - 0.2)
    g.say("10-12 cm  (~4 inches) long", LX, 210, 28, PURPLE, s.t("ten") - 0.2)
    g.say("~2 cm (< 1 inch) wide", LX, 260, 28, PURPLE, s.t("two") - 0.2)
    part("hangs from the CRICOID", p(450, 195), 340, s.t("cricoid"), MAROON, 28, z=2.4, hold=1.0)
    mag(3, (450, 540), p(450, 540), s.t("bottom"), GREEN_T, half=90, hold=1.4)
    part("RIGHT main bronchus", p(340, 610), 440, s.t("right"), BLUE_T, 26, z=2.1, hold=0.7)
    g.label("LEFT main bronchus", p(580, 610), 510, s.t("lung") - 0.2, BLUE_T, 26)
    close(s, p(450, 350))

    # ================= RINGS  (p04)
    s = sc["rings"]; p = mk(4)
    new(4, s.start)
    g.say("16-20 CARTILAGE pieces", LX, 140, 34, BLUE_T, s.t("sixteen") - 0.2)
    part("HYALINE cartilage", p(450, 400), 220, s.t("hyaline"), BLUE_T, 28, z=2.0, hold=0.9)
    mag(4, (490, 90), p(490, 90), s.t("letter"), PURPLE, half=110, hold=1.6)
    g.say("shaped like a C", LX, 310, 34, PURPLE, s.t("letter") + 0.6)
    part("connective tissue BANDS", p(450, 290), 400, s.t("bands"), MAROON, 26, z=2.3, hold=1.0)
    g.say("lets it BEND + STRETCH", LX, 480, 28, GREEN_T, s.t("bend") - 0.2)
    close(s, p(450, 320))

    # ================= CROSS  (p05)
    s = sc["cross"]; p = mk(5)
    new(5, s.start)
    g.say("CUT straight across", LX, 140, 34, MAROON, s.t("cut") - 0.2)
    part("cartilage C: front + sides", p(220, 300), 220, s.t("front"), BLUE_T, 26, z=2.0, hold=0.9)
    g.say("airway always OPEN", LX, 300, 28, BLUE_T, s.t("open") - 0.2)
    mag(5, (450, 470), p(450, 470), s.t("back"), WARN, half=100, hold=1.6)
    g.label("the BACK is open", p(450, 470), 380, st["free"] - 0.3, WARN, 28)
    part("ESOPHAGUS right behind", p(450, 590), 470, s.t("esophagus"), FOOD, 26, z=2.1, hold=0.9)
    close(s, p(440, 330))

    # ================= TRACHEALIS  (p06)
    s = sc["trachealis"]; p = mk(6)
    new(6, s.start)
    g.say("from the BACK", LX, 140, 34, MAROON, s.t("turn") - 0.2)
    part("open ENDS of each C", p(385, 330), 220, s.t("ends"), BLUE_T, 26, z=2.3, hold=0.9)
    mag(6, (430, 380), p(430, 380), s.t("smooth"), WARN, half=90, hold=1.6)
    g.label("TRACHEALIS muscle", p(430, 380), 310, s.t("trachealis") + 0.2, WARN, 30)
    g.say("+ ELASTIC tissue", LX, 390, 28, PURPLE, s.t("elastic") - 0.2)
    g.say("SOFT back wall, full LENGTH", LX, 460, 26, GREEN_T, s.t("length") - 0.4)
    close(s, p(480, 240))

    # ================= WALL  (p07)
    s = sc["wall"]; p = mk(7)
    new(7, s.start)
    g.say("the WALL, layer by layer", LX, 140, 30, MAROON, s.t("zoom") - 0.2)
    part("MUCOSA (moist lining)", p(480, 240), 220, s.t("mucosa"), MAROON, 26, z=2.0, hold=0.9)
    mag(7, (425, 470), p(425, 470), s.t("glands"), GREEN_T, half=90, hold=1.4)
    g.label("SUBMUCOSA + mucus glands", p(425, 470), 300, st["free"] - 0.3, GREEN_T, 24)
    part("HYALINE CARTILAGE", p(220, 460), 380, s.t("thick"), BLUE_T, 26, z=2.0, hold=0.9)
    part("outer CONNECTIVE TISSUE", p(110, 360), 460, s.t("outside"), PURPLE, 24, z=2.2, hold=0.8)
    close(s, p(450, 240))

    # ================= LINING  (p08)
    s = sc["lining"]; p = mk(8)
    new(8, s.start)
    g.say("under the MICROSCOPE", LX, 140, 32, PURPLE, s.t("microscope") - 0.2)
    part("tall COLUMN cells", p(520, 420), 220, s.t("column"), MAROON, 26, z=2.0, hold=0.8)
    mag(8, (450, 240), p(450, 240), s.t("cilia"), BLUE_T, half=90, hold=1.4)
    g.label("CILIA (tiny hairs)", p(450, 240), 300, st["free"] - 0.3, BLUE_T, 28)
    part("GOBLET cells", p(300, 360), 380, s.t("goblet"), GREEN_T, 26, z=2.3, hold=0.9)
    g.say("sticky MUCUS film", LX, 460, 28, MUCUS, s.t("sticky") - 0.2)
    g.say("a moving CARPET", LX, 530, 30, PURPLE, s.t("carpet") - 0.2)
    wave([p(x, 240) for x in range(120, 880, 60)], s.t("carpet"), s.start + s.dur - 0.6, (150, 200, 230))
    close(s, p(450, 350))

    # ================= CARINA  (p09)
    s = sc["carina"]; p = mk(9)
    new(9, s.start)
    g.say("doctor's CAMERA view", LX, 140, 32, PURPLE, s.t("camera") - 0.2)
    part("cartilage RINGS", p(200, 400), 220, s.t("down"), BLUE_T, 26, z=1.9, hold=0.7)
    mag(9, (450, 360), p(450, 360), s.t("ridge"), WARN, half=80, hold=1.6)
    g.label("CARINA", p(450, 360), 310, s.t("carina") + 0.2, WARN, 36)
    g.say("very SENSITIVE", LX, 400, 30, WARN, s.t("sensitive") - 0.2)
    g.say("touch it -> COUGH", LX, 470, 30, MAROON, s.t("cough") - 0.2)
    for k in range(4):
        cv.glow(s.t("sensitive") + 0.9 * k, p(450, 360), 0.5, 60, (240, 100, 90))
    close(s, p(420, 320))

    # ================= BRONCHI  (p10)
    s = sc["bronchi"]; p = mk(10)
    new(10, s.start)
    g.say("NOT the same", LX, 140, 36, MAROON, s.t("same") - 0.2)
    mag(10, (330, 390), p(330, 390), s.t("wider"), BLUE_T, half=90, hold=1.6)
    g.label("RIGHT: wider, shorter, steeper", p(330, 390), 240, st["free"] - 0.3, BLUE_T, 24)
    part("LEFT: narrower, longer", p(530, 370), 330, s.t("left"), PURPLE, 24, z=2.1, hold=0.9)
    g.say("heart sits on the LEFT", LX, 410, 28, WARN, s.t("heart") - 0.2)
    g.say("ANATOMY done", LX, 520, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 580, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, p(460, 250))

    # ================= AIRFLOW  (p11)
    s = sc["airflow"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 1: A CLEAR PATH", LX, 140, 36, BLUE_T, s.t("job") - 0.2)
    part("from the LARYNX", p(450, 140), 220, s.t("larynx"), PURPLE, 26, z=2.1, hold=0.8)
    mag(11, (460, 420), p(460, 420), s.t("carina"), AIR, half=80, hold=1.4)
    g.label("splits at the CARINA", p(460, 420), 300, st["free"] - 0.3, AIR, 26)
    part("into BOTH lungs", p(330, 500), 380, s.t("both"), MAROON, 26, z=1.9, hold=0.8)
    g.say("rings keep it OPEN", LX, 470, 28, BLUE_T, s.t("rings") - 0.2)
    flow([p(x, y) for x, y in ((450, 90), (460, 250), (460, 400), (380, 460), (300, 520))], s.start + 0.5, s.start + s.dur - 0.6)
    flow([p(x, y) for x, y in ((450, 90), (460, 250), (460, 400), (540, 450), (620, 500))], s.start + 0.8, s.start + s.dur - 0.6)
    close(s, p(400, 300))

    # ================= TRAP  (p12)
    s = sc["trap"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 2: CLEANING THE AIR", LX, 140, 32, GREEN_T, s.t("job") - 0.2)
    part("DUST + smoke", p(300, 200), 220, s.t("dust"), GOLD_T, 26, z=2.3, hold=0.8)
    part("GERMS", p(590, 190), 300, s.t("germs"), WARN, 28, z=2.4, hold=0.8)
    mag(12, (420, 300), p(420, 300), s.t("stuck"), MUCUS, half=90, hold=1.4)
    g.label("STUCK in the mucus", p(420, 300), 380, st["free"] - 0.3, MUCUS, 28)
    close(s, p(420, 380))

    # ================= ESCALATOR  (p13)
    s = sc["escalator"]; p = mk(13)
    new(13, s.start)
    part("CILIA beat", p(420, 380), 140, s.t("cilia"), BLUE_T, 28, z=2.4, hold=1.0)
    g.say("in a WAVE, always UP", LX, 220, 30, BLUE_T, s.t("upward") - 0.4)
    mag(13, (300, 320), p(300, 320), s.t("carrying"), MUCUS, half=90, hold=1.4)
    g.say("MUCOCILIARY ESCALATOR", LX, 320, 30, GREEN_T, s.t("escalator") - 0.2)
    g.say("-> throat -> swallowed", LX, 400, 28, PURPLE, s.t("swallow") - 0.2)
    wave([p(x, 380 - (x - 100) * 0.28) for x in range(100, 860, 50)], s.t("wave"), s.start + s.dur - 0.6, (150, 200, 230))
    flow([p(x, y) for x, y in ((150, 340), (350, 280), (550, 220), (700, 170))], s.t("carrying"), s.start + s.dur - 0.5, MUCUS)
    close(s, p(460, 300))

    # ================= COUGH  (p14)
    s = sc["cough"]; p = mk(14)
    new(14, s.start)
    g.say("JOB 3: THE COUGH", LX, 140, 36, WARN, s.t("job") - 0.2)
    part("IRRITATED trachea", p(470, 450), 220, s.t("irritates"), WARN, 26, z=2.0, hold=0.8)
    mag(14, (470, 450), p(470, 450), s.t("trachealis"), WARN, half=90, hold=1.4)
    g.label("TRACHEALIS narrows the tube", p(470, 450), 300, st["free"] - 0.3, WARN, 24)
    part("mucus BLASTED up", p(500, 330), 380, s.t("blast"), MUCUS, 26, z=2.3, hold=0.9)
    flow([p(x, y) for x, y in ((470, 620), (470, 450), (480, 300), (470, 160), (460, 60))], s.t("fast"), s.start + s.dur - 0.4, AIR)
    close(s, p(500, 440))

    # ================= SWALLOW  (p15)
    s = sc["swallow"]; p = mk(15)
    new(15, s.start)
    g.say("why the back wall is SOFT", LX, 140, 30, MAROON, s.t("soft") - 0.2)
    part("FOOD ball", p(530, 440), 220, s.t("bite"), FOOD, 28, z=2.2, hold=0.9)
    part("ESOPHAGUS stretches", p(540, 560), 300, s.t("stretches"), FOOD, 26, z=2.0, hold=0.7)
    mag(15, (500, 440), p(500, 440), s.t("gives"), WARN, half=90, hold=1.6)
    g.label("soft wall GIVES WAY", p(495, 440), 380, st["free"] - 0.3, WARN, 26)
    part("cartilage keeps airway OPEN", p(440, 560), 460, s.t("front"), BLUE_T, 24, z=2.1, hold=0.9)
    close(s, p(660, 380))

    # ================= CROUP  (p16)
    s = sc["croup"]; p = mk(16)
    new(16, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.t("wrong") - 0.2)
    g.say("CROUP (young children)", LX, 210, 30, WARN, s.t("croup") - 0.2)
    part("NORMAL airway", p(240, 380), 290, s.t("virus"), BLUE_T, 26, z=2.0, hold=0.8)
    mag(16, (660, 380), p(660, 380), s.t("swell"), WARN, half=110, hold=1.6)
    g.label("SWOLLEN + narrow", p(660, 380), 370, st["free"] - 0.3, WARN, 28)
    g.say("BARKING cough", LX, 450, 30, MAROON, s.t("barking") - 0.2)
    g.say("HARSH high-pitched breath in", LX, 510, 26, MAROON, s.t("harsh") - 0.2)
    for k in range(5):
        cv.glow(s.t("swell") + 1.0 * k, p(660, 380), 0.5, 70, (240, 100, 90))
    close(s, p(690, 330))

    # ================= SMOKE  (p17)
    s = sc["smoke"]; p = mk(17)
    new(17, s.start)
    g.say("SMOKING harms it too", LX, 140, 34, WARN, s.t("smoking") - 0.2)
    part("HEALTHY cilia", p(250, 300), 220, s.t("tobacco"), BLUE_T, 26, z=2.1, hold=0.8)
    mag(17, (660, 340), p(660, 340), s.t("damages"), WARN, half=100, hold=1.6)
    g.label("DAMAGED cilia", p(560, 360), 300, st["free"] - 0.3, WARN, 26)
    part("THICK mucus", p(700, 310), 380, s.t("thick"), MUCUS, 26, z=2.3, hold=0.8)
    g.say("-> a LASTING cough", LX, 460, 30, MAROON, s.t("lasting") - 0.2)
    close(s, p(300, 470))

    # ================= OBJECT  (p18)
    s = sc["object"]; p = mk(18)
    new(18, s.start)
    g.say("something BREATHED IN", LX, 140, 32, WARN, s.t("small") - 0.2)
    mag(18, (300, 470), p(300, 470), s.t("peanut"), WARN, half=90, hold=1.6)
    g.label("stuck on the RIGHT", p(300, 470), 230, st["free"] - 0.3, WARN, 28)
    part("RIGHT: wider + steeper", p(370, 420), 310, s.t("wider"), BLUE_T, 24, z=2.1, hold=0.8)
    part("left: clear", p(600, 450), 380, s.t("inhaled"), GREEN_T, 24, z=1.9, hold=0.6)
    g.say("cough, WHEEZE, hard to breathe", LX, 460, 24, MAROON, s.t("wheezing") - 0.2)
    g.say("young CHILDREN most at risk", LX, 520, 26, WARN, s.t("children") - 0.2)
    close(s, p(500, 450))

    # ================= WARNING  (back to p01)
    s = sc["warning"]; p = mk(1)
    new(1, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("cough > 3 weeks", LX, 180, 26, BLUE_T, s.t("three") - 0.2)
    g.say("coughing up BLOOD", LX, 225, 24, BLUE_T, s.t("blood") - 0.2)
    g.say("cough + fever that stays", LX, 270, 24, BLUE_T, s.t("fever") - 0.2)
    mag(1, (500, 450), p(500, 450), s.t("emergency") - 0.4, WARN, half=90, hold=1.8)
    g.say("EMERGENCY", LX, 350, 38, WARN, s.t("emergency") - 0.2)
    g.say("can't breathe, speak or cough", LX, 405, 24, WARN, s.t("cannot") - 0.2)
    g.say("child: noisy breath at rest", LX, 450, 24, WARN, s.t("child") - 0.2)
    g.say("drooling, can't swallow", LX, 495, 24, WARN, s.t("drools") - 0.2)
    g.say("BLUE or gray lips/skin", LX, 540, 24, WARN, s.t("blue") - 0.2)
    g.say("call your local emergency number", LX, 610, 24, WARN, s.t("local") - 0.2)
    part("trachea", p(500, 450), 700, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, p(450, 350))

    # ================= RECAP  (p03)
    s = sc["recap"]; p = mk(3)
    new(3, s.start)
    part("C-shaped CARTILAGE rings", p(450, 330), 150, s.t("tube"), BLUE_T, 26, z=2.0, hold=0.8)
    g.say("SOFT muscle wall at the back", LX, 230, 24, WARN, s.t("soft") - 0.2)
    g.say("CILIA + MUCUS lining", LX, 285, 26, GREEN_T, s.t("cilia") - 0.2)
    g.say("keeps air FLOWING", LX, 340, 26, AIR, s.t("flowing") - 0.2)
    g.say("sweeps dirt OUT", LX, 390, 26, MUCUS, s.t("escalator") - 0.2)
    g.say("helps you COUGH", LX, 440, 26, WARN, s.t("cough") - 0.2)
    mag(3, (450, 560), p(450, 560), s.t("next"), BLUE_T, half=110, hold=1.4)
    g.say("NEXT: the BRONCHIAL TREE", LX, 620, 34, PURPLE, s.t("bronchial") - 0.3)
    flow([p(x, y) for x, y in ((450, 220), (450, 400), (450, 540), (340, 620))], s.t("next"), s.start + s.dur, AIR)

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
        p = mk(18)
        s = sc["case"]
        g.picture(shot(18), 0.0, 0.3)
        g.say("A PEANUT", LX, 200, 52, WARN, 0.2)
        g.say("why the RIGHT lung?", LX, 300, 40, MAROON, s.t("right") - 0.3)
        s = sc["answer"]
        g.say("windpipe -> TWO tubes", LX, 420, 32, BLUE_T, s.t("two") - 0.3)
        zoom(p(450, 380), s.t("two") - 0.4, s.t("right") - 0.2, 2.0)
        zoom(p(300, 470), s.t("right"), s.start + s.dur + 0.5, 2.6)
        g.label("RIGHT: wider + steeper", p(330, 450), 520, s.t("wider") - 0.2, BLUE_T, 32)
        for k in range(8):
            cv.glow(s.t("falls") + 0.9 * k, p(300, 470), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("left: narrow, sideways", LX, 640, 32, PURPLE, s.t("left") - 0.3)
        g.say("cough, WHEEZE, hard to breathe", LX, 720, 28, WARN, s.t("wheezing") - 0.3)
        zoom(p(600, 450), s.t("left") - 0.3, s.t("wheezing") - 0.5, 2.2)
        s = sc["loop"]
        g.say("a built-in ESCALATOR?", LX, 820, 36, GREEN_T, s.t("escalator") - 0.3)
    else:
        p = mk(16)
        s = sc["case"]
        g.picture(shot(16), 0.0, 0.3)
        g.say("CROUP", LX, 200, 56, WARN, 0.2)
        g.say("a BARKING cough?", LX, 290, 42, MAROON, s.t("barking") - 0.3)
        s = sc["answer"]
        g.say("a VIRUS", LX, 410, 40, WARN, s.t("virus") - 0.3)
        zoom(p(240, 380), s.t("virus") - 0.6, s.t("swell") - 0.2, 2.1)
        zoom(p(660, 380), s.t("swell"), s.start + s.dur + 1.0, 2.6)
        g.label("SWOLLEN + narrow", p(660, 380), 500, s.t("swell") + 0.6, WARN, 36)
        for k in range(8):
            cv.glow(s.t("swell") + 1.0 * k, p(660, 380), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("air squeezes through", LX, 610, 30, BLUE_T, s.t("narrow") - 0.3)
        g.say("noisy at rest, drooling, blue lips", LX, 680, 24, WARN, s.t("rest") - 0.3)
        g.say("= EMERGENCY", LX, 740, 36, WARN, s.t("emergency") - 0.3)
        s = sc["loop"]
        zoom(p(240, 380), s.start, s.start + s.dur - 0.5, 2.0)
        g.say("why is the back wall SOFT?", LX, 840, 30, PURPLE, s.t("soft") - 0.3)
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
