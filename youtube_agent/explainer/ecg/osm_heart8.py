"""C8: main arteries + veins map, pulse points, fetal circulation, blood-pressure hormones, edema.
House style: owner art (art/c8/c01-c14) + continuous camera, glows, flowing particles, word-by-word captions.
Owner pictures are portrait/square/landscape: each is fitted into the left two thirds (labels on the right).

    python3 osm_heart8.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart8")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "c8"
sys.path.insert(0, str(HERE.parent / "heart"))
import board as B  # noqa: E402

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
FILES = {1: "c01_map", 2: "c02_aorta", 3: "c03_head", 4: "c04_arm", 5: "c05_leg", 6: "c06_venacava", 7: "c07_pulse",
         8: "c08_wrist", 9: "c09_fetal", 10: "c10_shunts", 11: "c11_kidney", 12: "c12_hormones", 13: "c13_capillary", 14: "c14_edema"}
EID = "heart8"
SHORT_TITLES = {1: "Never Use Your Thumb", 2: "Every Baby Heart Has a Hole"}
SHORT_Q = {1: "So where are the eight pulse points?", 2: "So what shuts the hole at birth?"}
BOX_W, BOX_H, BOX_CX = 900, 740, 470      # picture box (canvas px of 1376x768), left of the label column


def fit(n):
    w, h = Image.open(ART / f"{FILES[n]}.jpg").size
    s = min(BOX_W / w, BOX_H / h)
    return s, BOX_CX - w * s / 2, (768 - h * s) / 2


def shot(n):
    im = Image.open(ART / f"{FILES[n]}.jpg").convert("RGBA")
    s, ox, oy = fit(n)
    can = Image.new("RGBA", (1376, 768), (255, 255, 255, 255))
    can.paste(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS), (round(ox), round(oy)))
    return can


def mk(n):
    """point mapper for picture n: original-pixel (x, y) -> board point."""
    s, ox, oy = fit(n)
    return lambda x, y: P0(0, 0, ox + x * s, oy + y * s)


def push(bd, t, z, dur, cy=540):
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def beat(cv, t0, t1, p, period=0.85, r=60, col=(240, 110, 110)):
    """heartbeat pulse: about 70 a minute."""
    k = 0
    while t0 + period * k < t1:
        cv.glow(t0 + period * k, p, 0.35, r, col)
        k += 1


def build():
    sc, t0 = NU.load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    def end(s, pt=None, z=2.0, cy=540, zz=1.06):
        push(bd, s.start + 0.5, zz, s.dur - 2.2, cy)
        g.clear(s.start + s.dur - 1.6)
        if pt is not None:
            g.focus(s.start + s.dur, pt, z, 1.6)

    def panel(y0, y1, t, col=LILAC):
        g.labels.append(g.panel(LX - 30, y0, 1900, y1, col, t - 0.3))

    def flow(pts, t0_, t1_, col, n=9, w=3, sp=1.2):
        cv.flow(pts, t0_, t1_, sp, col, n, w)

    # ---------------- HOOK: the whole map
    s = sc["hook"]; p = mk(1)
    g.picture(shot(1), 0.0, 0.4)
    g.say("60,000 miles", LX, 130, 54, OXY, s.t("sixty") - 0.3)
    g.say("of blood vessels", LX, 200, 34, MAROON, s.t("miles") - 0.3)
    g.say("= 2x around Earth", LX, 270, 36, PURPLE, s.t("twice") - 0.3)
    g.label("1 main pipe OUT", p(440, 420), 400, s.t("one") - 0.3, OXY, 34)
    g.label("2 big veins IN", p(405, 560), 500, s.t("two") - 0.3, DEOXY, 34)
    panel(600, 880, s.t("today") - 0.3)
    g.say("TODAY:", LX, 650, 30, PURPLE, s.t("today") - 0.3)
    g.say("arteries + veins map", LX, 700, 30, PURPLE, s.t("map") - 0.3)
    g.say("8 pulse points", LX, 750, 30, PURPLE, s.t("eight") - 0.3)
    g.say("baby skips the lungs", LX, 800, 30, PURPLE, s.t("baby") - 0.3)
    g.say("why ankles swell", LX, 850, 30, WARN, s.t("ankles") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(440, 360))
    flow([p(x, y) for x, y in ((440, 380), (440, 500), (430, 620), (400, 760), (380, 950))], s.t("one") - 0.2, s.start + s.dur - 1.7, OXY)
    end(s, p(440, 360), 2.2)

    # ---------------- RULE: direction, not colour
    s = sc["rule"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("THE RULE", LX, 110, 50, MAROON, s.t("rule") - 0.3)
    g.label("ARTERY = AWAY from heart", p(470, 640), 220, s.t("away") - 0.3, OXY, 28)
    g.label("VEIN = BACK to heart", p(400, 620), 330, s.t("back") - 0.3, DEOXY, 30)
    g.say("colour is NOT the rule", LX, 450, 32, PURPLE, s.t("color") - 0.3)
    g.say("vein blood = DARK RED", LX, 530, 32, MAROON, s.t("dark") - 0.3)
    panel(620, 800, s.t("pulmonary") - 0.3, PINK)
    g.say("PULMONARY ARTERIES:", LX, 670, 30, WARN, s.t("pulmonary") - 0.3)
    g.say("oxygen-POOR blood", LX, 740, 32, WARN, s.t("poor") - 0.3)
    g.say("DIRECTION counts", LX, 880, 40, GREEN_T, s.t("direction") - 0.3)
    flow([p(x, y) for x, y in ((450, 400), (460, 520), (470, 640), (480, 800))], s.t("away") - 0.2, s.t("back"), OXY)
    flow([p(x, y) for x, y in ((390, 800), (400, 650), (405, 520), (420, 400))], s.t("back") - 0.2, s.start + s.dur - 1.7, DEOXY)
    end(s, p(440, 370), 2.0)

    # ---------------- AORTA + ARCH
    s = sc["aorta"]; p = mk(2)
    g.picture(shot(2), s.start - 0.6)
    g.say("the AORTA", LX, 110, 50, OXY, s.t("aorta") - 0.3)
    g.say("largest artery, ~1 inch", LX, 190, 30, MAROON, s.t("largest") - 0.3)
    g.label("from LEFT VENTRICLE", p(440, 330), 290, s.t("left") - 0.3, PURPLE, 30)
    g.label("CORONARY arteries", p(410, 300), 390, s.t("coronary") - 0.3, OXY, 32)
    g.label("AORTIC ARCH", p(440, 230), 490, s.t("arch") - 0.3, OXY, 38)
    panel(570, 800, s.t("three") - 0.3)
    g.say("1 brachiocephalic trunk", LX, 630, 28, PURPLE, s.t("brachiocephalic") - 0.3)
    g.say("2 left common carotid", LX, 690, 28, PURPLE, s.t("carotid") - 0.3)
    g.say("3 left subclavian", LX, 750, 28, PURPLE, s.t("subclavian") - 0.3)
    g.say("-> head + both arms", LX, 870, 32, BLUE_T, s.t("head") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(425, 320))
    flow([p(x, y) for x, y in ((440, 330), (440, 250), (420, 210), (400, 150), (395, 60))], s.t("three") - 0.2, s.start + s.dur - 1.7, OXY)
    flow([p(x, y) for x, y in ((440, 250), (330, 230), (230, 260), (160, 380))], s.t("subclavian") - 0.2, s.start + s.dur - 1.7, OXY)
    end(s, p(440, 240), 2.0)

    # ---------------- DESCENDING + ABDOMINAL AORTA
    s = sc["descend"]; p = mk(2)
    g.picture(shot(2), s.start - 0.6)
    g.label("DESCENDING AORTA", p(432, 430), 130, s.t("down") - 0.3, OXY, 34)
    g.say("through the DIAPHRAGM", LX, 240, 30, PURPLE, s.t("diaphragm") - 0.3)
    g.label("ABDOMINAL AORTA", p(432, 500), 330, s.t("abdominal") - 0.3, OXY, 34)
    g.say("celiac: stomach-liver-spleen", LX, 440, 26, GOLD_T, s.t("celiac") - 0.3)
    g.say("mesenteric: intestines", LX, 500, 28, GOLD_T, s.t("mesenteric") - 0.3)
    g.say("RENAL: kidneys", LX, 560, 30, GOLD_T, s.t("renal") - 0.3)
    panel(650, 850, s.t("splits") - 0.3)
    g.label("splits at belly button", p(432, 590), 710, s.t("splits") - 0.3, PURPLE, 28)
    g.say("2 COMMON ILIACS", LX, 790, 36, PURPLE, s.t("iliac") - 0.3)
    flow([p(x, y) for x, y in ((432, 380), (432, 470), (432, 560), (390, 640), (360, 800))], s.start + 0.4, s.start + s.dur - 1.7, OXY)
    flow([p(x, y) for x, y in ((432, 560), (475, 640), (505, 800))], s.t("splits") - 0.2, s.start + s.dur - 1.7, OXY)
    end(s, p(432, 590), 2.2)

    # ---------------- HEAD + NECK
    s = sc["head"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.label("COMMON CAROTID", p(395, 880), 130, s.t("common") - 0.3, OXY, 34)
    g.label("splits at voice box", p(400, 680), 240, s.t("splits") - 0.3, PURPLE, 30)
    g.label("INTERNAL: brain", p(430, 420), 350, s.t("internal") - 0.3, OXY, 32)
    g.label("EXTERNAL: face + scalp", p(260, 560), 450, s.t("external") - 0.3, OXY, 28)
    g.say("VERTEBRAL: back of brain", LX, 560, 28, GOLD_T, s.t("vertebral") - 0.3)
    panel(650, 860, s.t("jugular") - 0.3)
    g.label("JUGULAR VEINS", p(450, 860), 710, s.t("jugular") - 0.3, DEOXY, 34)
    g.say("internal = brain", LX, 790, 28, DEOXY, s.t("internal", 2) - 0.3)
    flow([p(x, y) for x, y in ((395, 1050), (395, 880), (400, 700), (420, 500), (430, 300))], s.start + 0.4, s.t("jugular"), OXY)
    flow([p(x, y) for x, y in ((470, 400), (455, 600), (450, 800), (440, 1000))], s.t("jugular") - 0.2, s.start + s.dur - 1.7, DEOXY)
    end(s, p(400, 680), 2.2)

    # ---------------- ARM
    s = sc["arm"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.label("SUBCLAVIAN", p(80, 335), 110, s.t("subclavian") - 0.3, OXY, 32)
    g.say("-> AXILLARY (armpit)", LX, 190, 28, OXY, s.t("axillary") - 0.3)
    g.label("BRACHIAL", p(330, 380), 270, s.t("brachial") - 0.3, OXY, 34)
    g.label("RADIAL: thumb side", p(780, 420), 360, s.t("radial") - 0.3, OXY, 30)
    g.label("ULNAR: little finger", p(780, 470), 440, s.t("ulnar") - 0.3, OXY, 30)
    g.label("PALMAR ARCHES", p(950, 450), 520, s.t("arches") - 0.3, OXY, 30)
    panel(600, 870, s.t("veins") - 0.3)
    g.label("CEPHALIC (thumb side)", p(400, 330), 650, s.t("cephalic") - 0.3, DEOXY, 26)
    g.say("BASILIC (little finger)", LX, 720, 26, DEOXY, s.t("basilic") - 0.3)
    g.label("MEDIAN CUBITAL", p(560, 420), 800, s.t("median") - 0.3, DEOXY, 30)
    g.say("= blood tests", LX, 900, 34, WARN, s.t("tests") - 0.3)
    flow([p(x, y) for x, y in ((80, 335), (250, 360), (450, 400), (650, 420), (850, 440), (950, 450))], s.start + 0.4, s.t("veins"), OXY)
    flow([p(x, y) for x, y in ((900, 430), (700, 400), (560, 420), (400, 330), (250, 290))], s.t("veins") - 0.2, s.start + s.dur - 1.7, DEOXY)
    end(s, p(560, 420), 2.4)

    # ---------------- LEG
    s = sc["leg"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("external iliac ->", LX, 110, 30, OXY, s.t("external") - 0.3)
    g.label("FEMORAL (groin)", p(480, 230), 200, s.t("femoral") - 0.3, OXY, 34)
    g.label("POPLITEAL (behind knee)", p(440, 690), 310, s.t("popliteal") - 0.3, OXY, 28)
    g.label("TIBIAL arteries", p(425, 870), 410, s.t("tibial") - 0.3, OXY, 32)
    panel(510, 760, s.t("saphenous") - 0.3)
    g.label("GREAT SAPHENOUS", p(540, 560), 570, s.t("saphenous") - 0.3, DEOXY, 32)
    g.say("LONGEST vein", LX, 650, 34, DEOXY, s.t("longest") - 0.3)
    g.say("used for BYPASS grafts", LX, 720, 28, PURPLE, s.t("bypass") - 0.3)
    flow([p(x, y) for x, y in ((490, 120), (475, 300), (455, 500), (440, 690), (425, 870), (430, 1030))], s.start + 0.4, s.t("saphenous"), OXY)
    flow([p(x, y) for x, y in ((470, 1000), (510, 800), (530, 600), (530, 400), (510, 200))], s.t("saphenous") - 0.2, s.start + s.dur - 1.7, DEOXY)
    end(s, p(440, 690), 2.2)

    # ---------------- SUPERFICIAL vs DEEP veins, DVT
    s = sc["deep"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("2 sets of leg veins", LX, 110, 38, MAROON, s.start + 0.3)
    g.label("SUPERFICIAL: under skin", p(540, 560), 220, s.t("superficial") - 0.3, DEOXY, 28)
    g.label("DEEP: inside muscles", p(470, 450), 330, s.t("deep") - 0.3, DEOXY, 30)
    panel(440, 640, s.t("clot") - 0.3, PINK)
    g.label("CLOT = DVT", p(450, 640), 500, s.t("clot") - 0.3, WARN, 40)
    g.say("deep vein thrombosis", LX, 580, 28, WARN, s.t("thrombosis") - 0.3)
    g.say("piece -> LUNGS", LX, 720, 38, WARN, s.t("lungs") - 0.3)
    g.say("long trips: MOVE your legs", LX, 840, 28, GREEN_T, s.t("sitting") - 0.3)
    cv.glow(s.t("clot"), p(450, 640), 3.0, 60, (230, 80, 80))
    flow([p(x, y) for x, y in ((450, 640), (470, 450), (490, 250), (500, 60))], s.t("piece") - 0.2, s.t("sitting"), WARN, 6)
    end(s, p(450, 640), 2.2)

    # ---------------- RETURN: venae cavae + portal vein
    s = sc["return"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.label("SUPERIOR VENA CAVA", p(310, 240), 130, s.t("superior") - 0.3, DEOXY, 30)
    g.say("head - neck - arms - chest", LX, 210, 26, DEOXY, s.t("head") - 0.3)
    g.label("INFERIOR VENA CAVA", p(310, 900), 310, s.t("inferior") - 0.3, DEOXY, 30)
    g.say("largest vein", LX, 390, 30, DEOXY, s.t("largest") - 0.3)
    g.label("-> RIGHT ATRIUM", p(380, 380), 470, s.t("right") - 0.3, PURPLE, 32)
    panel(570, 860, s.t("detour") - 0.3)
    g.say("gut blood: DETOUR", LX, 620, 32, GOLD_T, s.t("detour") - 0.3)
    g.label("HEPATIC PORTAL VEIN", p(380, 700), 690, s.t("portal") - 0.3, GOLD_T, 28)
    g.label("LIVER cleans + processes", p(330, 540), 780, s.t("liver") - 0.3, GOLD_T, 26)
    flow([p(x, y) for x, y in ((310, 80), (310, 200), (320, 330))], s.t("superior") - 0.2, s.start + s.dur - 1.7, DEOXY)
    flow([p(x, y) for x, y in ((310, 1080), (310, 900), (310, 700), (320, 450))], s.t("inferior") - 0.2, s.start + s.dur - 1.7, DEOXY)
    flow([p(x, y) for x, y in ((420, 850), (390, 760), (370, 650), (350, 560))], s.t("portal") - 0.2, s.start + s.dur - 1.7, GOLD_T, 7)
    end(s, p(370, 650), 2.0)

    # ---------------- UPHILL: valves + calf pump
    s = sc["uphill"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("UPHILL: ~4 feet", LX, 110, 40, MAROON, s.t("climb") - 0.3)
    g.say("against GRAVITY", LX, 180, 34, MAROON, s.t("gravity") - 0.3)
    g.say("vein pressure = LOW", LX, 270, 32, DEOXY, s.t("pressure") - 0.3)
    g.label("1 ONE-WAY VALVES", p(530, 450), 380, s.t("valves") - 0.3, PURPLE, 32)
    g.label("2 CALF MUSCLE PUMP", p(460, 820), 480, s.t("muscle") - 0.3, GREEN_T, 32)
    panel(580, 750, s.t("second") - 0.3)
    g.say("calf = 2nd HEART", LX, 660, 42, GREEN_T, s.t("second") - 0.3)
    g.say("~2/3 of blood in VEINS", LX, 840, 30, DEOXY, s.t("thirds") - 0.3)
    beat(cv, s.t("squeeze") - 0.2, s.start + s.dur - 1.7, p(460, 820), period=1.2, r=80, col=(120, 200, 130))
    flow([p(x, y) for x, y in ((470, 1000), (510, 800), (530, 600), (530, 400), (510, 200))], s.start + 0.4, s.start + s.dur - 1.7, DEOXY, sp=1.6)
    end(s, p(460, 820), 2.2)

    # ---------------- 8 PULSE POINTS
    s = sc["pulse"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    g.say("8 PULSE POINTS", LX, 110, 44, OXY, s.t("eight") - 0.3)
    pts = [("temporal", "TEMPORAL", (395, 128)), ("carotid", "CAROTID", (408, 228)), ("brachial", "BRACHIAL", (318, 452)),
           ("radial", "RADIAL", (278, 573)), ("femoral", "FEMORAL", (400, 605)), ("popliteal", "POPLITEAL", (462, 815)),
           ("posterior", "POSTERIOR TIBIAL", (393, 1015)), ("dorsalis", "DORSALIS PEDIS", (378, 1048))]
    for k, (w, name, xy) in enumerate(pts):
        g.label(f"{k + 1} {name}", p(*xy), 200 + 88 * k, s.t(w) - 0.3, OXY, 30)
        beat(cv, s.t(w), s.start + s.dur - 1.7, p(*xy), r=34)
    end(s, None, zz=1.05)

    # ---------------- HOW TO CHECK
    s = sc["check"]; p = mk(8)
    g.picture(shot(8), s.start - 0.6)
    g.label("INDEX + MIDDLE fingertips", p(450, 330), 120, s.t("index") - 0.3, BLUE_T, 28)
    g.label("thumb side of wrist", p(440, 360), 220, s.t("thumb") - 0.3, OXY, 30)
    panel(300, 460, s.t("use") - 0.3, PINK)
    g.say("NOT your thumb", LX, 360, 40, WARN, s.t("use") - 0.3)
    g.say("(it has its own pulse)", LX, 420, 26, WARN, s.t("own") - 0.3)
    g.say("count 30 s x 2", LX, 530, 38, PURPLE, s.t("thirty") - 0.3)
    panel(600, 760, s.t("sixty") - 0.3)
    g.say("adult at rest:", LX, 650, 28, PURPLE, s.t("rest") - 0.3)
    g.say("60 - 100 / min", LX, 720, 42, PURPLE, s.t("sixty") - 0.3)
    g.say("irregular? count 60 s", LX, 830, 30, MAROON, s.t("irregular") - 0.3)
    g.say("emergency: CAROTID / baby: BRACHIAL", LX - 10, 920, 22, GREEN_T, s.t("emergency") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(450, 330), r=90)
    end(s, p(450, 330), 2.0)

    # ---------------- FETAL CIRCULATION
    s = sc["fetal"]; p = mk(9)
    g.picture(shot(9), s.start - 0.6)
    g.say("BEFORE BIRTH", LX, 110, 46, MAROON, s.t("before") - 0.3)
    g.label("lungs: full of FLUID", p(360, 700), 220, s.t("fluid") - 0.3, BLUE_T, 30)
    g.label("PLACENTA = oxygen", p(500, 380), 330, s.t("placenta") - 0.3, OXY, 32)
    g.label("UMBILICAL CORD: 3 vessels", p(410, 520), 440, s.t("three") - 0.3, PURPLE, 26)
    panel(540, 780, s.t("vein") - 0.3)
    g.say("1 VEIN: O2-rich -> baby", LX, 600, 30, OXY, s.t("vein") - 0.3)
    g.say("2 ARTERIES: back to placenta", LX, 680, 26, DEOXY, s.t("arteries") - 0.3)
    g.say("vein = TOWARD the heart", LX, 860, 32, GREEN_T, s.t("toward") - 0.3)
    flow([p(x, y) for x, y in ((510, 360), (470, 440), (430, 500), (400, 560))], s.t("vein") - 0.2, s.start + s.dur - 1.7, OXY, 7)
    end(s, p(430, 500), 2.4)

    # ---------------- 3 SHORTCUTS
    s = sc["shunts"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("3 SHORTCUTS", LX, 110, 46, MAROON, s.t("shortcuts") - 0.3)
    g.say("1 DUCTUS VENOSUS", LX, 210, 32, GOLD_T, s.t("venosus") - 0.3)
    g.say("skips the LIVER", LX, 270, 28, GOLD_T, s.t("liver") - 0.3)
    g.label("2 FORAMEN OVALE", p(300, 470), 380, s.t("foramen") - 0.3, PURPLE, 34)
    g.say("right -> left atrium", LX, 450, 28, PURPLE, s.t("between") - 0.3)
    g.label("3 DUCTUS ARTERIOSUS", p(560, 340), 570, s.t("arteriosus") - 0.3, OXY, 30)
    g.say("pulmonary trunk -> aorta", LX, 640, 26, OXY, s.t("joining") - 0.3)
    panel(730, 880, s.t("lungs", 2) - 0.3, PINK)
    g.say("= SKIP THE LUNGS", LX, 810, 40, WARN, s.t("lungs", 2) - 0.3)
    flow([p(x, y) for x, y in ((210, 470), (260, 480), (320, 470), (380, 450))], s.t("foramen") - 0.2, s.start + s.dur - 1.7, OXY, 7)
    flow([p(x, y) for x, y in ((470, 520), (500, 420), (540, 350), (600, 300))], s.t("arteriosus") - 0.2, s.start + s.dur - 1.7, OXY, 7)
    end(s, p(300, 470), 2.2)

    # ---------------- AT BIRTH
    s = sc["birth"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("FIRST BREATH", LX, 110, 46, BLUE_T, s.t("breath") - 0.3)
    g.say("lungs fill, L atrium pressure UP", LX - 10, 200, 24, BLUE_T, s.t("pressure") - 0.3)
    g.label("flap SHUTS foramen ovale", p(300, 470), 300, s.t("flap") - 0.3, PURPLE, 26)
    g.say("-> FOSSA OVALIS (dent)", LX, 380, 30, PURPLE, s.t("fossa") - 0.3)
    g.label("ductus closes: days 1-3", p(560, 340), 490, s.t("closes") - 0.3, OXY, 28)
    g.say("-> a LIGAMENT", LX, 570, 32, OXY, s.t("ligament") - 0.3)
    panel(660, 880, s.t("four") - 0.3, PINK)
    g.say("1 in 4 adults:", LX, 720, 34, WARN, s.t("four") - 0.3)
    g.say("PATENT FORAMEN OVALE", LX, 790, 30, WARN, s.t("patent") - 0.3)
    g.say("most never know", LX, 850, 26, WARN, s.t("never", 2) - 0.3)
    cv.glow(s.t("flap"), p(300, 470), 2.0, 70, (190, 150, 230))
    end(s, p(300, 470), 2.2)

    # ---------------- RENIN - ANGIOTENSIN - ALDOSTERONE
    s = sc["renin"]; p = mk(11)
    g.picture(shot(11), s.start - 0.6)
    g.say("HORMONES: hours to days", LX, 110, 30, MAROON, s.t("hormones") - 0.3)
    g.label("KIDNEY senses pressure", p(330, 560), 210, s.t("kidneys") - 0.3, OXY, 28)
    g.say("pressure DROPS ->", LX, 300, 32, WARN, s.t("drops") - 0.3)
    g.say("RENIN", LX, 370, 44, GREEN_T, s.t("renin") - 0.3)
    g.say("-> ANGIOTENSIN II", LX, 450, 34, GOLD_T, s.t("angiotensin") - 0.3)
    g.label("squeezes small ARTERIES", p(700, 400), 530, s.t("squeezes") - 0.3, OXY, 28)
    panel(620, 860, s.t("adrenal") - 0.3)
    g.label("ADRENAL: ALDOSTERONE", p(470, 190), 680, s.t("aldosterone") - 0.3, GOLD_T, 28)
    g.say("keep SALT, water follows", LX, 750, 28, PURPLE, s.t("salt") - 0.3)
    g.say("= pressure UP", LX, 820, 34, WARN, s.t("higher") - 0.3)
    flow([p(x, y) for x, y in ((400, 500), (450, 560), (560, 600), (660, 620))], s.t("renin") - 0.2, s.start + s.dur - 1.7, LYMPH, 8)
    flow([p(x, y) for x, y in ((500, 200), (580, 250), (650, 330), (720, 400))], s.t("aldosterone") - 0.2, s.start + s.dur - 1.7, HORM, 8)
    end(s, p(470, 200), 2.0)

    # ---------------- ADH + ANP
    s = sc["trio"]; p = mk(12)
    g.picture(shot(12), s.start - 0.6)
    g.label("PITUITARY: ADH", p(430, 750), 130, s.t("pituitary") - 0.3, GOLD_T, 34)
    g.say("kidneys KEEP water", LX, 210, 30, GOLD_T, s.t("keep") - 0.3)
    g.say("less urine", LX, 270, 30, GOLD_T, s.t("urine") - 0.3)
    g.label("HEART: ANP", p(560, 200), 380, s.t("atrial") - 0.3, OXY, 36)
    g.say("atria STRETCH", LX, 450, 30, OXY, s.t("stretch") - 0.3)
    g.label("KIDNEY: lose salt + water", p(790, 730), 540, s.t("salt") - 0.3, BLUE_T, 26)
    g.say("vessels RELAX = pressure DOWN", LX - 10, 620, 24, BLUE_T, s.t("relaxes") - 0.3)
    panel(720, 880, s.t("medicines") - 0.3)
    g.say("BP medicines (ACE inhibitors)", LX - 10, 780, 24, PURPLE, s.t("medicines") - 0.3)
    g.say("block the renin chain", LX, 840, 28, PURPLE, s.t("blocking") - 0.3)
    flow([p(x, y) for x, y in ((450, 760), (480, 760), (510, 720), (520, 680))], s.t("pituitary") - 0.2, s.t("heart"), HORM, 7)
    flow([p(x, y) for x, y in ((590, 300), (570, 380), (540, 450), (520, 520))], s.t("atrial") - 0.2, s.start + s.dur - 1.7, OXY, 7)
    end(s, p(520, 650), 2.0)

    # ---------------- CAPILLARY EXCHANGE
    s = sc["capillary"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("why do ankles SWELL?", LX, 110, 36, MAROON, s.t("ankles") - 0.3)
    g.label("ARTERY END: pushed OUT", p(310, 440), 220, s.t("pushes") - 0.3, OXY, 28)
    g.say("O2 + nutrients -> cells", LX, 300, 28, OXY, s.t("oxygen") - 0.3)
    g.label("VEIN END: pulled BACK", p(890, 400), 400, s.t("pull") - 0.3, DEOXY, 28)
    g.say("by ALBUMIN (protein)", LX, 480, 30, DEOXY, s.t("albumin") - 0.3)
    panel(570, 760, s.t("fifteen") - 0.3, PINK)
    g.say("~15% STAYS behind", LX, 640, 36, WARN, s.t("fifteen") - 0.3)
    g.label("LYMPH: ~3 L / day", p(650, 560), 830, s.t("lymph") - 0.3, LYMPH, 32)
    flow([p(x, y) for x, y in ((300, 440), (310, 500), (330, 560), (360, 620))], s.t("pushes") - 0.2, s.start + s.dur - 1.7, (120, 170, 230), 8, sp=0.9)
    flow([p(x, y) for x, y in ((860, 300), (870, 340), (880, 380), (890, 410))], s.t("pull") - 0.2, s.start + s.dur - 1.7, (120, 170, 230), 8, sp=0.9)
    flow([p(x, y) for x, y in ((450, 620), (600, 620), (760, 580), (920, 540))], s.t("lymph") - 0.2, s.start + s.dur - 1.7, LYMPH, 7)
    flow([p(x, y) for x, y in ((40, 440), (300, 440), (600, 420), (1100, 360))], s.start + 0.4, s.start + s.dur - 1.7, OXY, 6)
    end(s, p(650, 560), 2.0)

    # ---------------- EDEMA
    s = sc["edema"]; p = mk(14)
    g.picture(shot(14), s.start - 0.6)
    g.say("EDEMA = fluid in tissues", LX, 110, 30, MAROON, s.t("edema") - 0.3)
    g.label("PITTING: dent stays", p(760, 415), 220, s.t("dent") - 0.3, WARN, 32)
    g.label("normal leg", p(380, 500), 330, s.t("press") - 0.3, GREEN_T, 30)
    g.say("CAUSES:", LX, 430, 32, PURPLE, s.t("causes") - 0.3)
    g.say("- standing / sitting still", LX, 490, 26, PURPLE, s.t("standing") - 0.3)
    g.say("- weak heart", LX, 540, 26, PURPLE, s.t("weak") - 0.3)
    g.say("- kidney / liver: low albumin", LX, 590, 24, PURPLE, s.t("kidney") - 0.3)
    g.say("- medicines, pregnancy", LX, 640, 26, PURPLE, s.t("medicines") - 0.3)
    g.say("- blocked lymph", LX, 690, 26, PURPLE, s.t("lymph") - 0.3)
    panel(760, 900, s.t("raising") - 0.3)
    g.say("mild: legs UP, WALK, less SALT", LX - 10, 830, 22, GREEN_T, s.t("raising") - 0.3)
    cv.glow(s.t("dent"), p(760, 430), 2.5, 60, (240, 160, 120))
    end(s, p(760, 600), 2.0)

    # ---------------- WARNING SIGNS
    s = sc["warning"]; p = mk(14)
    g.picture(shot(14), s.start - 0.6)
    g.say("SWELLING WARNINGS", LX, 110, 38, WARN, s.start + 0.3)
    g.label("ONE leg: pain, warm, red", p(760, 650), 220, s.t("only") - 0.3, WARN, 26)
    g.say("= possible DVT", LX, 300, 32, WARN, s.t("clot") - 0.3)
    g.say("call your doctor TODAY", LX, 370, 30, PURPLE, s.t("doctor") - 0.3)
    panel(450, 700, s.t("shortness") - 0.3, PINK)
    g.say("+ short of breath / chest pain", LX - 10, 510, 22, WARN, s.t("shortness") - 0.3)
    g.say("CALL EMERGENCY NOW", LX, 590, 36, WARN, s.t("emergency") - 0.3)
    g.say("clot may be in the LUNGS", LX, 660, 26, WARN, s.t("lungs") - 0.3)
    g.say("lips / tongue / throat", LX, 780, 28, MAROON, s.t("lips") - 0.3)
    g.say("+ trouble breathing = 911", LX, 840, 28, MAROON, s.t("trouble") - 0.3)
    cv.glow(s.t("only"), p(760, 650), 3.0, 90, (230, 80, 80))
    end(s, None, zz=1.06)

    # ---------------- RECAP
    s = sc["recap"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("arteries AWAY, veins BACK", LX, 110, 30, MAROON, s.t("arteries") - 0.3)
    g.say("aorta: arch -> legs", LX, 180, 32, OXY, s.t("aorta") - 0.3)
    g.say("2 venae cavae home", LX, 240, 32, DEOXY, s.t("venae") - 0.3)
    g.say("8 pulse points", LX, 300, 32, OXY, s.t("eight") - 0.3)
    g.say("before birth: 3 shortcuts", LX, 360, 30, PURPLE, s.t("shortcuts") - 0.3)
    g.say("hormones set pressure", LX, 420, 30, GOLD_T, s.t("hormones") - 0.3)
    g.say("undrained fluid = swelling", LX, 480, 28, WARN, s.t("swells") - 0.3)
    g.say("education only, not medical advice", LX - 10, 560, 20, MAROON, s.t("education") - 0.3)
    tn = s.t("next") - 0.6
    panel(640, 900, tn)
    g.say("NEXT: vessel diseases", LX, 700, 32, PURPLE, tn)
    g.say("stroke - poor leg circulation", LX, 770, 24, PURPLE, s.t("stroke") - 0.3)
    g.say("rheumatic heart - fainting", LX, 830, 24, PURPLE, s.t("rheumatic") - 0.3)
    beat(cv, s.start + 0.5, s.start + s.dur - 1.7, p(440, 360))
    flow([p(x, y) for x, y in ((440, 380), (440, 500), (430, 620), (400, 760), (380, 950))], s.start + 0.5, s.start + s.dur - 1.7, OXY)
    g.drift(s, 0.8, 0.5)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def build_short(n):
    sc, t0 = NU.load(EP / f"short{n}")
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)
    if n == 1:
        p = mk(8)
        s = sc["case"]
        g.picture(shot(8), 0.0, 0.3)
        g.say("NEVER your THUMB", LX, 260, 44, WARN, s.t("thumb") - 0.3)
        g.say("it has its own pulse", LX, 360, 32, WARN, s.t("own") - 0.3)
        s = sc["turn"]
        g.say("use 2 FINGERTIPS", LX, 520, 40, BLUE_T, s.t("fingertips") - 0.4)
        g.say("8 pulse points = ?", LX, 660, 44, GOLD_T, s.t("eight") - 0.4)
        beat(cv, 0.4, t0, p(450, 330), r=90)
        push(bd, 0.5, 1.1, t0 - 1, 480)
    else:
        p = mk(10)
        s = sc["case"]
        g.picture(shot(10), 0.0, 0.3)
        g.say("a HOLE in the heart", LX, 260, 40, WARN, s.t("hole") - 0.3)
        g.say("on PURPOSE", LX, 340, 40, WARN, s.t("supposed") - 0.3)
        cv.glow(s.t("hole"), p(300, 470), 3.0, 70, (190, 150, 230))
        s = sc["turn"]
        g.say("skips the LUNGS", LX, 480, 36, BLUE_T, s.t("skip") - 0.3)
        g.say("1 in 4: stays open", LX, 560, 34, PURPLE, s.t("four") - 0.3)
        g.say("what shuts it?", LX, 680, 46, GOLD_T, s.t("shuts") - 0.5)
        cv.flow([p(x, y) for x, y in ((210, 470), (260, 480), (320, 470), (380, 450))], 0.5, t0, 1.2, OXY, 7, 3)
        g.focus(s.start + s.dur, p(300, 470), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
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
