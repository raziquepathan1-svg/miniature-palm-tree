"""C9: common blood vessel diseases: stroke (FAST), carotid + AFib clots, PAD, rheumatic heart disease, fainting + low BP.
House style: owner art (art/c9/d01-d15) + continuous camera, glows, flowing particles, word-by-word captions.
Owner pictures are portrait/square/landscape: each is fitted into the left two thirds (labels on the right).

    python3 osm_heart9.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart9")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "c9"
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
FILES = {1: "d01_stroke_clot", 2: "d02_stroke_bleed", 3: "d03_fast", 4: "d04_carotid_plaque", 5: "d05_afib_clot", 6: "d06_pad_arteries",
         7: "d07_pad_walk", 8: "d08_foot_sore", 9: "d09_strep_throat", 10: "d10_rheumatic_valve", 11: "d11_faint_help", 12: "d12_vagus",
         13: "d13_standing_dizzy", 14: "d14_bp_check", 15: "d15_prevention"}
EID = "heart9"
SHORT_TITLES = {1: "Is This a Stroke?", 2: "A Sore Throat Can Scar the Heart"}
SHORT_Q = {1: "So what does FAST tell you to do?", 2: "So how does a sore throat reach the heart?"}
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

    # ---------------- HOOK
    s = sc["hook"]; p = mk(1)
    g.picture(shot(1), 0.0, 0.4)
    g.say("every 40 SECONDS", LX, 120, 46, WARN, s.t("forty") - 0.3)
    g.say("a stroke in the US", LX, 190, 32, MAROON, s.t("stroke") - 0.3)
    g.label("~2 MILLION brain cells / min", p(575, 355), 300, s.t("million") - 0.3, WARN, 26)
    g.say("up to 80% PREVENTABLE", LX, 400, 34, GREEN_T, s.t("eighty") - 0.3)
    panel(500, 880, s.t("today") - 0.3)
    g.say("TODAY:", LX, 550, 30, PURPLE, s.t("today") - 0.3)
    g.say("stroke + warning signs", LX, 610, 30, PURPLE, s.t("warning") - 0.3)
    g.say("poor leg circulation", LX, 670, 30, PURPLE, s.t("legs") - 0.3)
    g.say("sore throat -> heart", LX, 730, 30, PURPLE, s.t("throat") - 0.3)
    g.say("why people faint", LX, 790, 30, PURPLE, s.t("faint") - 0.3)
    g.say("+ WHEN to call for help", LX, 850, 28, WARN, s.t("exactly") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(575, 355), period=1.0, r=55, col=(240, 90, 90))
    end(s, None, zz=1.06)

    # ---------------- ISCHEMIC STROKE (same picture)
    s = sc["clot"]; p = mk(1)
    g.say("STROKE = blood flow STOPS", LX, 110, 30, MAROON, s.t("flow") - 0.3)
    g.say("cells die in MINUTES", LX, 180, 32, WARN, s.t("minutes") - 0.3)
    panel(260, 470, s.t("eighty") - 0.3)
    g.say("~87% ISCHEMIC", LX, 320, 42, OXY, s.t("ischemic") - 0.3)
    g.label("CLOT / plaque blocks artery", p(575, 355), 410, s.t("blocks") - 0.3, OXY, 26)
    g.label("beyond: NO OXYGEN", p(680, 330), 540, s.t("beyond") - 0.3, WARN, 30)
    panel(640, 800, s.t("time") - 0.3, PINK)
    g.say("TIME = BRAIN", LX, 720, 48, WARN, s.t("time") - 0.3)
    flow([p(x, y) for x, y in ((330, 470), (420, 420), (500, 385), (565, 358))], s.start + 0.4, s.start + s.dur - 1.7, OXY, 7)
    cv.glow(s.t("beyond"), p(680, 330), 4.0, 120, (240, 80, 80))
    end(s, p(575, 355), 2.0)

    # ---------------- HEMORRHAGIC STROKE
    s = sc["bleed"]; p = mk(2)
    g.picture(shot(2), s.start - 0.6)
    g.say("HEMORRHAGIC stroke", LX, 110, 40, WARN, s.t("hemorrhagic") - 0.3)
    g.label("artery BURSTS", p(735, 300), 220, s.t("bursts") - 0.3, WARN, 34)
    g.say("blood PRESSES on brain", LX, 310, 30, MAROON, s.t("presses") - 0.3)
    panel(400, 640, s.t("common") - 0.3)
    g.say("#1 cause:", LX, 450, 30, PURPLE, s.t("common") - 0.3)
    g.say("HIGH BLOOD PRESSURE", LX, 510, 34, PURPLE, s.t("high") - 0.3)
    g.say("or ANEURYSM (bulge)", LX, 590, 30, GOLD_T, s.t("aneurysm") - 0.3)
    panel(700, 880, s.t("sudden") - 0.3, PINK)
    g.say("SUDDEN 'worst headache", LX, 760, 30, WARN, s.t("sudden") - 0.3)
    g.say("of your life' = 911", LX, 830, 30, WARN, s.t("worst") - 0.3)
    flow([p(x, y) for x, y in ((420, 440), (520, 400), (620, 350), (720, 305))], s.start + 0.4, s.t("bursts") + 1, OXY, 7)
    cv.glow(s.t("bursts"), p(735, 300), 5.0, 110, (230, 60, 60))
    end(s, p(735, 300), 2.0)

    # ---------------- FAST
    s = sc["fast"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("remember: FAST", LX, 110, 50, MAROON, s.t("fast") - 0.3)
    g.label("F = FACE drooping", p(455, 365), 220, s.t("face") - 0.3, WARN, 34)
    g.label("A = ARM drifts down", p(120, 810), 320, s.t("arm") - 0.3, WARN, 34)
    g.say("S = SPEECH slurred", LX, 420, 34, WARN, s.t("speech") - 0.3)
    panel(490, 640, s.t("time") - 0.3, PINK)
    g.say("T = TIME: call 911", LX, 560, 40, WARN, s.t("time") - 0.3)
    g.say("also SUDDEN:", LX, 710, 30, PURPLE, s.t("other") - 0.3)
    g.say("numb one side - can't see", LX, 770, 26, PURPLE, s.t("numbness") - 0.3)
    g.say("balance - severe headache", LX, 830, 26, PURPLE, s.t("balance") - 0.3)
    cv.glow(s.t("face"), p(455, 365), 3.0, 60, (240, 110, 110))
    cv.glow(s.t("arm"), p(120, 810), 3.0, 70, (240, 110, 110))
    end(s, None, zz=1.06)

    # ---------------- TREATMENT + TIA (same picture)
    s = sc["treat"]; p = mk(3)
    g.say("call even if it GOES AWAY", LX, 110, 30, WARN, s.t("even") - 0.3)
    g.say("NOTE THE TIME", LX, 190, 42, MAROON, s.t("note") - 0.3)
    g.say("don't drive them yourself", LX, 270, 28, MAROON, s.t("drive") - 0.3)
    panel(350, 580, s.t("clot") - 0.3)
    g.say("CLOT-BUSTING medicine", LX, 410, 32, GREEN_T, s.t("medicine") - 0.3)
    g.say("works best within HOURS", LX, 470, 30, GREEN_T, s.t("hours") - 0.3)
    g.say("or clot pulled out (tube)", LX, 540, 28, GREEN_T, s.t("tube") - 0.3)
    panel(640, 880, s.t("mini") - 0.3, PINK)
    g.say("MINI STROKE = TIA", LX, 700, 38, WARN, s.t("mini") - 0.3)
    g.say("a WARNING", LX, 770, 34, WARN, s.t("warning") - 0.3)
    g.say("full stroke may follow", LX, 840, 28, WARN, s.t("full") - 0.3)
    end(s, p(430, 300), 2.0)

    # ---------------- CAROTID
    s = sc["carotid"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("source 1: the NECK", LX, 110, 40, MAROON, s.t("neck") - 0.3)
    g.label("CAROTID ARTERY -> brain", p(450, 300), 210, s.t("carotid") - 0.3, OXY, 30)
    g.label("fatty PLAQUE narrows it", p(500, 800), 310, s.t("plaque") - 0.3, GOLD_T, 30)
    g.say("CAROTID ARTERY DISEASE", LX, 400, 30, GOLD_T, s.t("disease") - 0.3)
    g.label("clot forms, piece BREAKS OFF", p(440, 660), 500, s.t("crack") - 0.3, WARN, 26)
    g.label("travels UP to the brain", p(420, 470), 600, s.t("travels") - 0.3, WARN, 30)
    panel(700, 860, s.t("symptoms") - 0.3, PINK)
    g.say("often NO symptoms", LX, 760, 34, WARN, s.t("symptoms") - 0.3)
    g.say("until stroke / TIA", LX, 820, 28, WARN, s.t("until") - 0.3)
    flow([p(x, y) for x, y in ((420, 1100), (410, 900), (420, 700), (440, 500), (520, 300), (600, 150))], s.start + 0.4, s.start + s.dur - 1.7, OXY, 9)
    cv.glow(s.t("crack"), p(440, 660), 3.0, 60, (230, 80, 80))
    end(s, p(440, 660), 2.0)

    # ---------------- AFIB
    s = sc["afib"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("source 2: the HEART", LX, 110, 40, MAROON, s.t("heart") - 0.3)
    g.label("ATRIAL FIBRILLATION", p(800, 420), 210, s.t("atrial") - 0.3, PURPLE, 30)
    g.say("upper chambers QUIVER", LX, 290, 30, PURPLE, s.t("quiver") - 0.3)
    g.label("clot in LEFT ATRIUM", p(720, 490), 380, s.t("left") - 0.3, WARN, 30)
    g.label("up the AORTA -> brain", p(490, 120), 480, s.t("aorta") - 0.3, OXY, 30)
    panel(580, 760, s.t("five") - 0.3, PINK)
    g.say("5x STROKE RISK", LX, 660, 44, WARN, s.t("five") - 0.3)
    g.say("blood thinners lower it", LX, 830, 30, GREEN_T, s.t("medicines") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(800, 420), period=0.45, r=45, col=(200, 150, 230))
    cv.glow(s.t("left"), p(720, 490), 3.0, 60, (230, 80, 80))
    flow([p(x, y) for x, y in ((700, 550), (560, 520), (440, 330), (460, 180), (500, 60))], s.t("pumped") - 0.2, s.start + s.dur - 1.7, OXY, 7)
    end(s, None, zz=1.06)

    # ---------------- PAD
    s = sc["pad"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("now the LEGS", LX, 110, 40, MAROON, s.t("legs") - 0.3)
    g.say("PERIPHERAL ARTERY DISEASE", LX - 10, 190, 26, OXY, s.t("peripheral") - 0.3)
    g.label("WIDE + CLEAR", p(300, 500), 280, s.t("wide") - 0.3, GREEN_T, 32)
    g.label("PLAQUE narrows", p(600, 400), 380, s.t("narrows") - 0.3, GOLD_T, 32)
    g.label("calf: NOT ENOUGH BLOOD", p(600, 760), 480, s.t("calf") - 0.3, WARN, 28)
    panel(580, 880, s.t("risk") - 0.3)
    g.say("#1 risk: SMOKING", LX, 640, 34, WARN, s.t("smoking") - 0.3)
    g.say("diabetes - high BP", LX, 710, 30, PURPLE, s.t("diabetes") - 0.3)
    g.say("cholesterol - older age", LX, 770, 30, PURPLE, s.t("cholesterol") - 0.3)
    flow([p(x, y) for x, y in ((290, 60), (300, 400), (310, 700), (300, 1000))], s.start + 0.4, s.start + s.dur - 1.7, OXY, 9)
    flow([p(x, y) for x, y in ((575, 60), (590, 400), (600, 700), (590, 1000))], s.start + 0.4, s.start + s.dur - 1.7, OXY, 3, sp=0.6)
    cv.glow(s.t("calf"), p(600, 760), 4.0, 90, (240, 90, 90))
    end(s, p(600, 760), 2.0)

    # ---------------- CLAUDICATION
    s = sc["walk"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    g.label("calf PAIN when walking", p(450, 820), 130, s.t("pain") - 0.3, WARN, 30)
    g.say("REST a few minutes", LX, 230, 32, GREEN_T, s.t("rest") - 0.3)
    g.say("-> pain goes away", LX, 290, 30, GREEN_T, s.t("goes") - 0.3)
    g.say("walk again -> it returns", LX, 350, 28, WARN, s.t("again") - 0.3)
    panel(430, 600, s.t("claudication") - 0.3)
    g.say("CLAUDICATION", LX, 510, 44, PURPLE, s.t("claudication") - 0.3)
    g.say("many: NO symptoms", LX, 680, 32, MAROON, s.t("many") - 0.3)
    panel(750, 900, s.t("warning") - 0.3, PINK)
    g.say("PAD = WARNING:", LX, 800, 30, WARN, s.t("warning") - 0.3)
    g.say("heart + brain arteries too", LX, 860, 26, WARN, s.t("heart") - 0.3)
    beat(cv, s.t("pain"), s.start + s.dur - 1.7, p(450, 820), period=1.1, r=70, col=(240, 100, 100))
    end(s, p(450, 820), 2.0)

    # ---------------- FOOT SIGNS
    s = sc["foot"]; p = mk(8)
    g.picture(shot(8), s.start - 0.6)
    g.label("POOR FLOW: pale, cool, shiny", p(370, 450), 130, s.t("poor") - 0.3, DEOXY, 26)
    g.label("SORE that won't heal", p(405, 705), 230, s.t("sore") - 0.3, WARN, 32)
    g.label("HEALTHY: pink, warm", p(790, 450), 330, s.t("healthy") - 0.3, GREEN_T, 30)
    g.say("weak foot pulse - less leg hair", LX - 10, 420, 22, PURPLE, s.t("weak") - 0.3)
    panel(490, 700, s.t("walking") - 0.3)
    g.say("HELPS: walk daily,", LX, 550, 30, GREEN_T, s.t("walking") - 0.3)
    g.say("stop smoking, medicines", LX, 610, 28, GREEN_T, s.t("stopping") - 0.3)
    g.say("diabetes: check feet DAILY", LX - 10, 670, 24, GREEN_T, s.t("diabetes") - 0.3)
    panel(750, 900, s.t("suddenly") - 0.3, PINK)
    g.say("SUDDEN cold, pale, painful leg", LX - 10, 800, 22, WARN, s.t("suddenly") - 0.3)
    g.say("= EMERGENCY", LX, 860, 34, WARN, s.t("emergency") - 0.3)
    cv.glow(s.t("sore"), p(405, 705), 3.0, 45, (230, 80, 80))
    end(s, p(405, 705), 2.2)

    # ---------------- STREP THROAT
    s = sc["strep"]; p = mk(9)
    g.picture(shot(9), s.start - 0.6)
    g.say("STREP THROAT", LX, 110, 46, MAROON, s.t("strep") - 0.3)
    g.say("group A strep bacteria", LX, 180, 28, MAROON, s.t("group") - 0.3)
    g.label("kids 5 - 15", p(260, 420), 270, s.t("children") - 0.3, PURPLE, 34)
    g.say("comes on FAST", LX, 360, 30, PURPLE, s.t("fast") - 0.3)
    g.say("pain swallowing + FEVER", LX, 420, 28, WARN, s.t("swallowing") - 0.3)
    g.label("red tonsils, WHITE patches", p(700, 350), 510, s.t("tonsils") - 0.3, WARN, 26)
    g.say("usually NO cough", LX, 600, 30, PURPLE, s.t("cough") - 0.3)
    panel(680, 880, s.t("quick") - 0.3)
    g.say("QUICK TEST finds it", LX, 740, 32, GREEN_T, s.t("quick") - 0.3)
    g.say("ANTIBIOTICS: full course", LX, 820, 30, GREEN_T, s.t("antibiotics") - 0.3)
    cv.glow(s.t("tonsils"), p(650, 345), 3.0, 90, (240, 100, 100))
    end(s, p(650, 345), 2.0)

    # ---------------- RHEUMATIC FEVER -> VALVE
    s = sc["rheumatic"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("untreated strep ->", LX, 110, 30, MAROON, s.t("treated") - 0.3)
    g.say("RHEUMATIC FEVER", LX, 180, 40, WARN, s.t("rheumatic") - 0.3)
    g.say("immune system attacks", LX, 260, 28, PURPLE, s.t("immune") - 0.3)
    g.say("joints + HEART", LX, 320, 30, PURPLE, s.t("joints") - 0.3)
    g.label("HEALTHY: thin flaps", p(290, 430), 420, s.t("healthy") - 0.3, GREEN_T, 30)
    g.label("SCARRED: thick, narrow", p(850, 445), 520, s.t("scarred") - 0.3, WARN, 30)
    panel(620, 860, s.t("rheumatic", 2) - 0.3, PINK)
    g.say("RHEUMATIC", LX, 690, 40, WARN, s.t("rheumatic", 2) - 0.3)
    g.say("HEART DISEASE", LX, 750, 40, WARN, s.t("rheumatic", 2) - 0.1)
    g.say("MITRAL valve most often", LX, 830, 28, PURPLE, s.t("mitral", 2) - 0.3)
    cv.glow(s.t("scarred"), p(850, 445), 4.0, 120, (240, 100, 100))
    end(s, None, zz=1.06)

    # ---------------- RHD consequences (same picture)
    s = sc["rhd2"]; p = mk(10)
    g.label("NARROW or LEAKY valve", p(850, 445), 120, s.start + 0.3, WARN, 30)
    g.say("heart works HARDER", LX, 210, 32, MAROON, s.t("harder") - 0.3)
    g.say("-> HEART FAILURE", LX, 280, 34, WARN, s.t("failure") - 0.3)
    g.say("~40 MILLION worldwide", LX, 380, 36, PURPLE, s.t("forty") - 0.3)
    g.say("mostly low + middle income", LX - 10, 440, 24, PURPLE, s.t("low") - 0.3)
    g.say("regular antibiotic SHOTS", LX, 530, 30, GREEN_T, s.t("shots") - 0.3)
    panel(620, 860, s.t("best") - 0.3)
    g.say("BEST PROTECTION:", LX, 680, 32, GREEN_T, s.t("best") - 0.3)
    g.say("sore throat + fever? CHECK", LX - 10, 750, 26, GREEN_T, s.t("checked") - 0.3)
    g.say("FINISH the antibiotics", LX, 820, 30, GREEN_T, s.t("finish") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(850, 445), period=0.85, r=60)
    end(s, p(850, 445), 2.0)

    # ---------------- FAINTING: vasovagal
    s = sc["faint"]; p = mk(12)
    g.picture(shot(12), s.start - 0.6)
    g.say("FAINTING = SYNCOPE", LX, 110, 38, MAROON, s.t("syncope") - 0.3)
    g.label("brain: too little blood", p(430, 90), 200, s.t("brain") - 0.3, PURPLE, 30)
    g.say("most common: VASOVAGAL", LX - 10, 290, 30, PURPLE, s.t("vasovagal") - 0.3)
    g.say("blood, pain, fear, heat", LX, 360, 28, GOLD_T, s.t("trigger") - 0.3)
    g.label("VAGUS NERVE overreacts", p(440, 260), 450, s.t("vagus") - 0.3, GOLD_T, 30)
    g.label("heart SLOWS", p(450, 380), 550, s.t("slows") - 0.3, OXY, 32)
    g.label("leg vessels WIDEN", p(560, 900), 650, s.t("widen") - 0.3, DEOXY, 30)
    panel(740, 880, s.t("drops") - 0.3, PINK)
    g.say("BP DROPS -> less to brain", LX - 10, 810, 28, WARN, s.t("drops") - 0.3)
    flow([p(x, y) for x, y in ((430, 150), (435, 220), (440, 290), (450, 350))], s.t("vagus") - 0.2, s.start + s.dur - 1.7, HORM, 7)
    beat(cv, s.t("slows"), s.start + s.dur - 1.7, p(450, 380), period=1.5, r=60)
    flow([p(x, y) for x, y in ((450, 480), (500, 650), (540, 850), (550, 1050))], s.t("widen") - 0.2, s.start + s.dur - 1.7, OXY, 7, sp=0.8)
    end(s, p(450, 380), 2.0)

    # ---------------- FIRST AID
    s = sc["help"]; p = mk(11)
    g.picture(shot(11), s.start - 0.6)
    g.say("WARNING SIGNS:", LX, 110, 32, MAROON, s.t("warning") - 0.3)
    g.say("lightheaded - sweaty - sick", LX - 10, 170, 24, MAROON, s.t("lightheaded") - 0.3)
    g.say("pale - vision narrows", LX, 220, 26, MAROON, s.t("pale") - 0.3)
    g.say("-> SIT or LIE DOWN", LX, 290, 32, GREEN_T, s.t("sit") - 0.3)
    g.label("on their BACK", p(120, 640), 380, s.t("back") - 0.3, PURPLE, 32)
    g.label("legs UP ~12 inches", p(620, 560), 470, s.t("twelve") - 0.3, GREEN_T, 32)
    g.say("loosen tight clothing", LX, 560, 28, GREEN_T, s.t("loosen") - 0.3)
    g.say("wake in ~1 min, sit up SLOWLY", LX - 10, 640, 24, PURPLE, s.t("wake") - 0.3)
    panel(720, 880, s.t("breathing", 2) - 0.3, PINK)
    g.say("NOT breathing?", LX, 780, 32, WARN, s.t("breathing", 2) - 0.3)
    g.say("call 911 + start CPR", LX, 840, 30, WARN, s.t("start") - 0.3)
    flow([p(x, y) for x, y in ((700, 540), (550, 500), (400, 560), (220, 620), (110, 640))], s.t("twelve") - 0.2, s.start + s.dur - 1.7, OXY, 8)
    end(s, None, zz=1.06)

    # ---------------- ORTHOSTATIC
    s = sc["stand"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("standing up TOO FAST", LX, 110, 34, MAROON, s.t("standing") - 0.3)
    g.label("GRAVITY: blood to legs", p(650, 620), 210, s.t("gravity") - 0.3, DEOXY, 30)
    g.say("reflex: squeeze + speed up", LX - 10, 300, 26, GREEN_T, s.t("squeezes") - 0.3)
    g.label("too slow -> DIZZY", p(655, 120), 390, s.t("dizzy") - 0.3, WARN, 32)
    panel(470, 600, s.t("orthostatic") - 0.3)
    g.say("ORTHOSTATIC", LX, 520, 36, PURPLE, s.t("orthostatic") - 0.3)
    g.say("HYPOTENSION", LX, 575, 36, PURPLE, s.t("hypotension") - 0.3)
    g.say("dehydration - medicines", LX, 660, 26, MAROON, s.t("dehydration") - 0.3)
    g.say("bed rest - older age", LX, 710, 26, MAROON, s.t("bed") - 0.3)
    panel(770, 900, s.t("slowly") - 0.3)
    g.say("stand SLOWLY, sit first", LX, 820, 28, GREEN_T, s.t("slowly") - 0.3)
    g.say("drink enough fluids", LX, 870, 26, GREEN_T, s.t("drink") - 0.3)
    flow([p(x, y) for x, y in ((640, 330), (620, 450), (600, 560), (590, 660))], s.t("gravity") - 0.2, s.start + s.dur - 1.7, DEOXY, 8, sp=0.9)
    flow([p(x, y) for x, y in ((660, 330), (690, 450), (700, 560), (705, 660))], s.t("gravity") - 0.2, s.start + s.dur - 1.7, DEOXY, 8, sp=0.9)
    cv.glow(s.t("dizzy"), p(655, 120), 3.0, 80, (200, 150, 230))
    end(s, p(655, 140), 2.0)

    # ---------------- BLOOD PRESSURE NUMBERS
    s = sc["bp"]; p = mk(14)
    g.picture(shot(14), s.start - 0.6)
    g.say("ADULT BLOOD PRESSURE", LX, 110, 34, MAROON, s.t("adults") - 0.3)
    g.say("NORMAL: below 120/80", LX, 190, 32, GREEN_T, s.t("normal") - 0.3)
    g.say("LOW: below 90/60", LX, 260, 32, DEOXY, s.t("ninety") - 0.3)
    g.say("(only if symptoms)", LX, 315, 26, DEOXY, s.t("symptoms") - 0.3)
    g.say("HIGH: 130/80 or more", LX, 390, 32, WARN, s.t("thirty") - 0.3)
    g.say("~HALF of US adults", LX, 460, 30, WARN, s.t("half") - 0.3)
    g.say("most feel NOTHING", LX, 520, 30, WARN, s.t("nothing") - 0.3)
    panel(600, 880, s.t("check") - 0.3)
    g.say("TO CHECK:", LX, 650, 30, PURPLE, s.t("check") - 0.3)
    g.label("sit quietly 5 min", p(330, 420), 710, s.t("quietly") - 0.3, PURPLE, 28)
    g.say("back supported, feet flat", LX, 770, 26, PURPLE, s.t("supported") - 0.3)
    g.label("cuff: bare arm, heart level", p(590, 500), 830, s.t("cuff") - 0.3, PURPLE, 26)
    cv.glow(s.t("normal"), p(860, 470), 3.0, 70, (140, 200, 150))
    end(s, p(590, 500), 2.0)

    # ---------------- PREVENTION
    s = sc["prevent"]; p = mk(15)
    g.picture(shot(15), s.start - 0.6)
    g.say("SAME causes, SAME habits", LX, 110, 30, MAROON, s.t("same") - 0.3)
    g.label("MOVE: 150 min / week", p(510, 230), 200, s.t("move") - 0.3, GREEN_T, 30)
    g.label("vegetables, fruit, grains", p(800, 420), 290, s.t("vegetables") - 0.3, GREEN_T, 28)
    g.label("LESS SALT", p(260, 440), 380, s.t("salt") - 0.3, WARN, 34)
    g.say("DON'T SMOKE", LX, 470, 34, WARN, s.t("smoke") - 0.3)
    g.label("BP, cholesterol, sugar", p(370, 780), 560, s.t("pressure") - 0.3, PURPLE, 28)
    g.say("sleep well - healthy weight", LX - 10, 650, 26, PURPLE, s.t("sleep") - 0.3)
    panel(740, 880, s.t("know") - 0.3)
    g.say("KNOW YOUR NUMBERS", LX, 810, 36, OXY, s.t("know") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(510, 510), period=0.85, r=70)
    end(s, None, zz=1.06)

    # ---------------- WHEN TO GET HELP (same picture)
    s = sc["warning"]; p = mk(15)
    g.say("CALL YOUR DOCTOR:", LX, 110, 34, PURPLE, s.t("doctor") - 0.3)
    g.say("- calf pain when walking", LX, 170, 26, PURPLE, s.t("calves") - 0.3)
    g.say("- dizzy on standing", LX, 220, 26, PURPLE, s.t("dizzy") - 0.3)
    g.say("- child: sore throat + fever", LX - 10, 270, 24, PURPLE, s.t("child") - 0.3)
    panel(340, 880, s.t("nine") - 0.3, PINK)
    g.say("CALL 911 NOW:", LX, 400, 40, WARN, s.t("nine") - 0.3)
    g.say("- ANY stroke sign", LX, 470, 30, WARN, s.t("stroke") - 0.3)
    g.say("  (even if it goes away)", LX, 520, 24, WARN, s.t("goes") - 0.3)
    g.say("- leg suddenly cold + pale", LX - 10, 590, 26, WARN, s.t("leg") - 0.3)
    g.say("- fainting + chest pain,", LX - 10, 660, 26, WARN, s.t("chest") - 0.3)
    g.say("  racing heart, breathless", LX - 10, 710, 24, WARN, s.t("racing") - 0.3)
    g.say("- fainting during EXERCISE", LX - 10, 780, 26, WARN, s.t("exercise") - 0.3)
    end(s, None, zz=1.06)

    # ---------------- RECAP
    s = sc["recap"]; p = mk(1)
    g.picture(shot(1), s.start - 0.6)
    g.say("most strokes: a CLOT", LX, 110, 30, MAROON, s.t("strokes") - 0.3)
    g.say("FAST - call right away", LX, 170, 30, WARN, s.t("fast") - 0.3)
    g.say("clots: neck arteries, A-fib", LX - 10, 230, 26, OXY, s.t("neck") - 0.3)
    g.say("PAD: calf pain walking", LX, 290, 28, GOLD_T, s.t("plaque") - 0.3)
    g.say("strep -> scarred valves", LX, 350, 28, PURPLE, s.t("strep") - 0.3)
    g.say("fainting: brain low on blood", LX - 10, 410, 24, BLUE_T, s.t("fainting") - 0.3)
    g.say("education only, not medical advice", LX - 10, 490, 20, MAROON, s.t("education") - 0.3)
    g.say("HEART SYSTEM: COMPLETE", LX, 570, 30, GREEN_T, s.t("completes") - 0.3)
    tn = s.t("next") - 0.6
    panel(650, 880, tn)
    g.say("NEXT: a new system", LX, 710, 32, PURPLE, tn)
    g.say("THE BREATHING SYSTEM", LX, 790, 32, BLUE_T, s.t("breathing") - 0.3)
    flow([p(x, y) for x, y in ((330, 470), (420, 420), (500, 385), (565, 358))], s.start + 0.5, s.start + s.dur - 1.7, OXY, 7)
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
        p = mk(3)
        s = sc["case"]
        g.picture(shot(3), 0.0, 0.3)
        g.label("FACE droops", p(455, 365), 220, s.t("face") - 0.3, WARN, 40)
        g.label("ARM drifts down", p(120, 810), 330, s.t("arm") - 0.3, WARN, 40)
        g.say("words SLURRED", LX, 440, 40, WARN, s.t("slurred") - 0.3)
        s = sc["turn"]
        g.say("~2 million cells / min", LX, 580, 34, MAROON, s.t("million") - 0.4)
        g.say("F.A.S.T. = ?", LX, 720, 56, GOLD_T, s.t("fast") - 0.4)
        cv.glow(sc["case"].t("face"), p(455, 365), 3.0, 60, (240, 110, 110))
        cv.glow(sc["case"].t("arm"), p(120, 810), 3.0, 70, (240, 110, 110))
        push(bd, 0.5, 1.1, t0 - 1, 480)
    else:
        p = mk(9)
        s = sc["case"]
        g.picture(shot(9), 0.0, 0.3)
        g.label("SORE THROAT", p(650, 345), 240, s.t("sore") - 0.3, WARN, 40)
        g.say("-> scarred HEART", LX, 340, 40, WARN, s.t("scar") - 0.3)
        g.say("untreated STREP", LX, 450, 34, MAROON, s.t("strep") - 0.3)
        cv.glow(s.t("sore"), p(650, 345), 3.0, 90, (240, 100, 100))
        s = sc["turn"]
        g.say("RHEUMATIC HEART", LX, 570, 34, PURPLE, s.t("rheumatic") - 0.3)
        g.say("~40 million people", LX, 640, 34, PURPLE, s.t("forty") - 0.3)
        g.say("HOW?", LX, 760, 60, GOLD_T, s.t("how") - 0.4)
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
