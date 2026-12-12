"""ACLS (2025 AHA Guidelines): team, cardiac arrest algorithm, drugs, airway, H+T, post-arrest, brady/tachy. House style
(2 Dec 2026): owner whiteboard art (art/acls/a01-a13) + continuous camera, glows, flowing particles, magnifier insets, word-by-word captions.

    python3 osm_acls.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "acls")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "acls"
BLS = HERE.parent / "art" / "bls"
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
OXY, DEOXY, ELEC, WARN, AIR = (205, 40, 45), (55, 95, 200), (215, 160, 0), (200, 40, 40), (90, 160, 220)
PINK = (250, 220, 220)
FILES = {1: "a01", 2: "a02", 3: "a03", 4: "a04", 5: "a05", 6: "a06", 7: "a07", 8: "a08_ett", 9: "a09_hts", 10: "a10_rosc",
         11: "a11_icu", 12: "a12_unstable", 13: "a13_vagal", 20: "b06"}
CROP = {}
SHORT_TITLES = {1: "Why Doctors Don't Shock A Flat Line", 2: "A Syringe With No Needle"}
SHORT_Q = {1: "So what does the team do instead?", 2: "So how does blowing slow your heart down?"}


def cr(n):
    return CROP.get(n, 26)


def shot(n):
    c = cr(n)
    im = Image.open((BLS if n == 20 else ART) / f"{FILES[n]}.jpg").convert("RGBA")
    return im.crop((c, c, 1376 - c, 768 - c)).resize((1376, 768), Image.LANCZOS)


def mk(n):
    """point mapper for picture n: original-pixel (x, y) -> board point."""
    c = cr(n)
    return lambda x, y: P0(0, 0, (x - c) * 1376 / (1376 - 2 * c), (y - c) * 768 / (768 - 2 * c))


def push(bd, t, z, dur, cy=540):
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def inset(g, kit, n, focus, r_px, centre, link, t, col):
    """magnifier circle: round close-up of picture n next to the part."""
    from PIL import ImageDraw as D
    im = Image.open(ART / f"{FILES[n]}.jpg").convert("RGBA")
    fx, fy, half = focus
    crop = im.crop((fx - half, fy - half, fx + half, fy + half)).resize((600, 600), Image.LANCZOS)
    m = Image.new("L", (600, 600), 0); D.Draw(m).ellipse((6, 6, 594, 594), fill=255)
    out = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); out.paste(crop, (0, 0), m)
    D.Draw(out).ellipse((6, 6, 594, 594), outline=col + (255,), width=14)
    ln = kit[2]([link, centre], t - 0.2, col, 4, 0.4, arrow=False)
    it = kit[3](out, centre[0], centre[1], w=2 * r_px, t=t, dur=0.6)
    g.labels += [ln, it]


def beat(cv, t0, t1, p, period=0.55, r=90, col=(240, 110, 110)):
    """compression rhythm: a pulse every ~0.55 s (about 110 / min)."""
    k = 0
    while t0 + period * k < t1:
        cv.glow(t0 + period * k, p, 0.3, r, col)
        k += 1


def build():
    sc, t0 = NU.load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    def end(s, pt=None, z=2.2, cy=540, zz=1.06):
        push(bd, s.start + 0.5, zz, s.dur - 2.2, cy)
        g.clear(s.start + s.dur - 1.6)
        if pt is not None:
            g.focus(s.start + s.dur, pt, z, 1.6)

    def panel(y0, y1, t, col=LILAC):
        g.labels.append(g.panel(LX - 30, y0, 1900, y1, col, t - 0.3))

    # ---------------- HOOK: code team runs in
    s = sc["hook"]; p = mk(2)
    g.picture(shot(2), 0.0, 0.4)
    g.label("HEART STOPPED", p(700, 400), 230, s.t("stops") - 0.3, WARN, 40)
    g.label("the CODE TEAM", p(300, 280), 340, s.t("team") - 0.3, BLUE_T, 40)
    g.label("CRASH CART", p(330, 520), 450, s.t("cart") - 0.3, OXY, 40)
    g.say("1 person = 1 job", LX, 560, 36, PURPLE, s.t("job") - 0.3)
    g.say("plan changes every 2 min", LX, 630, 30, PURPLE, s.t("plan") - 0.3)
    panel(720, 900, s.t("advanced") - 0.3)
    g.say("ACLS", LX, 780, 48, MAROON, s.t("advanced") - 0.3)
    g.say("AHA 2025 Guidelines", LX, 850, 32, MAROON, s.t("american") - 0.3)
    end(s, p(700, 400), 2.2)

    # ---------------- BRIDGE: CPR is the base
    s = sc["bridge"]; p = mk(20)
    g.picture(shot(20), s.start - 0.6)
    g.say("it starts with BLS", LX, 110, 40, MAROON, s.start + 0.3)
    g.say("100-120 / min", LX, 210, 40, PURPLE, s.t("hundred") - 0.3)
    g.say("2+ in deep, full recoil", LX, 280, 32, OXY, s.t("least") - 0.3)
    g.say("short pauses", LX, 340, 32, OXY, s.t("short") - 0.3)
    panel(440, 620, s.t("replace") - 0.3)
    g.say("ACLS is BUILT ON TOP", LX, 500, 36, PURPLE, s.t("built") - 0.3)
    g.say("weak CPR = no drug works", LX, 700, 30, WARN, s.t("weak") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(500, 560))
    end(s, None, zz=1.06)

    # ---------------- TEAM ROLES
    s = sc["roles"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("6 ROLES", LX, 110, 46, MAROON, s.start + 0.3)
    g.label("TEAM LEADER", p(765, 400), 210, s.t("leader") - 0.3, MAROON, 34)
    g.label("COMPRESSOR", p(560, 330), 300, s.t("compressions") - 0.3, OXY, 34)
    g.label("AIRWAY", p(490, 200), 390, s.t("airway") - 0.3, AIR, 34)
    g.label("MONITOR / DEFIB", p(680, 320), 480, s.t("monitor") - 0.3, GOLD_T, 32)
    g.label("IV + DRUGS", p(300, 430), 570, s.t("drugs") - 0.3, PURPLE, 34)
    g.label("TIMER / RECORDER", p(130, 500), 660, s.t("recorder") - 0.3, BLUE_T, 32)
    cv.glow(s.t("leader") - 0.2, p(765, 360), 2.4, 80, (240, 200, 120))
    end(s, None, zz=1.05)

    # ---------------- CLOSED-LOOP COMMUNICATION
    s = sc["talk"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("CLOSED-LOOP talk", LX, 110, 40, MAROON, s.t("closed") - 0.3)
    g.label("LEADER: give 1 mg epi", p(765, 380), 230, s.t("give") - 0.3, MAROON, 30)
    g.label("NURSE: 1 mg epi", p(300, 430), 340, s.t("repeats") - 0.3, PURPLE, 32)
    g.say("... epi GIVEN", LX, 440, 34, GREEN_T, s.t("given") - 0.3)
    panel(540, 720, s.t("guessing") - 0.3)
    g.say("no guessing", LX, 600, 36, PURPLE, s.t("guessing") - 0.3)
    g.say("unsure? SPEAK UP", LX, 670, 34, WARN, s.t("speak") - 0.3)
    cv.flow([p(x, y) for x, y in ((740, 380), (600, 430), (420, 450), (320, 440))], s.t("give") - 0.2, s.t("repeats"), 1.0, MAROON, 8, 3)
    cv.flow([p(x, y) for x, y in ((320, 440), (420, 450), (600, 430), (740, 380))], s.t("repeats") - 0.2, s.t("given") + 0.6, 1.0, PURPLE, 8, 3)
    end(s, p(560, 330), 2.0)

    # ---------------- PADS + MONITOR
    s = sc["monitor"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("PADS ON - CPR continues", LX, 110, 32, GOLD_T, s.t("pads") - 0.3)
    g.label("PADS", p(480, 430), 230, s.t("chest") - 0.3, BLUE_T, 40)
    g.label("RHYTHM on the monitor", p(180, 250), 340, s.t("rhythm") - 0.3, GREEN_T, 32)
    panel(460, 700, s.t("two") - 0.3)
    g.say("only 2 PATHS:", LX, 520, 38, PURPLE, s.t("two") - 0.3)
    g.say("SHOCKABLE", LX, 590, 40, WARN, s.t("shockable") - 0.3)
    g.say("NOT shockable", LX, 650, 36, DEOXY, s.t("not") - 0.3)
    cv.flow([p(x, y) for x, y in ((480, 450), (430, 380), (330, 320), (240, 270))], s.t("monitor") - 0.2, s.start + s.dur - 1.7, 1.2, ELEC, 8, 3)
    end(s, p(480, 430), 2.0)

    # ---------------- SHOCKABLE RHYTHMS
    s = sc["shockable"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("SHOCKABLE:", LX, 110, 44, WARN, s.start + 0.3)
    g.say("VF: heart QUIVERS", LX, 200, 38, WARN, s.t("fibrillation") - 0.3)
    g.say("pulseless VT:", LX, 290, 34, OXY, s.t("pulseless") - 0.3)
    g.say("too fast, pumps nothing", LX, 350, 32, OXY, s.t("nothing") - 0.3)
    g.say("= electrical CHAOS", LX, 450, 38, MAROON, s.t("chaos") - 0.3)
    panel(550, 730, s.t("charges") - 0.3)
    g.say("CHARGE during CPR", LX, 610, 36, GOLD_T, s.t("charges") - 0.3)
    g.say("not during a pause", LX, 680, 32, GOLD_T, s.t("pause") - 0.3)
    for k in range(10):
        cv.glow(s.start + 0.5 + 0.35 * k, p(520 + 20 * (k % 3), 470 + 15 * (k % 2)), 0.25, 40, (255, 200, 80))
    end(s, None, zz=1.08, cy=460)

    # ---------------- WHY A SHOCK WORKS
    s = sc["shockwhy"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("why does a SHOCK work?", LX, 110, 36, MAROON, s.start + 0.3)
    g.label("millions of cells, at RANDOM", p(520, 470), 230, s.t("random") - 0.3, WARN, 26)
    g.say("shock resets ALL at once", LX, 340, 32, GOLD_T, s.t("same") - 0.3)
    g.say("a moment of SILENCE", LX, 420, 36, DEOXY, s.t("silent") - 0.3)
    g.say("SA NODE takes over", LX, 500, 38, GREEN_T, s.t("pacemaker") - 0.3)
    panel(610, 790, s.t("jump") - 0.3, PINK)
    g.say("NOT a jump-start:", LX, 670, 34, WARN, s.t("jump") - 0.3)
    g.say("a RESET of chaos", LX, 740, 36, WARN, s.t("resets", 2) - 0.3)
    for k in range(12):
        cv.glow(s.start + 0.4 + 0.3 * k, p(500 + 25 * (k % 4), 450 + 20 * (k % 3)), 0.22, 40, (255, 200, 80))
    cv.glow(s.t("same") - 0.1, p(520, 480), 0.8, 200, (255, 240, 120))
    cv.glow(s.t("pacemaker"), p(470, 400), 2.5, 50, (120, 220, 140))
    end(s, p(520, 470), 2.2)

    # ---------------- CLEAR + SHOCK
    s = sc["clear"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.label("I'M CLEAR - YOU'RE CLEAR", p(560, 300), 230, s.t("clear") - 0.3, WARN, 28)
    g.say("EVERYONE CLEAR", LX, 330, 40, WARN, s.t("everyone") - 0.3)
    g.label("SHOCK", p(140, 310), 440, s.t("delivered") - 0.4, GOLD_T, 44)
    panel(560, 760, s.t("compressions") - 0.3)
    g.say("CPR again NOW", LX, 620, 40, PURPLE, s.t("compressions") - 0.3)
    g.say("rhythm check at 2 min", LX, 700, 32, PURPLE, s.t("checked") - 0.3)
    cv.glow(s.t("delivered") - 0.2, p(370, 540), 0.8, 170, (255, 230, 90))
    end(s, p(370, 540), 2.0)

    # ---------------- SHOCK ENERGY
    s = sc["energy"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("how STRONG?", LX, 110, 44, MAROON, s.start + 0.3)
    g.label("BIPHASIC defibrillator", p(250, 330), 230, s.t("biphasic") - 0.3, GOLD_T, 30)
    g.say("current goes there + back", LX, 330, 30, GOLD_T, s.t("flows") - 0.3)
    panel(420, 620, s.t("hundred") - 0.3)
    g.say("120 - 200 J", LX, 490, 50, PURPLE, s.t("hundred") - 0.3)
    g.say("per the manufacturer", LX, 570, 30, PURPLE, s.t("manufacturer") - 0.3)
    g.say("unknown? HIGHEST setting", LX, 700, 32, WARN, s.t("highest") - 0.3)
    g.say("next: same or higher", LX, 780, 32, MAROON, s.t("later") - 0.3)
    end(s, p(250, 330), 2.2)

    # ---------------- IV / IO ACCESS
    s = sc["access"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.label("1st: IV in a vein", p(250, 440), 230, s.t("iv") - 0.3, BLUE_T, 36)
    g.label("IO: needle into BONE", p(720, 380), 350, s.t("intraosseous") - 0.4, PURPLE, 32)
    g.label("BONE MARROW", p(690, 460), 470, s.t("marrow") - 0.3, OXY, 36)
    g.say("drains into the blood", LX, 580, 32, OXY, s.t("drains") - 0.3)
    cv.flow([p(x, y) for x, y in ((700, 470), (690, 540), (685, 610), (690, 660))], s.t("marrow") - 0.2, s.start + s.dur - 1.7, 1.0, OXY, 8, 3)
    cv.flow([p(x, y) for x, y in ((240, 460), (200, 380), (160, 300), (120, 220))], s.t("vein") - 0.2, s.t("intraosseous"), 1.0, DEOXY, 8, 3)
    end(s, p(690, 460), 2.2)

    # ---------------- DRUGS
    s = sc["drugs"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    g.label("EPINEPHRINE 1 mg", p(510, 330), 210, s.t("epinephrine") - 0.3, OXY, 36)
    g.say("every 3 - 5 min", LX, 300, 36, OXY, s.t("three") - 0.3)
    g.say("non-shockable: ASAP", LX, 380, 30, DEOXY, s.t("non") - 0.3)
    g.say("shockable: after 2nd shock", LX, 440, 28, WARN, s.t("second") - 0.3)
    panel(520, 760, s.t("amiodarone") - 0.3)
    g.label("AMIODARONE 300 mg", p(610, 370), 580, s.t("amiodarone") - 0.3, PURPLE, 32)
    g.say("then 150 mg", LX, 650, 32, PURPLE, s.t("fifty") - 0.3)
    g.say("or LIDOCAINE", LX, 715, 32, PURPLE, s.t("lidocaine") - 0.3)
    g.say("push fast + saline FLUSH", LX, 840, 30, BLUE_T, s.t("flush") - 0.3)
    end(s, p(510, 330), 2.2)

    # ---------------- WHY EPINEPHRINE
    s = sc["epiwhy"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    g.say("why EPINEPHRINE?", LX, 110, 40, MAROON, s.start + 0.3)
    g.say("CPR = a fraction of normal flow", LX, 200, 26, WARN, s.t("fraction") - 0.3)
    g.say("TIGHTENS blood vessels", LX, 290, 34, OXY, s.t("tightens") - 0.3)
    g.say("aortic pressure UP", LX, 360, 34, OXY, s.t("pressure") - 0.3)
    panel(450, 640, s.t("coronary") - 0.3)
    g.say("more blood to", LX, 510, 30, PURPLE, s.t("coronary") - 0.3)
    g.say("HEART MUSCLE + BRAIN", LX, 580, 34, PURPLE, s.t("brain") - 0.3)
    g.say("better chance to restart", LX, 720, 32, GREEN_T, s.t("restart") - 0.3)
    end(s, None, zz=1.08, cy=420)

    # ---------------- AIRWAY
    s = sc["airway"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("AIRWAY: start simple", LX, 110, 38, AIR, s.start + 0.3)
    g.say("bag + mask", LX, 200, 36, AIR, s.t("bag") - 0.3)
    g.label("ORAL AIRWAY", p(430, 510), 300, s.t("oral") - 0.3, BLUE_T, 38)
    g.say("advanced: breathing TUBE", LX, 420, 32, PURPLE, s.t("tube") - 0.3)
    inset(g, kit, 8, (560, 480, 220), 130, P0(0, 0, 900, 260), mk(1)(460, 470), s.t("tube") + 0.2, AIR)
    panel(520, 740, s.t("six") - 0.5)
    g.say("1 breath / 6 s", LX, 580, 40, PURPLE, s.t("six") - 0.3)
    g.say("+ NONSTOP compressions", LX, 660, 32, OXY, s.t("nonstop") - 0.3)
    end(s, p(430, 520), 2.2)

    # ---------------- CAPNOGRAPHY
    s = sc["capno"]; p = mk(8)
    g.picture(shot(8), s.start - 0.6)
    g.say("WAVEFORM CAPNOGRAPHY", LX, 110, 32, GREEN_T, s.t("waveform") - 0.3)
    g.label("CO2 sensor", p(360, 400), 210, s.t("carbon") - 0.3, GREEN_T, 36)
    g.label("tube in the WINDPIPE", p(630, 560), 320, s.t("windpipe") - 0.3, AIR, 32)
    g.say("it GRADES the CPR", LX, 440, 36, PURPLE, s.t("grades") - 0.3)
    g.say("very low = push better", LX, 520, 32, WARN, s.t("low") - 0.3)
    panel(610, 790, s.t("jump") - 0.3, (220, 240, 225))
    g.say("sudden JUMP =", LX, 670, 34, GREEN_T, s.t("jump") - 0.3)
    g.say("heart may be BACK", LX, 740, 36, GREEN_T, s.t("beating") - 0.3)
    k = 0
    while s.start + 0.8 + 3.0 * k < s.start + s.dur - 2:
        t = s.start + 0.8 + 3.0 * k
        cv.flow([p(x, y) for x, y in ((640, 600), (560, 470), (450, 420), (360, 400))], t, t + 1.4, 1.4, GREEN_T, 8, 2)
        k += 1
    end(s, p(630, 560), 2.0)

    # ---------------- NON-SHOCKABLE
    s = sc["nonshock"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("NOT SHOCKABLE:", LX, 110, 42, DEOXY, s.start + 0.3)
    g.say("ASYSTOLE = flat line", LX, 200, 34, DEOXY, s.t("asystole") - 0.3)
    g.say("PEA = rhythm, NO pulse", LX, 270, 32, DEOXY, s.t("pulseless") - 0.3)
    panel(360, 590, s.t("cpr") - 0.3)
    g.say("CPR", LX, 420, 38, OXY, s.t("cpr") - 0.3)
    g.say("+ EPI as soon as possible", LX, 490, 32, OXY, s.t("epinephrine") - 0.3)
    g.say("rhythm check / 2 min", LX, 555, 30, PURPLE, s.t("checks") - 0.3)
    g.label("shock a flat line? NO", p(180, 250), 700, s.t("tv") - 0.3, WARN, 32)
    end(s, p(180, 250), 2.0)

    # ---------------- H's and T's
    s = sc["causes"]; p = mk(9)
    g.picture(shot(9), s.start - 0.6)
    g.say("WHY did it stop?", LX, 90, 40, MAROON, s.start + 0.3)
    g.say("H: hypovolemia, hypoxia,", LX, 170, 26, BLUE_T, s.t("hypovolemia") - 0.3)
    g.say("H+ acidosis, K+ high/low,", LX, 220, 26, BLUE_T, s.t("hydrogen") - 0.3)
    g.say("hypothermia", LX, 270, 26, BLUE_T, s.t("hypothermia") - 0.3)
    g.label("T: TENSION PNEUMOTHORAX", p(320, 450), 350, s.t("tension") - 0.3, WARN, 26)
    g.label("T: TAMPONADE", p(480, 480), 440, s.t("tamponade") - 0.3, GOLD_T, 30)
    g.say("T: TOXINS", LX, 530, 30, PURPLE, s.t("toxins") - 0.3)
    g.label("T: THROMBOSIS (clot)", p(450, 340), 610, s.t("thrombosis") - 0.3, OXY, 28)
    panel(700, 860, s.t("find") - 0.3)
    g.say("find it, FIX it", LX, 770, 42, PURPLE, s.t("find") - 0.3)
    cv.glow(s.t("tension") - 0.2, p(320, 450), 2.0, 90, (240, 140, 140))
    cv.glow(s.t("tamponade") - 0.2, p(480, 480), 2.0, 110, (240, 210, 120))
    cv.glow(s.t("thrombosis") - 0.2, p(450, 340), 2.0, 70, (200, 60, 60))
    end(s, p(450, 400), 2.0)

    # ---------------- ROSC
    s = sc["rosc"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("a PULSE!", LX, 110, 50, GREEN_T, s.start + 0.3)
    g.say("ROSC", LX, 200, 46, GREEN_T, s.t("rosc") - 0.3)
    g.say("return of spontaneous", LX, 270, 28, GREEN_T, s.t("return") - 0.3)
    g.say("circulation", LX, 320, 28, GREEN_T, s.t("circulation") - 0.3)
    g.label("pulse + blood pressure", p(400, 420), 420, s.t("pressure") - 0.3, OXY, 30)
    g.label("CO2 JUMPS", p(760, 280), 520, s.t("jumps") - 0.3, GREEN_T, 36)
    panel(620, 800, s.t("hours") - 0.3, PINK)
    g.say("the next HOURS decide", LX, 680, 32, WARN, s.t("hours") - 0.3)
    g.say("if the BRAIN recovers", LX, 750, 32, WARN, s.t("brain") - 0.3)
    end(s, p(300, 460), 2.0)

    # ---------------- POST-ARREST CARE
    s = sc["post"]; p = mk(11)
    g.picture(shot(11), s.start - 0.6)
    g.say("AFTER the arrest", LX, 100, 40, MAROON, s.start + 0.3)
    g.label("O2: SpO2 90 - 98%", p(560, 330), 200, s.t("ninety") - 0.3, AIR, 32)
    g.label("MAP at least 65", p(760, 280), 300, s.t("mean") - 0.3, OXY, 34)
    g.say("12-lead ECG: heart attack?", LX, 400, 28, MAROON, s.t("twelve") - 0.3)
    g.say("-> CATH LAB", LX, 460, 34, MAROON, s.t("cath") - 0.3)
    panel(550, 790, s.t("temperature") - 0.3)
    g.label("TEMPERATURE CONTROL", p(600, 560), 610, s.t("temperature") - 0.3, DEOXY, 30)
    g.say("32 - 37.5 C", LX, 680, 40, DEOXY, s.t("thirty") - 0.3)
    g.say("at least 36 hours", LX, 750, 32, DEOXY, s.t("hours") - 0.3)
    end(s, p(600, 560), 2.0)

    # ---------------- RECOVERY
    s = sc["recovery"]; p = mk(11)
    g.picture(shot(11), s.start - 0.6)
    g.say("then: WAITING", LX, 110, 42, MAROON, s.start + 0.3)
    g.say("don't judge the brain early", LX, 200, 28, WARN, s.t("early") - 0.3)
    panel(270, 450, s.t("seventy") - 0.3)
    g.say("72 h+ after", LX, 330, 40, PURPLE, s.t("seventy") - 0.3)
    g.say("normal temperature", LX, 400, 32, PURPLE, s.t("normal") - 0.3)
    g.say("scans + EEG + exam", LX, 520, 32, BLUE_T, s.t("scans") - 0.3)
    g.say("weeks of REHAB", LX, 620, 36, GREEN_T, s.t("rehabilitation") - 0.3)
    g.say("RECOVERY = last link", LX, 720, 36, GREEN_T, s.t("final") - 0.3)
    end(s, None, zz=1.07)

    # ---------------- BRADYCARDIA
    s = sc["brady"]; p = mk(12)
    g.picture(shot(12), s.start - 0.6)
    g.say("TOO SLOW: HR < 50", LX, 110, 38, DEOXY, s.t("fifty") - 0.3)
    g.say("+ symptoms: low BP, confusion,", LX, 190, 24, WARN, s.t("symptoms") - 0.3)
    g.say("chest pain, shock", LX, 240, 24, WARN, s.t("chest") - 0.3)
    panel(320, 520, s.t("atropine") - 0.3)
    g.say("ATROPINE 1 mg", LX, 380, 40, PURPLE, s.t("atropine") - 0.3)
    g.say("q 3-5 min, max 3 mg", LX, 450, 32, PURPLE, s.t("total") - 0.6)
    g.label("PACING via pads", p(300, 480), 600, s.t("pacing") - 0.3, GOLD_T, 32)
    g.say("or EPI / DOPAMINE drip", LX, 700, 30, OXY, s.t("dopamine") - 0.3)
    for k in range(4):
        cv.glow(s.start + 0.6 + 1.6 * k, p(300, 480), 0.4, 80, (240, 120, 120))
    end(s, p(300, 480), 2.0)

    # ---------------- TACHYCARDIA
    s = sc["tachy"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("TOO FAST", LX, 90, 42, WARN, s.start + 0.3)
    g.say("UNSTABLE: SYNCHRONIZED", LX, 160, 28, WARN, s.t("unstable") - 0.3)
    g.say("CARDIOVERSION", LX, 210, 32, WARN, s.t("cardioversion") - 0.3)
    g.say("stable, narrow, regular (SVT):", LX, 290, 24, BLUE_T, s.t("stable") - 0.3)
    g.label("1 VAGAL: blow ~15 s", p(440, 330), 360, s.t("blows") - 0.3, BLUE_T, 30)
    g.label("then LEGS UP", p(690, 250), 440, s.t("legs") - 0.3, BLUE_T, 32)
    g.say("vagus -> slows AV node", LX, 530, 28, GREEN_T, s.t("vagus") - 0.3)
    panel(620, 820, s.t("adenosine") - 0.3)
    g.say("2 ADENOSINE 6 mg", LX, 680, 36, PURPLE, s.t("adenosine") - 0.3)
    g.say("fast push + flush, then 12 mg", LX, 750, 26, PURPLE, s.t("twelve") - 0.3)
    end(s, p(440, 330), 2.0)

    # ---------------- RECAP
    s = sc["recap"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("CPR first, ALWAYS", LX, 100, 36, MAROON, s.t("quality") - 0.3)
    g.say("pads on, check rhythm", LX, 170, 32, GOLD_T, s.t("pads") - 0.3)
    g.say("shockable: SHOCK + 2 min CPR", LX, 240, 26, WARN, s.t("shockable") - 0.3)
    g.say("EPI every 3-5 min", LX, 310, 32, OXY, s.t("epinephrine") - 0.3)
    g.say("H's + T's", LX, 380, 34, PURPLE, s.t("look") - 0.3)
    g.say("protect the BRAIN", LX, 450, 32, DEOXY, s.t("protect") - 0.3)
    panel(530, 700, s.t("chest") - 0.3, PINK)
    g.say("chest pain / collapse:", LX, 580, 30, WARN, s.t("chest") - 0.3)
    g.say("CALL 911 NOW", LX, 650, 42, WARN, s.t("nine") - 0.3)
    tn = s.t("next") - 0.6
    panel(760, 940, tn)
    g.say("next: MAP of ARTERIES", LX, 820, 32, PURPLE, tn)
    g.say("+ VEINS + pulse points", LX, 890, 32, PURPLE, s.t("veins") - 0.4)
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
        p = mk(4)
        s = sc["case"]
        g.picture(shot(4), 0.0, 0.3)
        g.say("shock a FLAT LINE?", LX, 260, 42, WARN, s.t("flat") - 0.3)
        g.say("in real life: NO", LX, 360, 46, WARN, s.t("real") - 0.3)
        s = sc["turn"]
        g.say("nothing left to RESET", LX, 520, 36, MAROON, s.t("reset") - 0.4)
        g.say("so what instead?", LX, 660, 44, GOLD_T, s.t("instead") - 0.6)
        push(bd, 0.5, 1.1, t0 - 1, 420)
    else:
        p = mk(13)
        s = sc["case"]
        g.picture(shot(13), 0.0, 0.3)
        g.say("a syringe, NO needle", LX, 260, 40, BLUE_T, s.t("syringe") - 0.3)
        s = sc["twist"]
        g.say("BLOW hard", LX, 400, 46, BLUE_T, s.t("blows") - 0.3)
        g.say("then LEGS UP", LX, 480, 40, BLUE_T, s.t("legs") - 0.3)
        s = sc["clue"]
        g.say("how does it work?", LX, 640, 44, GOLD_T, s.t("how") - 0.3)
        g.focus(s.start + s.dur, p(440, 330), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"acls_story{n}")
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
    ov = OUT / f"acls_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"acls_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["acls"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "acls", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"acls_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"acls_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "acls", intro=True)
        import captions
        captions.burn(f, OUT / "final_acls.mp4", EP)
        print("done ->", OUT / "final_acls.mp4")
