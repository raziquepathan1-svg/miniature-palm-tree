"""R1: anatomy of the respiratory system: nose, sinuses, pharynx, epiglottis, larynx, vocal folds, trachea, cilia, bronchial tree, alveoli, lobes, pleura, diaphragm.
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "resp1")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "r1"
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
FILES = {1: "d01_bodymap", 2: "d02_nose", 3: "d03_sinuses", 4: "d04_pharynx", 5: "d05_epiglottis", 6: "d06_larynx", 7: "d07_vocal",
         8: "d08_trachea", 9: "d09_cilia", 10: "d10_bronchi", 11: "d11_alveoli", 12: "d12_lobes", 13: "d13_ribcage", 14: "d14_pleura", 15: "d15_diaphragm"}
EID = "resp1"
SHORT_TITLES = {1: "Why Does Food Go Down the Wrong Pipe?", 2: "Why Is Your Left Lung Smaller?"}
SHORT_Q = {1: "So what stops food from falling into your lungs?", 2: "So what is taking up that space in your chest?"}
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


AIR = (80, 150, 225)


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

    def flow(pts, t0_, t1_, col=AIR, n=9, w=3, sp=1.2):
        cv.flow(pts, t0_, t1_, sp, col, n, w)

    def breathe(cv_, t0_, t1_, pt, period=4.0, r=90, col=(150, 200, 245)):
        k = 0
        while t0_ + period * k < t1_:
            cv_.glow(t0_ + period * k, pt, period * 0.5, r, col)
            k += 1

    BREATH = ((600, 290), (540, 250), (470, 330), (440, 470), (440, 600), (330, 700))

    # ---------------- HOOK
    s = sc["hook"]; p = mk(1)
    g.picture(shot(1), 0.0, 0.4)
    g.say("lungs have NO MUSCLE", LX, 120, 40, WARN, s.t("muscle") - 0.3)
    g.label("LEFT lung is SMALLER", p(570, 720), 210, s.t("left") - 0.3, PURPLE, 30)
    g.say("air sacs > all your SKIN", LX, 300, 32, BLUE_T, s.t("skin") - 0.3)
    panel(420, 840, s.t("today") - 0.3)
    g.say("NEW SYSTEM:", LX, 480, 30, PURPLE, s.t("brand") - 0.3)
    g.say("THE BREATHING SYSTEM", LX, 550, 36, BLUE_T, s.t("breathing") - 0.3)
    g.say("one breath: nose ->", LX, 650, 30, MAROON, s.t("follow") - 0.3)
    g.say("deepest air sac", LX, 710, 30, MAROON, s.t("deepest") - 0.3)
    g.say("+ every part named", LX, 780, 28, GREEN_T, s.t("name") - 0.3)
    flow([p(x, y) for x, y in BREATH], s.start + 0.4, s.start + s.dur - 1.7)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(440, 720), r=140)
    end(s, None)

    # ---------------- MAP (same picture)
    s = sc["map"]; p = mk(1)
    g.say("RESPIRATORY SYSTEM", LX, 110, 38, MAROON, s.t("respiratory") - 0.3)
    panel(190, 420, s.t("upper") - 0.3)
    g.say("UPPER AIRWAY:", LX, 240, 30, PURPLE, s.t("upper") - 0.3)
    g.label("nose - sinuses", p(570, 270), 300, s.t("nose") - 0.3, PURPLE, 28)
    g.label("throat - voice box", p(445, 470), 360, s.t("throat") - 0.3, PURPLE, 28)
    panel(450, 640, s.t("lower") - 0.3, PINK)
    g.say("LOWER AIRWAY:", LX, 500, 30, BLUE_T, s.t("lower") - 0.3)
    g.label("windpipe - bronchi - lungs", p(440, 600), 570, s.t("windpipe") - 0.3, BLUE_T, 26)
    g.label("air sacs: O2 -> BLOOD", p(330, 760), 690, s.t("sacs") - 0.3, OXY, 28)
    g.label("DIAPHRAGM powers it", p(440, 885), 790, s.t("diaphragm") - 0.3, GREEN_T, 30)
    flow([p(x, y) for x, y in BREATH], s.start + 0.4, s.start + s.dur - 1.7)
    end(s, p(540, 270), 2.0)

    # ---------------- NOSE
    s = sc["nose"]; p = mk(2)
    g.picture(shot(2), s.start - 0.6)
    g.say("THE NOSE", LX, 110, 44, MAROON, s.t("nostrils") - 0.3)
    g.label("NASAL CAVITY", p(640, 330), 200, s.t("nasal") - 0.3, PURPLE, 32)
    g.say("split by the SEPTUM", LX, 280, 28, PURPLE, s.t("septum") - 0.3)
    g.label("hairs catch DUST", p(840, 580), 360, s.t("hairs") - 0.3, GOLD_T, 30)
    g.label("TURBINATES (conchae)", p(620, 420), 450, s.t("turbinates") - 0.3, BLUE_T, 30)
    g.say("air SWIRLS on wet lining", LX - 10, 530, 26, BLUE_T, s.t("swirl") - 0.3)
    panel(610, 800, s.t("warmer") - 0.3)
    g.say("WARMER - MOIST - CLEANER", LX - 10, 680, 26, GREEN_T, s.t("warmer") - 0.3)
    g.label("roof: SMELL cells", p(600, 250), 760, s.t("smell") - 0.3, PURPLE, 28)
    flow([p(x, y) for x, y in ((1000, 700), (870, 580), (760, 470), (640, 380), (500, 370), (380, 420))], s.start + 0.4, s.start + s.dur - 1.7)
    cv.glow(s.t("smell"), p(600, 250), 3.0, 60, (200, 160, 240))
    end(s, None)

    # ---------------- SINUSES
    s = sc["sinus"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("PARANASAL SINUSES", LX, 110, 38, MAROON, s.t("paranasal") - 0.3)
    g.say("4 pairs, air-filled", LX, 180, 30, MAROON, s.t("four") - 0.3)
    g.label("FRONTAL", p(490, 400), 270, s.t("frontal") - 0.3, BLUE_T, 32)
    g.label("MAXILLARY (largest)", p(530, 650), 360, s.t("maxillary") - 0.3, BLUE_T, 30)
    g.label("ETHMOID", p(450, 520), 450, s.t("ethmoid") - 0.3, BLUE_T, 32)
    g.say("SPHENOID (deeper)", LX, 530, 30, BLUE_T, s.t("sphenoid") - 0.3)
    g.say("lighter skull - voice - mucus", LX - 10, 610, 24, PURPLE, s.t("lighter") - 0.3)
    panel(690, 870, s.t("swelling") - 0.3, PINK)
    g.say("drainage BLOCKED", LX, 750, 32, WARN, s.t("swelling") - 0.3)
    g.say("= SINUSITIS", LX, 820, 34, WARN, s.t("sinusitis") - 0.3)
    for xy in ((370, 400), (490, 400), (330, 650), (530, 650)):
        cv.glow(s.start + 0.6, p(*xy), s.dur - 2.5, 55, (150, 200, 245))
    end(s, None)

    # ---------------- PHARYNX
    s = sc["pharynx"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("THE THROAT = PHARYNX", LX, 110, 34, MAROON, s.t("pharynx") - 0.3)
    g.say("about 5 inches long", LX, 180, 28, MAROON, s.t("five") - 0.3)
    g.label("NASOPHARYNX", p(560, 300), 270, s.t("nasopharynx") - 0.3, PURPLE, 30)
    g.label("OROPHARYNX", p(470, 470), 360, s.t("oropharynx") - 0.3, PURPLE, 30)
    g.label("LARYNGOPHARYNX", p(450, 620), 450, s.t("laryngopharynx") - 0.3, PURPLE, 28)
    panel(530, 720, s.t("surprise") - 0.3, PINK)
    g.say("AIR + FOOD share it", LX, 590, 32, WARN, s.t("share") - 0.3)
    g.label("WINDPIPE (front): air", p(480, 790), 660, s.t("front") - 0.3, BLUE_T, 26)
    g.label("ESOPHAGUS (back): food", p(400, 790), 760, s.t("esophagus") - 0.3, (220, 120, 70), 26)
    g.say("tonsils + adenoids GUARD", LX - 10, 850, 26, GREEN_T, s.t("tonsils") - 0.3)
    flow([p(x, y) for x, y in ((960, 320), (800, 330), (560, 330), (470, 480), (480, 650), (490, 800))], s.start + 0.4, s.start + s.dur - 1.7)
    flow([p(x, y) for x, y in ((930, 420), (700, 400), (480, 420), (420, 600), (400, 800))], s.t("food") - 0.2, s.start + s.dur - 1.7, (225, 120, 80), 7)
    end(s, None)

    # ---------------- EPIGLOTTIS
    s = sc["epiglottis"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("why doesn't food fall in?", LX - 10, 110, 30, MAROON, s.t("food") - 0.3)
    g.label("voice box RISES", p(560, 700), 200, s.t("rises") - 0.3, PURPLE, 30)
    g.label("EPIGLOTTIS folds down", p(530, 540), 300, s.t("epiglottis") - 0.3, GREEN_T, 30)
    g.label("food -> ESOPHAGUS", p(470, 620), 400, s.t("slides") - 0.3, (220, 120, 70), 30)
    g.say("'wrong pipe' -> COUGH", LX, 500, 30, GOLD_T, s.t("wrong") - 0.3)
    panel(590, 870, s.t("cannot") - 0.3, PINK)
    g.say("can't cough, speak, breathe", LX - 10, 650, 26, WARN, s.t("cannot") - 0.3)
    g.say("= CHOKING", LX, 720, 40, WARN, s.t("choking") - 0.3)
    g.say("CALL EMERGENCY NOW", LX, 810, 32, WARN, s.t("emergency") - 0.3)
    flow([p(x, y) for x, y in ((520, 380), (470, 520), (450, 650), (430, 800))], s.start + 0.4, s.start + s.dur - 1.7, (225, 120, 80), 6, sp=0.8)
    cv.glow(s.t("epiglottis"), p(530, 540), 3.0, 55, (140, 210, 150))
    end(s, p(530, 560), 2.0)

    # ---------------- LARYNX
    s = sc["larynx"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("VOICE BOX = LARYNX", LX, 110, 38, MAROON, s.t("larynx") - 0.3)
    g.say("made of CARTILAGE", LX, 180, 30, MAROON, s.t("cartilage") - 0.3)
    g.label("THYROID CARTILAGE", p(560, 450), 280, s.t("thyroid") - 0.3, PURPLE, 30)
    g.label("ADAM'S APPLE", p(430, 380), 380, s.t("adam") - 0.3, PURPLE, 32)
    g.say("larger in males at puberty", LX - 10, 460, 24, PURPLE, s.t("males") - 0.3)
    g.label("CRICOID ring", p(430, 640), 550, s.t("cricoid") - 0.3, BLUE_T, 32)
    g.label("HYOID bone", p(560, 260), 650, s.t("hyoid") - 0.3, GOLD_T, 32)
    panel(740, 880, s.t("feel") - 0.3)
    g.say("moves UP when you swallow", LX - 10, 810, 26, GREEN_T, s.t("swallow") - 0.3)
    cv.glow(s.t("adam"), p(430, 380), 3.0, 60, (200, 160, 240))
    end(s, p(430, 420), 1.8)

    # ---------------- VOCAL FOLDS
    s = sc["vocal"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    g.say("VOCAL FOLDS (cords)", LX, 110, 36, MAROON, s.t("vocal") - 0.3)
    g.label("BREATHING: open V", p(330, 640), 220, s.t("breathe") - 0.3, BLUE_T, 30)
    g.label("SPEAKING: closed", p(1010, 640), 320, s.t("speak") - 0.3, PURPLE, 30)
    g.say("air makes them VIBRATE", LX, 420, 30, PURPLE, s.t("vibrate") - 0.3)
    g.say("= YOUR VOICE", LX, 490, 36, PURPLE, s.t("voice") - 0.3)
    panel(570, 760, s.t("tighter") - 0.3)
    g.say("tighter, thinner -> HIGH", LX, 630, 28, GOLD_T, s.t("tighter") - 0.3)
    g.say("longer, thicker -> DEEP", LX, 700, 28, GOLD_T, s.t("longer") - 0.3)
    g.say("mouth, tongue, lips -> words", LX - 10, 830, 24, GREEN_T, s.t("tongue") - 0.3)
    flow([p(x, y) for x, y in ((330, 700), (330, 500), (330, 300), (330, 120))], s.start + 0.4, s.t("speak"), AIR, 7)
    beat(cv, s.t("vibrate"), s.start + s.dur - 1.7, p(1010, 380), period=0.3, r=60, col=(200, 160, 240))
    end(s, None)

    # ---------------- TRACHEA
    s = sc["trachea"]; p = mk(8)
    g.picture(shot(8), s.start - 0.6)
    g.say("WINDPIPE = TRACHEA", LX, 110, 38, MAROON, s.t("trachea") - 0.3)
    g.label("16-20 C-shaped RINGS", p(500, 600), 210, s.t("sixteen") - 0.3, BLUE_T, 30)
    g.say("never collapses", LX, 300, 30, BLUE_T, s.t("collapses") - 0.3)
    g.say("open back faces ESOPHAGUS", LX - 10, 370, 26, PURPLE, s.t("backward") - 0.3)
    g.label("splits in TWO", p(430, 880), 470, s.t("splits") - 0.3, MAROON, 32)
    panel(560, 860, s.t("right") - 0.3, PINK)
    g.label("RIGHT main bronchus", p(230, 960), 620, s.t("right") - 0.3, WARN, 30)
    g.say("wider, shorter, more vertical", LX - 10, 690, 24, WARN, s.t("wider") - 0.3)
    g.say("inhaled objects -> RIGHT", LX, 780, 30, WARN, s.t("inhaled") - 0.3)
    flow([p(x, y) for x, y in ((430, 60), (430, 400), (430, 800), (300, 930), (220, 990))], s.start + 0.4, s.start + s.dur - 1.7)
    flow([p(x, y) for x, y in ((430, 60), (430, 400), (430, 800), (560, 930), (640, 990))], s.start + 0.4, s.start + s.dur - 1.7, AIR, 6)
    end(s, None)

    # ---------------- CILIA
    s = sc["cilia"]; p = mk(9)
    g.picture(shot(9), s.start - 0.6)
    g.say("the LINING, zoomed in", LX, 110, 34, MAROON, s.t("zoom") - 0.3)
    g.label("CILIA (tiny hairs)", p(820, 330), 210, s.t("cilia") - 0.3, PURPLE, 30)
    g.label("GOBLET cells: mucus", p(470, 430), 310, s.t("goblet") - 0.3, GOLD_T, 30)
    g.label("dust + germs TRAPPED", p(700, 240), 410, s.t("trapped") - 0.3, MAROON, 28)
    g.say("swept UP to the throat", LX, 500, 30, BLUE_T, s.t("sweeping") - 0.3)
    panel(580, 700, s.t("escalator") - 0.3)
    g.say("MUCUS ESCALATOR", LX, 640, 38, GREEN_T, s.t("escalator") - 0.3)
    panel(740, 880, s.t("tobacco") - 0.3, PINK)
    g.say("SMOKE damages cilia", LX, 790, 32, WARN, s.t("tobacco") - 0.3)
    g.say("-> smoker's cough", LX, 850, 28, WARN, s.t("smokers") - 0.3)
    flow([p(x, y) for x, y in ((300, 330), (500, 290), (700, 250), (900, 200), (1100, 150))], s.t("beat") - 0.2, s.start + s.dur - 1.7, GOLD_T, 8, sp=0.9)
    end(s, None)

    # ---------------- BRONCHIAL TREE
    s = sc["bronchi"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("the BRONCHIAL TREE", LX, 110, 38, MAROON, s.t("tree") - 0.3)
    g.label("MAIN bronchus", p(340, 470), 200, s.t("main") - 0.3, BLUE_T, 30)
    g.label("LOBAR bronchi", p(250, 600), 290, s.t("lobar") - 0.3, BLUE_T, 30)
    g.say("-> SEGMENTAL bronchi", LX, 370, 30, BLUE_T, s.t("segmental") - 0.3)
    g.label("BRONCHIOLES (<1 mm)", p(170, 760), 450, s.t("bronchioles") - 0.3, PURPLE, 28)
    g.say("NO cartilage - SMOOTH MUSCLE", LX - 10, 530, 24, PURPLE, s.t("cartilage") - 0.3)
    panel(610, 760, s.t("asthma") - 0.3, PINK)
    g.say("TIGHTENS in ASTHMA", LX, 680, 34, WARN, s.t("asthma") - 0.3)
    g.say("divides about 20 TIMES", LX, 830, 30, GREEN_T, s.t("twenty") - 0.3)
    flow([p(x, y) for x, y in ((430, 80), (430, 400), (330, 480), (250, 600), (180, 720))], s.start + 0.4, s.start + s.dur - 1.7)
    flow([p(x, y) for x, y in ((430, 80), (430, 400), (540, 480), (620, 600), (700, 740))], s.start + 0.4, s.start + s.dur - 1.7, AIR, 6)
    end(s, None)

    # ---------------- ALVEOLI
    s = sc["alveoli"]; p = mk(11)
    g.picture(shot(11), s.start - 0.6)
    g.say("ALVEOLI = air sacs", LX, 110, 38, MAROON, s.t("alveoli") - 0.3)
    g.say("HUNDREDS OF MILLIONS", LX, 180, 32, MAROON, s.t("hundreds") - 0.3)
    g.label("wall: ONE thin cell", p(760, 470), 280, s.t("cell") - 0.3, PURPLE, 30)
    g.label("CAPILLARY net", p(420, 380), 380, s.t("capillaries") - 0.3, OXY, 30)
    panel(460, 680, s.t("exchange") - 0.3)
    g.say("EXCHANGE ZONE", LX, 520, 34, GREEN_T, s.t("exchange") - 0.3)
    g.say("O2 -> blood", LX, 580, 32, OXY, s.t("oxygen") - 0.3)
    g.say("CO2 -> out", LX, 640, 32, DEOXY, s.t("carbon") - 0.3)
    g.say("SURFACTANT: no collapse", LX, 760, 30, GOLD_T, s.t("surfactant") - 0.3)
    flow([p(x, y) for x, y in ((200, 150), (330, 260), (500, 360), (680, 450), (760, 480))], s.start + 0.4, s.start + s.dur - 1.7)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(760, 480), r=110)
    end(s, p(760, 480), 2.0)

    # ---------------- LOBES
    s = sc["lobes"]; p = mk(12)
    g.picture(shot(12), s.start - 0.6)
    g.say("THE LUNGS", LX, 110, 44, MAROON, s.t("lungs") - 0.3)
    g.say("soft, spongy cones", LX, 180, 28, MAROON, s.t("spongy") - 0.3)
    g.label("RIGHT: 3 lobes", p(280, 450), 270, s.t("three") - 0.3, BLUE_T, 32)
    g.say("upper - middle - lower", LX, 340, 26, BLUE_T, s.t("middle") - 0.3)
    g.say("2 FISSURES (grooves)", LX, 400, 26, BLUE_T, s.t("fissures") - 0.3)
    g.label("LEFT: 2 lobes, 1 fissure", p(880, 450), 460, s.t("two", 3) - 0.3, PURPLE, 28)
    panel(500, 700, s.t("heart") - 0.3, PINK)
    g.label("CARDIAC NOTCH: heart", p(660, 560), 560, s.t("notch") - 0.3, WARN, 28)
    g.say("-> left lung SMALLER", LX, 640, 30, WARN, s.t("smaller") - 0.3)
    g.say("HILUM: the doorway", LX, 770, 30, GREEN_T, s.t("hilum") - 0.3)
    beat(cv, s.t("heart"), s.start + s.dur - 1.7, p(590, 520), period=0.85, r=60)
    end(s, None)

    # ---------------- CHEST
    s = sc["chest"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("WHERE are the lungs?", LX, 110, 36, MAROON, s.t("where") - 0.3)
    g.label("12 pairs of RIBS", p(450, 420), 200, s.t("twelve") - 0.3, GOLD_T, 30)
    g.label("BREASTBONE", p(670, 330), 290, s.t("breastbone") - 0.3, GOLD_T, 30)
    g.label("APEX: above collarbone", p(540, 190), 380, s.t("apex") - 0.3, BLUE_T, 28)
    g.label("BASE on diaphragm", p(520, 560), 470, s.t("bases") - 0.3, BLUE_T, 28)
    panel(560, 800, s.t("mediastinum") - 0.3)
    g.say("MEDIASTINUM (middle):", LX, 610, 30, PURPLE, s.t("mediastinum") - 0.3)
    g.say("heart, trachea, esophagus", LX - 10, 670, 26, PURPLE, s.t("heart") - 0.3)
    g.say("+ great vessels", LX, 730, 26, PURPLE, s.t("great") - 0.3)
    g.say("protects, but can EXPAND", LX, 850, 28, GREEN_T, s.t("expand") - 0.3)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(670, 400), r=180)
    end(s, None)

    # ---------------- PLEURA
    s = sc["pleura"]; p = mk(14)
    g.picture(shot(14), s.start - 0.6)
    g.say("THE PLEURA", LX, 110, 44, MAROON, s.t("pleura") - 0.3)
    g.say("a double layer", LX, 180, 30, MAROON, s.t("double") - 0.3)
    g.label("VISCERAL: on the lung", p(520, 420), 270, s.t("visceral") - 0.3, PURPLE, 28)
    g.label("PARIETAL: chest wall", p(400, 300), 370, s.t("parietal") - 0.3, BLUE_T, 28)
    g.label("PLEURAL CAVITY: thin fluid", p(410, 560), 470, s.t("cavity") - 0.3, BLUE_T, 26)
    g.say("GLIDE - no friction", LX, 560, 30, GREEN_T, s.t("glide") - 0.3)
    g.say("lungs CLING to chest wall", LX - 10, 630, 26, GREEN_T, s.t("cling") - 0.3)
    panel(720, 880, s.t("pleurisy") - 0.3, PINK)
    g.say("PLEURISY: sharp pain", LX, 780, 32, WARN, s.t("pleurisy") - 0.3)
    g.say("with each breath", LX, 840, 28, WARN, s.t("breath") - 0.3)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(600, 450), r=150)
    end(s, None)

    # ---------------- DIAPHRAGM
    s = sc["diaphragm"]; p = mk(15)
    g.picture(shot(15), s.start - 0.6)
    g.say("THE DIAPHRAGM", LX, 110, 44, MAROON, s.t("diaphragm") - 0.3)
    g.label("IN: contracts, flattens", p(980, 640), 210, s.t("contracts") - 0.3, GREEN_T, 28)
    g.say("chest bigger -> air RUSHES IN", LX - 10, 300, 24, GREEN_T, s.t("rushes") - 0.3)
    g.label("OUT: relaxes, domes up", p(370, 640), 390, s.t("relaxes") - 0.3, BLUE_T, 28)
    g.say("INTERCOSTALS lift ribs", LX, 480, 30, PURPLE, s.t("intercostals") - 0.3)
    panel(560, 720, s.t("never") - 0.3)
    g.say("lungs don't PULL,", LX, 610, 32, GOLD_T, s.t("pull") - 0.3)
    g.say("they FOLLOW", LX, 670, 32, GOLD_T, s.t("follow") - 0.3)
    g.say("PHRENIC NERVE (from neck)", LX - 10, 800, 26, PURPLE, s.t("phrenic") - 0.3)
    flow([p(x, y) for x, y in ((985, 30), (985, 120), (985, 220), (985, 300))], s.t("rushes") - 0.2, s.start + s.dur - 1.7, AIR, 6)
    cv.glow(s.t("contracts"), p(980, 560), 3.0, 120, (140, 210, 150))
    end(s, None)

    # ---------------- JOURNEY OF ONE BREATH
    s = sc["journey"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("ONE BREATH:", LX, 110, 40, MAROON, s.t("follow") - 0.3)
    g.label("NOSE: warm, moist, clean", p(600, 280), 190, s.t("nose") - 0.3, BLUE_T, 26)
    g.say("-> PHARYNX", LX, 260, 30, PURPLE, s.t("pharynx") - 0.3)
    g.label("-> LARYNX", p(445, 470), 320, s.t("larynx") - 0.3, PURPLE, 30)
    g.say("-> TRACHEA", LX, 380, 30, PURPLE, s.t("trachea") - 0.3)
    g.say("-> BRONCHI -> BRONCHIOLES", LX - 10, 440, 26, PURPLE, s.t("bronchioles") - 0.3)
    g.label("-> ALVEOLUS: O2 to blood", p(330, 740), 510, s.t("alveolus") - 0.3, OXY, 28)
    panel(600, 820, s.t("rest") - 0.3)
    g.say("12-20 breaths / min", LX, 660, 34, GREEN_T, s.t("twelve") - 0.3)
    g.say(">17,000 a DAY", LX, 740, 38, GREEN_T, s.t("seventeen") - 0.3)
    flow([p(x, y) for x, y in BREATH], s.start + 0.4, s.start + s.dur - 1.7, AIR, 11)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(440, 720), r=140)
    end(s, None)

    # ---------------- PROTECT
    s = sc["protect"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("PROTECT YOUR LUNGS", LX, 110, 38, MAROON, s.t("protect") - 0.3)
    g.say("NO smoking or vaping", LX, 200, 32, WARN, s.t("smoke") - 0.3)
    g.say("avoid secondhand smoke", LX, 260, 28, WARN, s.t("secondhand") - 0.3)
    g.say("WASH HANDS", LX, 350, 32, GREEN_T, s.t("wash") - 0.3)
    g.say("VACCINES: flu, pneumonia", LX, 420, 30, GREEN_T, s.t("vaccines") - 0.3)
    g.say("breathe through your NOSE", LX - 10, 500, 28, BLUE_T, s.t("nose") - 0.3)
    g.say("stay ACTIVE", LX, 580, 32, BLUE_T, s.t("active") - 0.3)
    panel(670, 830, s.t("dust") - 0.3)
    g.say("dust or fumes at work?", LX, 720, 28, PURPLE, s.t("dust") - 0.3)
    g.say("wear the RIGHT MASK", LX, 790, 30, PURPLE, s.t("mask") - 0.3)
    breathe(cv, s.start + 0.4, s.start + s.dur - 1.7, p(670, 400), r=180)
    end(s, None)

    # ---------------- WHEN TO GET HELP (same picture)
    s = sc["warning"]; p = mk(13)
    g.say("CALL YOUR DOCTOR:", LX, 110, 34, PURPLE, s.t("doctor") - 0.3)
    g.say("- cough > 3 weeks", LX, 170, 26, PURPLE, s.t("cough") - 0.3)
    g.say("- hoarse voice > 3 weeks", LX, 220, 26, PURPLE, s.t("hoarseness") - 0.3)
    g.say("- wheezing", LX, 270, 26, PURPLE, s.t("wheezing") - 0.3)
    g.say("- sinus symptoms > 10 days", LX - 10, 320, 24, PURPLE, s.t("sinus") - 0.3)
    panel(390, 890, s.t("emergency") - 0.3, PINK)
    g.say("CALL EMERGENCY NOW:", LX, 450, 36, WARN, s.t("emergency") - 0.3)
    g.say("- SEVERE trouble breathing", LX - 10, 520, 26, WARN, s.t("severe") - 0.3)
    g.say("- CHOKING", LX, 580, 28, WARN, s.t("choking") - 0.3)
    g.say("- lips/face BLUE or GRAY", LX - 10, 640, 26, WARN, s.t("lips") - 0.3)
    g.say("- chest pain + breathless", LX - 10, 700, 26, WARN, s.t("chest") - 0.3)
    g.say("- coughing up blood", LX - 10, 760, 26, WARN, s.t("coughing") - 0.3)
    end(s, None)

    # ---------------- RECAP
    s = sc["recap"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("UPPER: nose, sinuses,", LX, 110, 28, PURPLE, s.t("upper") - 0.3)
    g.say("pharynx, larynx", LX, 160, 28, PURPLE, s.t("pharynx") - 0.3)
    g.say("LOWER: trachea, bronchi, lungs", LX - 10, 220, 24, BLUE_T, s.t("lower") - 0.3)
    g.say("EPIGLOTTIS keeps food out", LX - 10, 280, 26, GREEN_T, s.t("epiglottis") - 0.3)
    g.say("CILIA sweep it clean", LX, 340, 28, GOLD_T, s.t("cilia") - 0.3)
    g.say("RIGHT 3 lobes - LEFT 2", LX, 400, 28, MAROON, s.t("right") - 0.3)
    g.say("DIAPHRAGM powers it", LX, 460, 28, GREEN_T, s.t("diaphragm") - 0.3)
    g.say("education only, not medical advice", LX - 10, 530, 20, MAROON, s.t("education") - 0.3)
    tn = s.t("next") - 0.6
    panel(620, 880, tn)
    g.say("NEXT: PHYSIOLOGY", LX, 680, 34, PURPLE, tn)
    g.say("how a breath works", LX, 750, 30, BLUE_T, s.t("breath", 2) - 0.3)
    g.say("+ how O2 enters blood", LX, 810, 30, OXY, s.t("crosses") - 0.3)
    flow([p(x, y) for x, y in BREATH], s.start + 0.5, s.start + s.dur - 1.7)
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
        p = mk(5)
        s = sc["case"]
        g.picture(shot(5), 0.0, 0.3)
        g.say("a sip of water...", LX, 220, 40, BLUE_T, s.t("sip") - 0.3)
        g.say("COUGHING hard", LX, 340, 44, WARN, s.t("coughing") - 0.3)
        g.say("'wrong pipe'", LX, 440, 40, MAROON, s.t("wrong") - 0.3)
        s = sc["turn"]
        g.label("air + food: SAME tube", p(470, 380), 580, s.t("share") - 0.3, PURPLE, 34)
        g.say("WHAT STOPS IT?", LX, 740, 50, GOLD_T, s.t("stops") - 0.4)
        cv.flow([p(x, y) for x, y in ((520, 330), (470, 480), (450, 640), (440, 800))], 0.4, t0 - 1, 1.2, (220, 120, 90), 6, 3)
        push(bd, 0.5, 1.1, t0 - 1, 480)
    else:
        p = mk(12)
        s = sc["case"]
        g.picture(shot(12), 0.0, 0.3)
        g.say("NOT the same", LX, 200, 44, MAROON, s.t("same") - 0.3)
        g.label("RIGHT: 3 lobes", p(300, 450), 330, s.t("three") - 0.3, BLUE_T, 40)
        g.label("LEFT: only 2", p(860, 450), 440, s.t("two") - 0.3, PURPLE, 40)
        s = sc["turn"]
        g.label("a curved NOTCH", p(680, 560), 580, s.t("notch") - 0.3, WARN, 38)
        g.say("WHAT FILLS IT?", LX, 740, 50, GOLD_T, s.t("taking") - 0.4)
        cv.glow(s.t("notch"), p(660, 560), 3.0, 80, (240, 120, 120))
        push(bd, 0.5, 1.1, t0 - 1, 480)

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
