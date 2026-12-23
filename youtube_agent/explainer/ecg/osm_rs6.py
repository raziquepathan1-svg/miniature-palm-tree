"""RS6: the bronchial tree: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs6")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs6"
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
FILES = {1: "p01_hook", 2: "p02_tree", 3: "p03_carina", 4: "p04_lobar", 5: "p05_segmental", 6: "p06_cartilage", 7: "p07_bronchiole", 8: "p08_terminal", 9: "p09_zones", 10: "p10_branches", 11: "p11_lining", 12: "p12_muscle", 13: "p13_airflow", 14: "p14_asthma", 15: "p15_inhaler", 16: "p16_bronchitis", 17: "p17_vessels", 18: "p18_alveoli"}
EID = "rs6"
SHORT_TITLES = {1: "What Happens Inside Your Airways in Asthma?", 2: "How Many Times Does Your Windpipe Split?"}
SHORT_Q = {1: "Do you or someone you love have asthma?", 2: "Did you guess more or fewer than 23 splits?"}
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
    flow([p(x, y) for x, y in ((450, 290), (450, 380), (450, 470), (400, 530), (350, 600))], 0.3, s.t("bronchial"))
    flow([p(x, y) for x, y in ((450, 290), (450, 380), (450, 470), (500, 530), (540, 600))], 0.6, s.t("bronchial"))
    mag(1, (450, 500), p(450, 500), s.t("splits"), BLUE_T, half=90, hold=1.4)
    g.say("an UPSIDE-DOWN TREE", LX, 170, 34, BLUE_T, s.t("upside") - 0.2)
    g.say("THE BRONCHIAL TREE", LX, 260, 44, PURPLE, s.t("bronchial") - 0.2)
    for n, cue, nxt, label, col in ((10, "first", mk(10)(430, 240), "1  how it BRANCHES", BLUE_T),
                                    (12, "muscles", mk(12)(680, 370), "2  the SQUEEZING muscles", WARN),
                                    (14, "asthma", mk(14)(680, 370), "3  inside ASTHMA", MAROON),
                                    (16, "warning", mk(16)(450, 330), "4  the WARNING signs", WARN)):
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
    part("TRACHEA = the trunk", p(450, 130), 180, s.t("trunk"), PURPLE, 28, z=2.2, hold=0.8)
    mag(2, (450, 290), p(450, 290), s.t("splits"), BLUE_T, half=90, hold=1.4)
    g.label("2 MAIN BRONCHI", p(450, 300), 270, st["free"] - 0.3, BLUE_T, 30)
    part("BRONCHIOLES", p(220, 520), 360, s.t("bronchioles"), GREEN_T, 28, z=2.0, hold=0.8)
    flow([p(x, y) for x, y in ((450, 60), (450, 200), (450, 290), (380, 330), (300, 420), (220, 520))], s.start + 0.5, s.start + s.dur - 0.6)
    flow([p(x, y) for x, y in ((450, 60), (450, 200), (450, 290), (530, 330), (600, 420), (680, 520))], s.start + 0.8, s.start + s.dur - 0.6)
    close(s, mk(3)(430, 420))

    # ================= CARINA  (p03)
    s = sc["carina"]; p = mk(3)
    new(3, s.start)
    g.say("start at the SPLIT", LX, 140, 32, MAROON, s.t("start") - 0.2)
    mag(3, (430, 420), p(430, 420), s.t("split"), WARN, half=80, hold=1.4)
    part("RIGHT: wider, shorter, steeper", p(280, 520), 240, s.t("right"), BLUE_T, 24, z=2.1, hold=0.8)
    part("LEFT: narrower, longer", p(600, 520), 320, s.t("left"), PURPLE, 24, z=2.1, hold=0.8)
    g.say("runs past the HEART", LX, 400, 28, WARN, s.t("heart") - 0.2)
    part("cartilage RINGS", p(420, 200), 480, s.t("rings"), BLUE_T, 26, z=2.0, hold=0.7)
    close(s, mk(4)(330, 380))

    # ================= LOBAR  (p04)
    s = sc["lobar"]; p = mk(4)
    new(4, s.start)
    g.say("LOBAR bronchi: 1 per lobe", LX, 140, 30, MAROON, s.t("lobar") - 0.2)
    part("RIGHT lung: 3 lobes", p(250, 450), 230, s.t("three"), GOLD_T, 26, z=2.0, hold=0.9)
    mag(4, (330, 380), p(330, 380), s.t("gets"), BLUE_T, half=100, hold=1.4)
    g.label("3 lobar bronchi", p(330, 380), 300, st["free"] - 0.3, BLUE_T, 26)
    part("LEFT lung: 2 lobes", p(650, 450), 380, s.t("only"), PURPLE, 26, z=2.0, hold=0.8)
    g.say("room for the HEART", LX, 460, 28, WARN, s.t("heart") - 0.2)
    close(s, mk(5)(500, 380))

    # ================= SEGMENTS  (p05)
    s = sc["segments"]; p = mk(5)
    new(5, s.start)
    g.say("SEGMENTAL bronchi", LX, 140, 32, PURPLE, s.t("segmental") - 0.2)
    mag(5, (520, 450), p(520, 450), s.t("section"), GREEN_T, half=100, hold=1.6)
    g.label("a BRONCHOPULMONARY SEGMENT", p(520, 450), 220, st["free"] - 0.3, GREEN_T, 22)
    g.say("RIGHT lung: 10 segments", LX, 300, 28, BLUE_T, s.t("ten") - 0.2)
    part("own AIRWAY + BLOOD supply", p(600, 250), 380, s.t("airway"), OXY, 24, z=2.2, hold=0.8)
    g.say("like separate ROOMS", LX, 460, 28, MAROON, s.t("rooms") - 0.2)
    g.say("one can be REMOVED", LX, 530, 28, WARN, s.t("remove") - 0.2)
    close(s, mk(10)(430, 240))

    # ================= BRANCHES  (p10)
    s = sc["branches"]; p = mk(10)
    new(10, s.start)
    g.say("about 23 SPLITS", LX, 150, 40, BLUE_T, s.t("twenty") - 0.2)
    part("1 -> 2", p(430, 240), 240, s.t("two"), PURPLE, 30, z=2.2, hold=0.8)
    mag(10, (300, 420), p(300, 420), s.t("four"), BLUE_T, half=100, hold=1.4)
    g.say("2 -> 4 -> 8 -> ...", LX, 330, 32, PURPLE, s.t("eight") - 0.2)
    part("countless TWIGS", p(200, 600), 420, s.t("countless"), GREEN_T, 28, z=2.0, hold=0.8)
    flow([p(x, y) for x, y in ((430, 80), (430, 240), (330, 330), (280, 450), (220, 600))], s.start + 0.5, s.start + s.dur - 0.6)
    flow([p(x, y) for x, y in ((430, 80), (430, 240), (540, 330), (600, 450), (680, 600))], s.start + 0.8, s.start + s.dur - 0.6)
    close(s, mk(6)(500, 380))

    # ================= CARTILAGE  (p06)
    s = sc["cartilage"]; p = mk(6)
    new(6, s.start)
    g.say("the WALLS change", LX, 140, 34, MAROON, s.t("walls") - 0.2)
    mag(6, (180, 320), p(180, 320), s.t("break"), BLUE_T, half=90, hold=1.4)
    g.label("cartilage PLATES", p(180, 320), 230, st["free"] - 0.3, BLUE_T, 28)
    part("SMOOTH MUSCLE layer", p(620, 300), 320, s.t("smooth"), WARN, 26, z=2.3, hold=0.9)
    part("moist LINING (mucus)", p(520, 420), 400, s.t("lining"), MUCUS, 26, z=2.0, hold=0.8)
    close(s, mk(11)(200, 300))

    # ================= LINING  (p11)
    s = sc["lining"]; p = mk(11)
    new(11, s.start)
    g.say("under the MICROSCOPE", LX, 140, 32, PURPLE, s.t("microscope") - 0.2)
    mag(11, (200, 250), p(200, 250), s.t("cilia"), BLUE_T, half=80, hold=1.2)
    g.label("tall cells + CILIA", p(200, 250), 220, st["free"] - 0.3, BLUE_T, 26)
    part("GOBLET cells (mucus)", p(270, 330), 290, s.t("goblet"), MUCUS, 24, z=2.3, hold=0.8)
    part("deeper: SHORTER cells", p(490, 400), 360, s.t("deeper"), MAROON, 24, z=2.1, hold=0.8)
    part("CLUB cells", p(800, 385), 430, s.t("club"), GREEN_T, 28, z=2.3, hold=0.9)
    wave([p(x, 250) for x in range(80, 340, 40)], s.t("cleaning"), s.t("deeper"), (150, 200, 230))
    close(s, mk(7)(380, 300))

    # ================= BRONCHIOLE  (p07)
    s = sc["bronchiole"]; p = mk(7)
    new(7, s.start)
    g.say("~1 mm wide", LX, 140, 34, BLUE_T, s.t("one") - 0.2)
    part("BRONCHIOLES", p(380, 300), 220, s.t("bronchioles"), PURPLE, 30, z=2.0, hold=0.8)
    g.say("NO cartilage", LX, 300, 32, WARN, s.t("cartilage") - 0.2)
    mag(7, (590, 450), p(590, 450), s.t("wrapped"), WARN, half=90, hold=1.6)
    g.label("SMOOTH MUSCLE wrap", p(590, 450), 380, st["free"] - 0.3, WARN, 26)
    g.say("WIDER or NARROWER", LX, 460, 30, GREEN_T, s.t("wider") - 0.2)
    close(s, mk(8)(250, 180))

    # ================= TERMINAL  (p08)
    s = sc["terminal"]; p = mk(8)
    new(8, s.start)
    part("TERMINAL bronchiole", p(230, 180), 140, s.t("terminal"), PURPLE, 26, z=2.2, hold=0.8)
    g.say("1,000+ in each lung", LX, 210, 28, BLUE_T, s.t("thousand") - 0.2)
    part("RESPIRATORY bronchiole", p(310, 320), 280, s.t("respiratory"), GREEN_T, 24, z=2.3, hold=0.7)
    part("ALVEOLAR duct", p(450, 280), 350, s.t("ducts"), GOLD_T, 24, z=2.2, hold=0.7)
    mag(8, (620, 500), p(620, 500), s.t("alveoli"), OXY, half=100, hold=1.4)
    g.label("ALVEOLI (air sacs)", p(620, 500), 420, st["free"] - 0.3, OXY, 28)
    g.say("wrapped in BLOOD vessels", LX, 500, 26, DEOXY, s.t("blood") - 0.2)
    flow([p(x, y) for x, y in ((150, 130), (250, 180), (400, 250), (480, 290), (600, 450))], s.start + 0.5, s.start + s.dur - 0.6)
    close(s, mk(9)(390, 200))

    # ================= ZONES  (p09)
    s = sc["zones"]; p = mk(9)
    new(9, s.start)
    g.say("TWO ZONES", LX, 130, 40, PURPLE, s.t("zones") - 0.2)
    part("CONDUCTING zone", p(390, 250), 200, s.t("conducting"), BLUE_T, 28, z=2.0, hold=0.8)
    g.say("moves, WARMS, moistens, cleans", LX, 260, 24, BLUE_T, s.t("warms") - 0.2)
    g.say("~150 mL = DEAD SPACE", LX, 320, 28, GOLD_T, s.t("dead") - 0.2)
    mag(9, (700, 560), p(700, 560), s.t("respiratory"), OXY, half=100, hold=1.4)
    g.label("RESPIRATORY zone", p(700, 560), 390, st["free"] - 0.3, OXY, 28)
    g.say("ANATOMY done", LX, 500, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 560, 36, PURPLE, s.t("physiology") - 0.2)
    flow([p(x, y) for x, y in ((390, 60), (390, 220), (480, 300), (600, 420), (680, 520))], s.start + 0.5, s.start + s.dur - 0.6)
    close(s, mk(12)(280, 370))

    # ================= MUSCLE  (p12)
    s = sc["muscle"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 1: CONTROL THE AIRFLOW", LX, 140, 30, BLUE_T, s.t("job") - 0.2)
    g.say("works like a DRAWSTRING", LX, 210, 28, MAROON, s.t("drawstring") - 0.2)
    part("RELAXED: wide open", p(280, 370), 280, s.t("relaxes"), BLUE_T, 26, z=2.0, hold=0.9)
    g.say("BRONCHODILATION (fight or flight)", LX, 350, 22, GREEN_T, s.t("bronchodilation") - 0.2)
    mag(12, (680, 370), p(680, 370), s.t("tightens"), WARN, half=110, hold=1.6)
    g.label("TIGHT: narrow", p(680, 370), 430, st["free"] - 0.3, WARN, 26)
    g.say("BRONCHOCONSTRICTION (rest + digest)", LX, 500, 22, WARN, s.t("bronchoconstriction") - 0.2)
    close(s, mk(13)(430, 150))

    # ================= AIRFLOW  (p13)
    s = sc["airflow"]; p = mk(13)
    new(13, s.start)
    g.say("JOB 2: SLOW THE AIR", LX, 140, 34, BLUE_T, s.t("job") - 0.2)
    g.say("total space gets BIGGER", LX, 210, 26, PURPLE, s.t("bigger") - 0.2)
    part("FAST in the trachea", p(430, 150), 280, s.t("rushes"), AIR, 26, z=2.2, hold=0.8)
    mag(13, (300, 380), p(300, 380), s.t("slows"), AIR, half=100, hold=1.4)
    g.label("SLOWER and slower", p(300, 380), 350, st["free"] - 0.3, AIR, 26)
    part("GENTLE at the air sacs", p(160, 560), 420, s.t("gently"), GREEN_T, 26, z=2.0, hold=0.8)
    flow([p(x, y) for x, y in ((430, 70), (430, 200), (430, 280))], s.start + 0.4, s.start + s.dur - 0.5, AIR, period=0.5)
    flow([p(x, y) for x, y in ((430, 280), (320, 360), (250, 450), (180, 560))], s.start + 0.6, s.start + s.dur - 0.5, AIR, period=2.2)
    flow([p(x, y) for x, y in ((430, 280), (560, 360), (620, 450), (700, 560))], s.start + 0.9, s.start + s.dur - 0.5, AIR, period=2.2)
    close(s, mk(17)(420, 250))

    # ================= VESSELS  (p17)
    s = sc["vessels"]; p = mk(17)
    new(17, s.start)
    g.say("JOB 3: TEAM UP WITH BLOOD", LX, 140, 30, OXY, s.t("job") - 0.2)
    part("PULMONARY ARTERY", p(420, 250), 220, s.t("pulmonary"), DEOXY, 26, z=2.2, hold=0.9)
    part("AIRWAY right beside it", p(300, 250), 300, s.t("beside"), BLUE_T, 24, z=2.2, hold=0.7)
    mag(17, (680, 460), p(680, 460), s.t("capillaries"), OXY, half=100, hold=1.6)
    g.label("CAPILLARY net on the air sacs", p(680, 460), 380, st["free"] - 0.3, OXY, 22)
    g.say("the thinnest WALL between", LX, 460, 26, PURPLE, s.t("thinnest") - 0.2)
    flow([p(x, y) for x, y in ((340, 90), (400, 230), (480, 330), (560, 420), (660, 480))], s.start + 0.5, s.start + s.dur - 0.6, DEOXY)
    close(s, mk(14)(270, 380))

    # ================= ASTHMA  (p14)
    s = sc["asthma"]; p = mk(14)
    new(14, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.t("wrong") - 0.2)
    g.say("ASTHMA", LX, 210, 40, WARN, s.t("asthma") - 0.2)
    part("HEALTHY airway", p(270, 380), 290, s.t("flare"), BLUE_T, 26, z=2.0, hold=0.8)
    mag(14, (680, 370), p(680, 370), s.t("swells"), WARN, half=110, hold=1.6)
    g.label("SWOLLEN + TIGHT", p(680, 370), 360, st["free"] - 0.3, WARN, 28)
    part("extra MUCUS", p(690, 390), 430, s.t("mucus"), MUCUS, 26, z=2.6, hold=0.8)
    g.say("WHEEZE, cough, tight chest", LX, 510, 24, MAROON, s.t("wheezing") - 0.2)
    for k in range(5):
        cv.glow(s.t("swells") + 1.0 * k, p(680, 370), 0.5, 70, (240, 100, 90))
    close(s, mk(15)(640, 280))

    # ================= INHALER  (p15)
    s = sc["inhaler"]; p = mk(15)
    new(15, s.start)
    part("QUICK-RELIEF inhaler", p(640, 280), 140, s.t("quick"), BLUE_T, 28, z=2.2, hold=0.9)
    g.say("prescribed by a DOCTOR", LX, 210, 26, MAROON, s.t("prescribed") - 0.2)
    mag(15, (450, 560), p(450, 560), s.t("relaxes"), AIR, half=100, hold=1.4)
    g.label("muscle RELAXES, tubes OPEN", p(450, 560), 300, st["free"] - 0.3, AIR, 24)
    g.say("often within MINUTES", LX, 380, 28, GREEN_T, s.t("minutes") - 0.2)
    g.say("daily inhalers calm SWELLING", LX, 450, 24, PURPLE, s.t("every") - 0.2)
    flow([p(x, y) for x, y in ((620, 300), (580, 320), (480, 380), (470, 470), (420, 560))], s.t("sends"), s.start + s.dur - 0.5, AIR)
    close(s, mk(16)(450, 330))

    # ================= BRONCHITIS  (p16)
    s = sc["bronchitis"]; p = mk(16)
    new(16, s.start)
    g.say("ACUTE BRONCHITIS", LX, 140, 36, WARN, s.t("acute") - 0.2)
    g.say("a 'chest cold'", LX, 200, 28, MAROON, s.t("chest") - 0.2)
    part("INFLAMED lining", p(450, 330), 270, s.t("inflames"), WARN, 26, z=2.1, hold=0.8)
    mag(16, (300, 520), p(300, 520), s.t("extra"), MUCUS, half=100, hold=1.4)
    g.label("EXTRA mucus", p(300, 520), 340, st["free"] - 0.3, MUCUS, 28)
    part("cough up to 3 WEEKS", p(200, 220), 410, s.t("three"), MAROON, 24, z=2.2, hold=0.8)
    g.say("antibiotics DON'T help", LX, 480, 26, PURPLE, s.t("antibiotics") - 0.2)
    g.say("CHRONIC = a type of COPD", LX, 550, 26, WARN, s.t("chronic") - 0.2)
    close(s, mk(1)(450, 500))

    # ================= WARNING  (back to p01)
    s = sc["warning"]; p = mk(1)
    new(1, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("cough > 3 weeks", LX, 175, 24, BLUE_T, s.t("three") - 0.2)
    g.say("fever 100.4 F or higher", LX, 215, 24, BLUE_T, s.t("fever") - 0.2)
    g.say("coughing up BLOOD", LX, 255, 24, BLUE_T, s.t("blood") - 0.2)
    g.say("wheezing that keeps coming BACK", LX, 295, 22, BLUE_T, s.t("keeps") - 0.2)
    mag(1, (450, 500), p(450, 500), s.t("emergency") - 0.4, WARN, half=90, hold=1.8)
    g.say("EMERGENCY", LX, 360, 38, WARN, s.t("emergency") - 0.2)
    g.say("struggling to BREATHE", LX, 415, 24, WARN, s.t("struggling") - 0.2)
    g.say("can't speak full sentences", LX, 455, 24, WARN, s.t("cannot") - 0.2)
    g.say("rescue inhaler NOT helping", LX, 495, 24, WARN, s.t("rescue") - 0.2)
    g.say("BLUE or gray lips/nails", LX, 535, 24, WARN, s.t("blue") - 0.2)
    g.say("call your local emergency number", LX, 600, 24, WARN, s.t("local") - 0.2)
    part("airways", p(450, 480), 700, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(18)(480, 380))

    # ================= RECAP  (p18)
    s = sc["recap"]; p = mk(18)
    new(18, s.start)
    g.say("main, lobar, SEGMENTAL bronchi", LX, 150, 26, BLUE_T, s.t("main") - 0.2)
    part("BRONCHIOLES (no cartilage)", p(200, 150), 230, s.t("bronchioles"), WARN, 24, z=2.2, hold=0.8)
    g.say("~23 splits", LX, 300, 28, PURPLE, s.t("twenty") - 0.2)
    g.say("muscles WIDEN or NARROW", LX, 350, 26, WARN, s.t("widen") - 0.2)
    g.say("SLOWS the air for the blood", LX, 400, 24, AIR, s.t("slows") - 0.2)
    mag(18, (480, 380), p(480, 380), s.t("next"), OXY, half=110, hold=1.4)
    g.say("NEXT: the ALVEOLI", LX, 560, 36, PURPLE, s.t("alveoli") - 0.3)
    flow([p(x, y) for x, y in ((150, 110), (250, 200), (350, 300), (480, 380))], s.t("next"), s.start + s.dur, AIR)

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
        g.say("ASTHMA", LX, 200, 56, WARN, 0.2)
        g.say("inside your AIRWAYS?", LX, 290, 40, MAROON, s.t("airways") - 0.3)
        s = sc["answer"]
        g.say("3 things at ONCE", LX, 410, 36, PURPLE, s.t("three") - 0.3)
        zoom(p(270, 380), s.t("three") - 0.4, s.t("swells") - 0.2, 2.0)
        zoom(p(680, 370), s.t("swells"), s.start + s.dur + 0.5, 2.6)
        g.label("SWOLLEN + TIGHT + MUCUS", p(680, 370), 520, s.t("swells") + 0.6, WARN, 30)
        for k in range(8):
            cv.glow(s.t("swells") + 0.9 * k, p(680, 370), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("air gets TRAPPED", LX, 620, 34, BLUE_T, s.t("trapped") - 0.3)
        g.say("trouble speaking, blue lips = EMERGENCY", LX, 700, 22, WARN, s.t("speaking") - 0.3)
        zoom(p(690, 390), s.t("trapped"), s.t("speaking") - 0.3, 2.4)
        s = sc["loop"]
        g.say("an INHALER can open them?", LX, 820, 30, GREEN_T, s.t("inhaler") - 0.3)
    else:
        p = mk(10)
        s = sc["case"]
        g.picture(shot(10), 0.0, 0.3)
        g.say("HOW MANY SPLITS?", LX, 200, 48, PURPLE, 0.2)
        g.say("before air reaches BLOOD", LX, 290, 32, MAROON, s.t("blood") - 0.3)
        s = sc["answer"]
        g.say("about 23!", LX, 400, 56, BLUE_T, s.t("about") - 0.2)
        zoom(p(430, 240), s.t("one") - 0.3, s.t("keeps") - 0.2, 2.2)
        zoom(p(200, 600), s.t("keeps"), s.start + s.dur + 0.5, 2.6)
        g.label("1 -> 2 -> 4 -> 8 ...", p(430, 240), 520, s.t("one") + 0.3, PURPLE, 32)
        s = sc["why"]
        g.say("1,000+ tiny branches per lung", LX, 620, 28, GREEN_T, s.t("thousand") - 0.3)
        zoom(p(700, 600), s.t("each") - 0.3, s.t("leads") + 0.5, 2.4)
        g.say("-> tiny AIR SACS", LX, 690, 30, OXY, s.t("sacs") - 0.3)
        s = sc["loop"]
        g.say("muscle can SQUEEZE them shut?", LX, 820, 28, WARN, s.t("squeeze") - 0.3)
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
