"""RS10: the pleura: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs10")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs10"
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
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_fist_balloon", 4: "p04_two_layers", 5: "p05_parietal_parts", 6: "p06_recess", 7: "p07_hilum_sleeve", 8: "p08_nerves", 9: "p09_fluid", 10: "p10_glass_slides", 11: "p11_tug_of_war", 12: "p12_follow", 13: "p13_pleurisy", 14: "p14_effusion", 15: "p15_pneumothorax", 16: "p16_stethoscope", 17: "p17_sharp_pain", 18: "p18_warning"}
EID = "rs10"
SHORT_TITLES = {1: "Why Can a Lung Suddenly Collapse?", 2: "Why Does Pleurisy Hurt So Much When You Breathe?"}
SHORT_Q = {1: "Had you heard of a collapsed lung before?", 2: "Have you ever felt a sharp pain when breathing in?"}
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
    SURF = (210, 170, 50)
    PLEU = (90, 150, 210)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("NOT glued to your ribs", p(520, 520), 170, s.t("glued"), MAROON, 28, z=1.9, hold=0.8)
    mag(1, (400, 540), p(400, 540), s.t("slippery"), PLEU, half=80, hold=1.4)
    g.say("a SLIPPERY wrapping", LX, 260, 36, PLEU, s.t("slippery") + 0.3)
    g.say("THE PLEURA", LX, 340, 48, PURPLE, s.t("explore") - 0.2)
    for n, cue, nxt, label, col in ((4, "first", mk(4)(395, 300), "1  built LAYER by LAYER", PLEU),
                                    (11, "hidden", mk(11)(240, 450), "2  the HIDDEN force", GOLD_T),
                                    (15, "suddenly", mk(15)(650, 450), "3  when a lung COLLAPSES", OXY),
                                    (18, "warning", mk(18)(380, 370), "4  the WARNING signs", WARN)):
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
    part("a SEALED sac per lung", p(320, 330), 170, s.t("sealed"), PLEU, 26, z=1.9, hold=0.8)
    mag(2, (225, 450), p(225, 450), s.t("lines"), PLEU, half=80, hold=1.4)
    g.label("lines the CHEST WALL", p(225, 450), 240, st["free"] - 0.3, PLEU, 26)
    part("+ the DIAPHRAGM", p(440, 560), 310, s.t("diaphragm"), GOLD_T, 24, z=2.1, hold=0.7)
    part("HEART between", p(450, 420), 380, s.t("heart"), OXY, 24, z=2.2, hold=0.7)
    close(s, mk(3)(640, 500))

    # ================= BALLOON  (p03)
    s = sc["balloon"]; p = mk(3)
    new(3, s.start)
    g.say("FIST in a BALLOON", LX, 140, 36, PLEU, s.t("fist") - 0.2)
    part("folds into 2 LAYERS", p(720, 300), 220, s.t("folds"), PURPLE, 26, z=2.0, hold=0.7)
    mag(3, (640, 500), p(640, 500), s.t("space"), PLEU, half=90, hold=1.4)
    g.label("a thin SPACE between", p(640, 500), 290, st["free"] - 0.3, PLEU, 26)
    part("FIST = LUNG", p(460, 380), 380, s.t("lung"), OXY, 28, z=2.0, hold=0.8)
    g.say("BALLOON = PLEURA", LX, 450, 32, PURPLE, s.t("pleura") - 0.2)
    close(s, mk(4)(395, 300))

    # ================= TWO LAYERS  (p04)
    s = sc["layers"]; p = mk(4)
    new(4, s.start)
    part("VISCERAL pleura (on lung)", p(440, 400), 160, s.t("visceral"), OXY, 24, z=2.2, hold=0.8)
    part("PARIETAL pleura (on ribs)", p(350, 360), 230, s.t("parietal"), PLEU, 24, z=2.2, hold=0.8)
    mag(4, (395, 300), p(395, 300), s.t("cavity"), PLEU, half=70, hold=1.6)
    g.label("PLEURAL CAVITY", p(395, 300), 310, st["free"] - 0.3, PURPLE, 26)
    g.say("only a FILM of fluid", LX, 390, 28, BLUE_T, s.t("film") - 0.2)
    close(s, mk(5)(370, 200))

    # ================= PARIETAL PARTS  (p05)
    s = sc["parts"]; p = mk(5)
    new(5, s.start)
    g.say("4 parts of the PARIETAL pleura", LX, 140, 28, MAROON, s.t("four") - 0.2)
    part("COSTAL (ribs)", p(260, 350), 210, s.t("costal"), PLEU, 26, z=2.0, hold=0.6)
    part("DIAPHRAGMATIC", p(300, 565), 270, s.t("diaphragmatic"), GOLD_T, 26, z=2.1, hold=0.6)
    part("MEDIASTINAL (by the heart)", p(460, 400), 330, s.t("mediastinal"), PURPLE, 24, z=2.2, hold=0.6)
    mag(5, (370, 200), p(370, 200), s.t("cervical"), GREEN_T, half=70, hold=1.4)
    g.label("CERVICAL dome: above the collarbone", p(370, 200), 400, st["free"] - 0.3, GREEN_T, 22)
    close(s, mk(6)(250, 560))

    # ================= RECESS  (p06)
    s = sc["recess"]; p = mk(6)
    new(6, s.start)
    part("the lung's lower edge", p(450, 260), 160, s.t("bottom"), OXY, 24, z=1.9, hold=0.6)
    mag(6, (250, 560), p(250, 560), s.t("gutter"), PLEU, half=90, hold=1.6)
    g.label("COSTODIAPHRAGMATIC RECESS", p(250, 560), 240, st["free"] - 0.3, PLEU, 22)
    g.say("lung slides in on a DEEP breath", LX, 320, 24, GREEN_T, s.t("slides") - 0.2)
    part("extra FLUID collects here", p(500, 540), 400, s.t("collects"), GOLD_T, 24, z=2.0, hold=0.9)
    close(s, mk(7)(490, 330))

    # ================= HILUM  (p07)
    s = sc["hilum"]; p = mk(7)
    new(7, s.start)
    mag(7, (490, 330), p(490, 330), s.t("root"), OXY, half=80, hold=1.4)
    g.label("ROOT: airway + vessels", p(490, 330), 160, st["free"] - 0.3, OXY, 24)
    part("the layers MEET", p(470, 450), 230, s.t("meet"), PLEU, 26, z=2.1, hold=0.6)
    g.say("a SLEEVE", LX, 300, 34, PURPLE, s.t("sleeve") - 0.2)
    part("PULMONARY LIGAMENT", p(450, 590), 370, s.t("ligament"), GOLD_T, 24, z=2.2, hold=0.9)
    close(s, mk(8)(300, 400))

    # ================= NERVES  (p08)
    s = sc["nerves"]; p = mk(8)
    new(8, s.start)
    g.say("they FEEL differently", LX, 140, 32, MAROON, s.t("differently") - 0.2)
    mag(8, (300, 400), p(300, 400), s.t("pain"), GOLD_T, half=100, hold=1.6)
    g.label("PARIETAL: full of PAIN nerves", p(300, 400), 230, st["free"] - 0.3, GOLD_T, 24)
    g.say("irritated = SHARP pain", LX, 310, 26, WARN, s.t("hurts") - 0.2)
    part("VISCERAL: no pain nerves", p(600, 380), 390, s.t("visceral"), PLEU, 24, z=2.0, hold=0.9)
    close(s, mk(9)(430, 370))

    # ================= FLUID  (p09)
    s = sc["fluid"]; p = mk(9)
    new(9, s.start)
    mag(9, (430, 370), p(430, 370), s.t("film"), BLUE_T, half=90, hold=1.6)
    g.label("PLEURAL FLUID", p(430, 370), 160, st["free"] - 0.3, BLUE_T, 28)
    g.say("like OIL in an engine", LX, 240, 30, GOLD_T, s.t("oil") - 0.2)
    part("layers GLIDE", p(400, 200), 300, s.t("glide"), PLEU, 26, z=2.0, hold=0.7)
    g.say("ANATOMY done", LX, 410, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 470, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(10)(330, 420))

    # ================= GLASS SLIDES  (p10)
    s = sc["slides"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 1: STICKING", LX, 140, 36, BLUE_T, s.t("job") - 0.2)
    mag(10, (330, 420), p(330, 420), s.t("glass"), BLUE_T, half=90, hold=1.4)
    g.label("water between 2 SLIDES", p(330, 420), 230, st["free"] - 0.3, BLUE_T, 24)
    part("slide: EASY", p(720, 250), 300, s.t("easily"), GREEN_T, 24, z=2.0, hold=0.6)
    part("pull apart: NO", p(230, 280), 360, s.t("pull"), WARN, 24, z=2.0, hold=0.6)
    g.say("SURFACE TENSION", LX, 440, 36, PURPLE, s.t("surface") - 0.2)
    close(s, mk(11)(240, 450))

    # ================= TUG OF WAR  (p11)
    s = sc["tug"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 2: a TUG OF WAR", LX, 140, 34, GOLD_T, s.t("job") - 0.2)
    part("lungs pull IN", p(330, 330), 220, s.t("recoil"), OXY, 26, z=2.0, hold=0.7)
    part("chest wall springs OUT", p(710, 400), 290, s.t("spring"), GOLD_T, 24, z=2.0, hold=0.7)
    mag(11, (240, 450), p(240, 450), s.t("pressure"), PLEU, half=80, hold=1.6)
    g.label("pleural pressure: LOWER", p(240, 450), 370, st["free"] - 0.3, PLEU, 24)
    g.say("NEGATIVE PRESSURE = lungs OPEN", LX, 450, 26, PURPLE, s.t("negative") - 0.2)
    close(s, mk(12)(520, 400))

    # ================= FOLLOW  (p12)
    s = sc["follow"]; p = mk(12)
    new(12, s.start)
    mag(12, (520, 400), p(520, 400), s.t("ribs"), GOLD_T, half=100, hold=1.4)
    g.label("ribs + diaphragm move OUT", p(520, 400), 160, st["free"] - 0.3, GOLD_T, 24)
    part("lungs pulled ALONG", p(470, 560), 240, s.t("pulled"), OXY, 26, z=2.0, hold=0.7)
    g.say("air flows IN", LX, 320, 32, BLUE_T, s.t("air") - 0.2)
    g.say("NO GLUE needed", LX, 390, 32, GREEN_T, s.t("glue") - 0.2)
    close(s, mk(13)(450, 380))

    # ================= PLEURISY  (p13)
    s = sc["pleurisy"]; p = mk(13)
    new(13, s.start)
    g.say("PLEURISY", LX, 140, 40, WARN, s.t("pleurisy") - 0.2)
    mag(13, (450, 380), p(450, 380), s.t("inflamed"), WARN, half=100, hold=1.6)
    g.label("INFLAMED + ROUGH", p(450, 380), 230, st["free"] - 0.3, WARN, 26)
    part("rub like SANDPAPER", p(500, 300), 300, s.t("sandpaper"), MAROON, 26, z=2.2, hold=0.7)
    part("healthy: smooth", p(260, 280), 370, s.t("instead"), PLEU, 22, z=2.0, hold=0.6)
    g.say("every breath: SHARP, STABBING pain", LX, 450, 22, WARN, s.t("stabbing") - 0.2)
    close(s, mk(14)(280, 500))

    # ================= EFFUSION  (p14)
    s = sc["effusion"]; p = mk(14)
    new(14, s.start)
    g.say("PLEURAL EFFUSION", LX, 140, 36, GOLD_T, s.t("effusion") - 0.2)
    mag(14, (280, 500), p(280, 500), s.t("fluid"), GOLD_T, half=100, hold=1.6)
    g.label("too much FLUID", p(280, 500), 230, st["free"] - 0.3, GOLD_T, 26)
    g.say("heart failure, pneumonia, cancer", LX, 300, 24, MAROON, s.t("heart") - 0.2)
    part("lung can't FILL", p(330, 300), 380, s.t("presses"), OXY, 26, z=2.1, hold=0.8)
    close(s, mk(15)(650, 450))

    # ================= PNEUMOTHORAX  (p15)
    s = sc["collapse"]; p = mk(15)
    new(15, s.start)
    g.say("PNEUMOTHORAX", LX, 140, 40, WARN, s.t("pneumothorax") - 0.2)
    mag(15, (650, 450), p(650, 450), s.t("air"), PLEU, half=100, hold=1.6)
    g.label("AIR in the pleural space", p(650, 450), 230, st["free"] - 0.3, PLEU, 24)
    g.say("SEAL broken, pressure LOST", LX, 310, 26, PURPLE, s.t("seal") - 0.2)
    part("the lung COLLAPSES", p(570, 350), 380, s.t("collapses"), WARN, 26, z=2.0, hold=0.9)
    part("normal lung", p(320, 350), 450, s.t("partly"), OXY, 22, z=1.9, hold=0.6)
    close(s, mk(17)(420, 400))

    # ================= WHO / SIGNS  (p17)
    s = sc["pain"]; p = mk(17)
    new(17, s.start)
    g.say("injury, lung disease, or on its OWN", LX, 140, 24, MAROON, s.t("injury") - 0.2)
    g.say("TALL, THIN young people + SMOKERS", LX, 200, 24, GOLD_T, s.t("tall") - 0.2)
    mag(17, (420, 400), p(420, 400), s.t("sudden"), WARN, half=90, hold=1.6)
    g.label("SUDDEN sharp pain, one side", p(420, 400), 290, st["free"] - 0.3, WARN, 24)
    part("+ SHORTNESS of breath", p(560, 170), 370, s.t("shortness"), BLUE_T, 24, z=2.0, hold=0.9)
    close(s, mk(16)(410, 410))

    # ================= EXAM  (p16)
    s = sc["exam"]; p = mk(16)
    new(16, s.start)
    mag(16, (410, 410), p(410, 410), s.t("stethoscope"), BLUE_T, half=80, hold=1.4)
    g.label("STETHOSCOPE", p(410, 410), 160, st["free"] - 0.3, BLUE_T, 28)
    g.say("rough layers: a RUBBING sound", LX, 240, 24, WARN, s.t("rubbing") - 0.2)
    g.say("fluid or air: QUIETER breath sounds", LX, 290, 22, PLEU, s.t("quieter") - 0.2)
    part("CHEST X-RAY or ULTRASOUND", p(320, 300), 370, s.t("ultrasound") - 0.8, PURPLE, 22, z=2.0, hold=0.9)
    close(s, mk(18)(380, 370))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("sharp pain WORSE when you breathe", LX, 175, 22, BLUE_T, s.t("sharp") - 0.2)
    g.say("with a FEVER or a cough", LX, 215, 24, BLUE_T, s.t("fever") - 0.2)
    mag(18, (380, 370), p(380, 370), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 300, 38, WARN, s.t("emergency") - 0.2)
    g.say("SUDDEN chest pain + short of breath", LX, 355, 22, WARN, s.t("sudden") - 0.2)
    g.say("trouble breathing, getting WORSE", LX, 395, 22, WARN, s.t("trouble") - 0.2)
    g.say("chest PAIN or PRESSURE to arm/jaw", LX, 435, 22, WARN, s.t("pressure") - 0.2)
    g.say("BLUE lips", LX, 475, 24, WARN, s.t("blue") - 0.2)
    g.say("call your local emergency number", LX, 550, 24, WARN, s.t("local") - 0.2)
    part("calling for help", p(590, 200), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(2)(225, 450))

    # ================= RECAP  (p02)
    s = sc["recap"]; p = mk(2)
    new(2, s.start)
    g.say("2 layers: VISCERAL + PARIETAL", LX, 150, 26, PLEU, s.t("two") - 0.2)
    g.say("a FILM of fluid: glide + stick", LX, 200, 26, BLUE_T, s.t("film") - 0.2)
    part("NEGATIVE pressure keeps lungs open", p(320, 330), 260, s.t("negative"), PURPLE, 22, z=2.0, hold=0.8)
    g.say("air or fluid in = lung can't FILL", LX, 330, 24, WARN, s.t("air") - 0.2)
    mag(2, (440, 560), p(440, 560), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: THE DIAPHRAGM", LX, 560, 30, PURPLE, s.t("diaphragm") - 0.3)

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
        p = mk(15)
        s = sc["case"]
        g.picture(shot(15), 0.0, 0.3)
        g.say("WHY COLLAPSE?", LX, 200, 52, WARN, 0.2)
        s = sc["answer"]
        g.say("held open by a tiny VACUUM", LX, 300, 34, PURPLE, s.t("vacuum") - 0.3)
        zoom(p(320, 350), s.t("vacuum") - 0.4, s.start + s.dur + 0.3, 2.0)
        g.label("healthy lung", p(320, 350), 420, s.t("pleura") - 0.2, (190, 70, 80), 28)
        s = sc["why"]
        zoom(p(650, 450), s.t("air") - 0.3, s.t("collapses") - 0.3, 2.4)
        g.label("AIR leaks in", p(650, 450), 560, s.t("air") - 0.1, (90, 150, 210), 32)
        zoom(p(570, 350), s.t("collapses") - 0.3, s.start + s.dur + 0.3, 2.6)
        g.say("PNEUMOTHORAX", LX, 720, 40, WARN, s.t("pneumothorax") - 0.3)
        s = sc["loop"]
        g.say("like 2 GLASS SLIDES?", LX, 820, 34, BLUE_T, s.t("glass") - 0.3)
    else:
        p = mk(13)
        s = sc["case"]
        g.picture(shot(13), 0.0, 0.3)
        g.say("WHY SO PAINFUL?", LX, 200, 50, WARN, 0.2)
        s = sc["answer"]
        g.say("2 smooth layers GLIDE", LX, 300, 38, PURPLE, s.t("glide") - 0.3)
        zoom(p(260, 280), s.t("smooth") - 0.4, s.start + s.dur + 0.3, 2.2)
        s = sc["why"]
        zoom(p(450, 380), s.t("inflamed") - 0.3, s.t("nerves") - 0.4, 2.6)
        cv.glow(s.t("sandpaper"), p(450, 380), 2.0, 60, (230, 90, 70))
        g.label("rub like SANDPAPER", p(450, 380), 560, s.t("sandpaper") - 0.2, WARN, 30)
        g.picture(shot(8), s.t("nerves") - 0.4, 0.3)
        p = mk(8)
        zoom(p(300, 400), s.t("nerves") - 0.2, s.start + s.dur + 0.3, 2.4)
        g.label("PAIN nerves", p(300, 400), 700, s.t("nerves"), GOLD_T, 32)
        s = sc["loop"]
        g.say("the lung layer feels NO pain?", LX, 820, 30, BLUE_T, s.t("pain") - 0.3)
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
