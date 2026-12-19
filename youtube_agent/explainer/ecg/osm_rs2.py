"""RS2: the pharynx (nasopharynx, oropharynx, laryngopharynx): anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs2")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs2"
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
FILES = {1: "p01_head", 2: "p02_tube", 3: "p03_naso", 4: "p04_eartube", 5: "p05_oro", 6: "p06_laryngo", 7: "p07_constrict",
         8: "p08_longit", 9: "p09_lining", 10: "p10_tonsils", 11: "p11_breath", 12: "p12_swallow1", 13: "p13_swallow2", 14: "p14_sore",
         15: "p15_apnea", 16: "p16_hook"}
EID = "rs2"
SHORT_TITLES = {1: "Why Doesn't Food Go Into Your Lungs?", 2: "Why Do Some People Stop Breathing in Sleep?"}
SHORT_Q = {1: "Have you ever had food go down the wrong way?", 2: "Does someone in your home snore loudly?"}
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

    # ================= HOOK  (p16 crossroads)
    s = sc["hook"]; p = mk(16)
    new(16, 0.0, 0.4)
    g.say("AIR + FOOD", LX, 170, 48, BLUE_T, s.t("air") - 0.2)
    g.say("ONE TUBE", LX, 250, 48, MAROON, s.t("tube") - 0.2)
    flow([p(x, y) for x, y in ((90, 250), (200, 230), (330, 190), (460, 210), (500, 300), (460, 420), (470, 560))], 0.4, s.start + s.dur - 1.5)
    mag(16, (450, 400), p(450, 400), s.t("wrong"), WARN, half=110)
    g.say("thousands of times a day", LX, 360, 32, PURPLE, s.t("thousands") - 0.2)
    g.say("TODAY: THE PHARYNX", LX, 600, 42, PURPLE, s.t("pharynx") - 0.2)
    g.say("1  how it is BUILT", LX, 700, 34, BLUE_T, s.t("built") - 0.2)
    g.say("2  how it WORKS", LX, 770, 34, GREEN_T, s.t("works") - 0.2)
    close(s, p(470, 300))

    # ================= MAP  (p01 whole head)
    s = sc["map"]; p = mk(1)
    new(1, s.start)
    part("behind NOSE + MOUTH", p(500, 420), 220, s.t("behind"), PURPLE, 32, z=2.2, hold=1.4)
    mag(1, (510, 450), p(510, 450), s.t("pharynx"), BLUE_T, half=110, hold=1.8)
    g.say("THE PHARYNX", LX, 340, 40, BLUE_T, s.t("pharynx") + 1.0)
    g.say("air (nose) + food (mouth)", LX, 420, 30, MAROON, s.t("food") - 0.2)
    flow([p(x, y) for x, y in ((290, 360), (400, 350), (500, 390), (510, 480), (520, 600), (530, 680))], s.start + 1.5, s.start + s.dur - 0.5)
    close(s, p(510, 450))

    # ================= TUBE  (p02 three regions)
    s = sc["tube"]; p = mk(2)
    new(2, s.start)
    g.say("~5 in / 13 cm long", LX, 150, 36, MAROON, s.t("five") - 0.2)
    part("splits: VOICE BOX + FOOD PIPE", p(600, 570), 250, s.t("splits"), PURPLE, 26, z=2.0, hold=1.6)
    part("NASOPHARYNX", p(600, 190), 380, s.t("nasopharynx"), BLUE_T, 32, z=2.1, hold=1.2)
    part("OROPHARYNX", p(610, 340), 480, s.t("oropharynx"), WARMC, 32, z=2.1, hold=1.2)
    mag(2, (600, 470), p(600, 470), s.t("laryngopharynx"), LILAC, half=110, hold=1.6)
    g.label("LARYNGOPHARYNX", p(600, 470), 580, st["free"] - 0.3, PURPLE, 32)
    close(s, p(600, 190))

    # ================= NASO  (p03)
    s = sc["naso"]; p = mk(3)
    new(3, s.start)
    g.say("PART 1: NASOPHARYNX", LX, 140, 36, BLUE_T, s.start + 0.3)
    part("behind the NASAL CAVITY", p(560, 440), 230, s.t("behind"), BLUE_T, 28, z=1.9, hold=1.2)
    g.say("AIR ONLY", LX, 310, 32, BLUE_T, s.t("only") - 0.2)
    part("ADENOID", p(610, 380), 400, s.t("adenoid"), LILAC, 32, z=2.4, hold=1.6)
    mag(3, (610, 385), p(610, 385), s.t("children"), LILAC, half=90, hold=1.8)
    part("side OPENING", p(550, 420), 500, s.t("opening"), GREEN_T, 30, z=2.4, hold=1.2)
    part("UVULA / soft palate", p(590, 585), 600, s.t("uvula"), MAROON, 30, z=2.1, hold=1.2)
    flow([p(x, y) for x, y in ((250, 330), (400, 360), (520, 400), (580, 470), (600, 600))], s.start + 1.0, s.start + s.dur - 1.6)
    close(s, p(550, 420))

    # ================= EAR TUBE  (p04)
    s = sc["ear"]; p = mk(4)
    new(4, s.start)
    part("AUDITORY / EUSTACHIAN TUBE", p(430, 400), 200, s.t("auditory"), GREEN_T, 26, z=2.0)
    part("MIDDLE EAR", p(650, 290), 310, s.t("middle"), PURPLE, 30, z=2.3, hold=1.4)
    mag(4, (445, 395), p(445, 395), s.t("yawn"), AIR, half=90)
    g.say("EQUAL PRESSURE", LX, 430, 34, BLUE_T, s.t("pressure") - 0.2)
    g.say("ears POP on a plane", LX, 510, 32, MAROON, s.t("pop") - 0.2)
    flow([p(x, y) for x, y in ((300, 490), (370, 440), (445, 395), (520, 340), (600, 300))], s.t("swallow"), s.start + s.dur - 1.4, AIR)
    close(s, p(300, 490))

    # ================= ORO  (p05)
    s = sc["oro"]; p = mk(5)
    new(5, s.start)
    g.say("PART 2: OROPHARYNX", LX, 140, 36, WARMC, s.start + 0.3)
    part("BACK WALL = oropharynx", p(455, 375), 240, s.t("wall"), WARMC, 28, z=2.2, hold=1.4)
    g.say("soft palate -> epiglottis", LX, 320, 28, MAROON, s.t("epiglottis") - 0.2)
    part("PALATINE TONSILS", p(555, 370), 420, s.t("palatine"), LILAC, 30, z=2.4, hold=1.4)
    mag(5, (350, 370), p(350, 370), s.t("see"), LILAC, half=70, hold=1.6)
    part("LINGUAL TONSIL (tongue base)", p(455, 420), 520, s.t("lingual"), PURPLE, 26, z=2.0, hold=1.2)
    g.say("AIR + FOOD share the road", LX, 640, 30, BLUE_T, s.t("share") - 0.2)
    close(s, p(455, 380))

    # ================= LARYNGO  (p06)
    s = sc["laryngo"]; p = mk(6)
    new(6, s.start)
    g.say("PART 3: LARYNGOPHARYNX", LX, 140, 34, PURPLE, s.start + 0.3)
    part("LARYNX opening: AIR", p(450, 480), 250, s.t("larynx"), BLUE_T, 30, z=2.2, hold=1.4)
    part("ESOPHAGUS: FOOD", p(570, 460), 350, s.t("esophagus"), FOOD, 30, z=2.2, hold=1.4)
    mag(6, (470, 290), p(470, 290), s.t("leaf"), GREEN_T, half=90, hold=1.6)
    g.label("EPIGLOTTIS", p(470, 290), 460, st["free"] - 0.3, GREEN_T, 32)
    flow([p(x, y) for x, y in ((520, 80), (520, 250), (480, 400), (500, 620))], s.t("larynx"), s.start + s.dur - 1.0, AIR)
    flow([p(x, y) for x, y in ((450, 100), (540, 240), (590, 380), (610, 520))], s.t("esophagus"), s.start + s.dur - 1.0, FOOD)
    close(s, p(470, 290))

    # ================= CONSTRICTORS  (p07)
    s = sc["constrict"]; p = mk(7)
    new(7, s.start)
    g.say("SKELETAL muscle", LX, 140, 36, MAROON, s.t("skeletal") - 0.2)
    g.say("3 CONSTRICTORS", LX, 220, 38, OXY, s.t("constrictor") - 0.2)
    part("SUPERIOR", p(400, 220), 320, s.t("superior"), OXY, 30, z=2.0, hold=0.8)
    part("MIDDLE", p(400, 360), 400, s.t("middle"), OXY, 30, z=2.0, hold=0.8)
    part("INFERIOR", p(420, 480), 480, s.t("inferior"), OXY, 30, z=2.0, hold=0.8)
    mag(7, (460, 360), p(460, 360), s.t("squeeze"), OXY, half=110, hold=1.8)
    for k in range(6):
        for j, y in enumerate((220, 360, 480, 620)):
            cv.glow(s.t("squeeze") + 2.4 * k / 2 + 0.3 * j, p(460, y), 0.4, 80, (240, 120, 110))
    close(s, p(460, 360))

    # ================= LONGITUDINAL  (p08)
    s = sc["longit"]; p = mk(8)
    new(8, s.start)
    g.say("2nd layer: UP + DOWN", LX, 140, 34, MAROON, s.t("second") - 0.2)
    part("STYLOPHARYNGEUS", p(355, 320), 250, s.t("stylopharyngeus"), OXY, 28, z=2.3, hold=1.2)
    part("PALATOPHARYNGEUS", p(500, 320), 350, s.t("palatopharyngeus"), WARMC, 28, z=2.3, hold=1.2)
    part("SALPINGOPHARYNGEUS", p(440, 260), 450, s.t("salpingopharyngeus"), PURPLE, 26, z=2.3, hold=1.2)
    mag(8, (470, 560), p(470, 560), s.t("lift"), GREEN_T, half=110, hold=1.6)
    g.say("LIFT pharynx + larynx", LX, 570, 30, GREEN_T, s.t("lift") + 0.8)
    close(s, p(470, 560))

    # ================= LINING  (p09)
    s = sc["lining"]; p = mk(9)
    new(9, s.start)
    part("top: CILIA (like the nose)", p(255, 285), 200, s.t("cilia"), BLUE_T, 28, z=2.2, hold=1.4)
    part("GOBLET cells: mucus", p(355, 350), 300, s.t("goblet"), GREEN_T, 28, z=2.4, hold=1.2)
    mag(9, (670, 380), p(670, 380), s.t("tiles"), MAROON, half=120, hold=1.8)
    g.label("lower: FLAT LAYERS", p(670, 380), 430, st["free"] - 0.3, MAROON, 30)
    g.say("protects from ROUGH food", LX, 560, 28, PURPLE, s.t("protect") - 0.2)
    wave([p(x, 285) for x in range(90, 430, 40)], s.start + 1.0, s.t("lower"))
    close(s, p(255, 380))

    # ================= TONSILS  (p10)
    s = sc["tonsils"]; p = mk(10)
    new(10, s.start)
    g.say("RING OF GUARDS", LX, 140, 38, LILAC, s.t("ring") - 0.2)
    part("ADENOID", p(440, 195), 230, s.t("adenoid"), LILAC, 28, z=2.2, hold=0.8)
    part("TUBAL", p(280, 290), 300, s.t("tubal"), LILAC, 28, z=2.2, hold=0.8)
    part("PALATINE", p(585, 450), 370, s.t("palatine"), LILAC, 28, z=2.2, hold=0.8)
    part("LINGUAL", p(440, 530), 440, s.t("lingual"), LILAC, 28, z=2.2, hold=0.8)
    mag(10, (305, 450), p(305, 450), s.t("germs"), LILAC, half=80, hold=1.6)
    g.say("sample GERMS", LX, 540, 30, GREEN_T, s.t("germs") + 0.5)
    g.say("ANATOMY done", LX, 640, 32, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 710, 38, PURPLE, s.t("physiology") - 0.2)
    for k, xy in enumerate(((440, 195), (610, 290), (585, 450), (440, 530), (305, 450), (280, 290)) * 3):
        cv.glow(s.t("ring") + 0.5 * k, p(*xy), 0.5, 60, (190, 150, 230))
    close(s, p(440, 380))

    # ================= BREATHING  (p11)
    s = sc["breathing"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 1: BREATHING", LX, 140, 40, BLUE_T, s.t("job") - 0.2)
    part("soft palate DOWN", p(430, 360), 260, s.t("palate"), MAROON, 28, z=2.2, hold=1.0)
    part("epiglottis UPRIGHT", p(450, 500), 350, s.t("upright"), GREEN_T, 28, z=2.2, hold=1.0)
    mag(11, (480, 430), p(480, 430), s.t("oropharynx"), AIR, half=110, hold=1.6)
    g.say("-> LARYNX -> TRACHEA", LX, 470, 30, BLUE_T, s.t("trachea") - 0.2)
    g.say("road WIDE OPEN", LX, 560, 34, GREEN_T, s.t("wide") - 0.2)
    flow([p(x, y) for x, y in ((150, 350), (280, 310), (420, 300), (480, 340), (490, 440), (480, 540), (500, 670))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(420, 330))

    # ================= SWALLOW 1  (p12)
    s = sc["swallow"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 2: SWALLOWING", LX, 140, 38, FOOD, s.t("job") - 0.2)
    part("tongue pushes FOOD back", p(420, 420), 250, s.t("pushes"), FOOD, 28, z=2.1, hold=1.2)
    g.say("REFLEX: cannot stop it", LX, 340, 30, PURPLE, s.t("reflex") - 0.2)
    part("SOFT PALATE lifts", p(450, 330), 440, s.t("lift"), MAROON, 28, z=2.4, hold=1.0)
    mag(12, (420, 320), p(420, 320), s.t("seal"), WARN, half=90, hold=1.6)
    g.say("nose SEALED off", LX, 560, 32, WARN, s.t("nose") - 0.2)
    flow([p(x, y) for x, y in ((560, 420), (480, 420), (420, 430), (410, 520))], s.start + 0.5, s.start + s.dur - 1.0, FOOD)
    close(s, p(420, 420))

    # ================= SWALLOW 2  (p13)
    s = sc["swallow2"]; p = mk(13)
    new(13, s.start)
    part("LARYNX up + forward", p(440, 560), 200, s.t("larynx"), BLUE_T, 28, z=2.1, hold=1.0)
    part("EPIGLOTTIS folds DOWN", p(465, 465), 300, s.t("folds"), GREEN_T, 28, z=2.5, hold=1.2)
    g.say("breathing PAUSES", LX, 390, 30, WARN, s.t("pauses") - 0.2)
    mag(13, (520, 555), p(520, 555), s.t("constrictors"), FOOD, half=110, hold=1.6)
    g.say("-> ESOPHAGUS", LX, 490, 32, FOOD, s.t("esophagus") - 0.2)
    g.say("about 1 SECOND", LX, 590, 36, PURPLE, s.t("second") - 0.2)
    for k in range(5):
        for j, y in enumerate((380, 450, 520, 600)):
            cv.glow(s.t("constrictors") + 0.9 * k + 0.2 * j, p(515, y), 0.35, 60, (240, 140, 100))
    close(s, p(465, 465))

    # ================= SORE THROAT  (p14)
    s = sc["sore"]; p = mk(14)
    new(14, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.start + 0.3)
    part("healthy", p(290, 380), 230, s.t("pharyngitis"), GREEN_T, 28, z=2.0, hold=1.0)
    g.say("most = VIRUS", LX, 310, 32, BLUE_T, s.t("viruses") - 0.2)
    part("STREP: red, swollen tonsil", p(510, 370), 400, s.t("strep"), WARN, 28, z=2.4, hold=1.4)
    mag(14, (510, 370), p(510, 370), s.t("patches"), WARN, half=80, hold=1.6)
    g.say("TEST tells", LX, 560, 30, PURPLE, s.t("test") - 0.2)
    g.say("antibiotics: bacteria only", LX, 620, 28, PURPLE, s.t("antibiotics") - 0.2)
    for k in range(5):
        cv.glow(s.t("strep") + 1.2 * k, p(510, 370), 0.6, 90, (240, 100, 90))
    close(s, p(405, 330))

    # ================= SLEEP APNEA  (p15)
    s = sc["apnea"]; p = mk(15)
    new(15, s.start)
    part("NORMAL: airway open", p(370, 200), 200, s.t("relax"), BLUE_T, 28, z=2.0, hold=1.0)
    part("SLEEP APNEA: throat closes", p(370, 540), 300, s.t("apnea"), WARN, 28, z=2.4, hold=1.4)
    mag(15, (380, 540), p(380, 540), s.t("closes"), WARN, half=80, hold=1.6)
    g.say("breathing STOPS, again", LX, 430, 30, WARN, s.t("stops") - 0.2)
    g.say("loud SNORING", LX, 500, 28, MAROON, s.t("snoring") - 0.2)
    g.say("gasping at night", LX, 550, 28, MAROON, s.t("gasping") - 0.2)
    g.say("TIRED all day", LX, 600, 28, MAROON, s.t("tired") - 0.2)
    flow([p(x, y) for x, y in ((420, 90), (360, 140), (340, 200), (380, 250), (450, 270))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(380, 540))

    # ================= WARNING  (back to the open mouth)
    s = sc["warning"]; p = mk(5)
    new(5, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("sore throat > 1 week", LX, 180, 26, BLUE_T, s.t("week") - 0.2)
    g.say("fever > 101 F (38.3 C)", LX, 230, 26, BLUE_T, s.t("fever") - 0.2)
    g.say("neck lump / hoarse > 2 wks", LX, 280, 26, BLUE_T, s.t("lump") - 0.2)
    g.say("snoring + breathing pauses", LX, 330, 26, BLUE_T, s.t("snoring") - 0.2)
    mag(5, (455, 360), p(455, 360), s.t("emergency") - 0.4, WARN, half=110, hold=1.8)
    g.say("EMERGENCY", LX, 430, 38, WARN, s.t("emergency") - 0.2)
    g.say("trouble BREATHING", LX, 490, 28, WARN, s.t("breathing") - 0.2)
    g.say("DROOLING, can't swallow", LX, 540, 28, WARN, s.t("drooling") - 0.2)
    g.say("CHOKING: can't speak/cough", LX, 590, 28, WARN, s.t("choking") - 0.2)
    g.say("call your local emergency number", LX, 670, 24, WARN, s.t("local") - 0.2)
    part("tonsils + airway", p(555, 370), 760, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, p(455, 360))

    # ================= RECAP  (p01)
    s = sc["recap"]; p = mk(1)
    new(1, s.start)
    part("5 in MUSCULAR TUBE", p(510, 460), 150, s.t("muscular"), MAROON, 26, z=2.0, hold=1.0)
    g.say("NASO - ORO - LARYNGO", LX, 230, 26, BLUE_T, s.t("nasopharynx") - 0.2)
    g.say("2 MUSCLE LAYERS", LX, 290, 26, OXY, s.t("two") - 0.2)
    g.say("LINING that changes", LX, 340, 26, GREEN_T, s.t("lining") - 0.2)
    g.say("RING of tonsils", LX, 390, 26, LILAC, s.t("tonsils") - 0.2)
    mag(1, (510, 450), p(510, 450), s.t("jobs"), GREEN_T, half=110, hold=1.6)
    g.say("air - food - ears - airway", LX, 460, 26, GREEN_T, s.t("jobs") + 1.0)
    g.say("NEXT: the EPIGLOTTIS", LX, 620, 36, PURPLE, s.t("epiglottis") - 0.3)
    g.say("guard at the crossroads", LX, 690, 28, MAROON, s.t("guard") - 0.3)
    flow([p(x, y) for x, y in ((290, 360), (400, 350), (500, 390), (510, 480), (520, 600))], s.t("jobs"), s.start + s.dur)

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
        g.say("FOOD vs LUNGS", LX, 200, 50, WARN, 0.2)
        g.say("why not?", LX, 300, 44, MAROON, s.t("lungs") - 0.3)
        s = sc["answer"]
        g.say("one tube, then a SPLIT", LX, 420, 34, BLUE_T, s.t("splits") - 0.3)
        zoom(p(480, 520), s.t("airway") - 0.6, s.t("behind") + 0.6, 2.2)
        s = sc["why"]
        zoom(p(465, 465), s.t("epiglottis") - 0.6, s.start + s.dur - 0.3, 2.6)
        g.label("EPIGLOTTIS folds DOWN", p(465, 465), 560, s.t("epiglottis") + 1.0, GREEN_T, 36)
        g.say("breathing PAUSES", LX, 680, 38, WARN, s.t("pauses") - 0.3)
        s = sc["loop"]
        zoom(p(300, 250), s.start, s.start + s.dur - 0.5, 1.9)
        g.say("and your NOSE?", LX, 800, 40, PURPLE, s.t("nose") - 0.3)
    else:
        p = mk(15)
        s = sc["case"]
        g.picture(shot(15), 0.0, 0.3)
        g.say("STOP BREATHING?", LX, 200, 50, WARN, 0.2)
        g.say("in your SLEEP", LX, 300, 44, MAROON, s.t("sleep") - 0.3)
        s = sc["answer"]
        zoom(p(370, 200), s.t("relax") - 0.6, s.t("apnea") - 0.2, 2.0)
        zoom(p(380, 540), s.t("apnea"), s.start + s.dur - 0.2, 2.5)
        g.label("THROAT CLOSES", p(380, 540), 440, s.t("closes"), WARN, 38)
        for k in range(8):
            cv.glow(s.t("apnea") + 1.0 * k, p(380, 540), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("loud SNORING", LX, 580, 34, MAROON, s.t("snoring") - 0.3)
        g.say("tired ALL DAY", LX, 650, 34, MAROON, s.t("tiredness") - 0.3)
        g.say("ask a DOCTOR", LX, 730, 38, BLUE_T, s.t("doctor") - 0.3)
        s = sc["loop"]
        zoom(p(380, 190), s.start, s.start + s.dur - 0.5, 1.9)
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
        f = NU.render_board(bd, sc, EID, intro=True)
        import captions
        captions.burn(f, OUT / f"final_{EID}.mp4", EP)
        print("done ->", OUT / f"final_{EID}.mp4")
