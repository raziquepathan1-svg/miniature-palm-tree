"""C2 HOW THE HEART WORKS (physiology): double circulation, path of blood, gas exchange, conduction system, valves, heart sounds.
Owner images art/heart2/shot3-7 (shot3: wrong downward arrow on the blue return vein painted out),
4-chamber section art/heart1/shot5, whole human art/ear/shot1.

    python3 osm_heart2.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart2")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "heart2"
H1 = HERE.parent / "art" / "heart1"
LEV = HERE.parent / "art" / "levels"
sys.path.insert(0, str(HERE.parent / "heart"))
import board as B  # noqa: E402

B.FONT[0] = B.SC
import osm_hanat as HA  # noqa: E402
import osm_brain as OB  # noqa: E402
import osm_neuron as NU  # noqa: E402
from osm_ear2 import Cine, P as P0  # noqa: E402
from osm_cell import Stage, LX  # noqa: E402

MAROON, PURPLE, BLUE_T, RED_T, GOLD_T, GREEN_T = OB.MAROON, OB.PURPLE, OB.BLUE_T, OB.RED_T, OB.GOLD_T, OB.GREEN_T
LILAC = OB.LILAC
CR = 26
OXY, DEOXY, HEART_C, ELEC, VALVE_C = (205, 40, 45), (55, 95, 200), (190, 60, 70), (215, 160, 0), (150, 120, 80)
SHORT_TITLES = {1: "Where Every Heartbeat Starts", 2: "What Makes The Lub Dub Sound"}
SHORT_Q = {1: "So where does the spark come from?", 2: "So what makes those sounds?"}
RIGHT_PATH = ((330, 120), (325, 250), (315, 370), (355, 465), (410, 560), (450, 500), (460, 380), (475, 285), (540, 238), (610, 220))
LEFT_PATH = ((650, 305), (590, 320), (560, 420), (600, 560), (520, 480), (445, 355), (420, 240), (440, 150), (460, 95))


def shot(n, folder=None):
    if n == 1:
        return Image.open(HERE.parent / "art" / "ear" / "shot1.png").convert("RGBA")
    name = n if isinstance(n, str) else f"shot{n}"
    im = Image.open((folder or ART) / f"{name}.jpg").convert("RGBA")
    return im.crop((CR, CR, 1376 - CR, 768 - CR)).resize((1376, 768), Image.LANCZOS)


def P(x, y, n=0):
    if n == 1:
        return P0(0, 0, x, y)
    return P0(0, 0, (x - CR) * 1376 / (1376 - 2 * CR), (y - CR) * 768 / (768 - 2 * CR))


def load(d):
    return NU.load(d)


def loops(cv, t0, t1):
    """animated flow on the two circuits (shot3)."""
    cv.flow([P(x, y) for x, y in ((420, 300), (340, 292), (275, 245), (285, 175), (330, 150))], t0, t1, 1.8, DEOXY, 9, 2)
    cv.flow([P(x, y) for x, y in ((560, 150), (610, 190), (605, 260), (545, 300), (485, 318))], t0, t1, 1.8, OXY, 9, 2)
    cv.flow([P(x, y) for x, y in ((485, 330), (565, 300), (600, 380), (600, 520), (575, 640), (500, 680))], t0, t1, 2.4, OXY, 9, 3)
    cv.flow([P(x, y) for x, y in ((380, 680), (310, 640), (290, 520), (290, 400), (320, 322), (400, 320))], t0, t1, 2.4, DEOXY, 9, 3)


def build():
    sc, t0 = load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("~5 LITERS every minute", 60, 220, 50, OXY, s.t("five") - 0.4)
    g.say("= all your blood", 60, 320, 42, MAROON, s.t("roughly") - 0.3)
    g.say("follow ONE drop", 60, 470, 44, DEOXY, s.t("follow") - 0.3)
    g.say("+ find the SPARK", 60, 560, 44, ELEC, s.t("spark") - 0.3)
    hp = P(680, 215, 1)
    cv.glow(s.start + 1.0, hp, s.dur, 60, (230, 100, 100))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, hp, 2.6, 1.8)

    # ---------------- TWO CIRCUITS
    s = sc["circuits"]
    g.picture(shot(3), s.start - 0.4)
    g.say("2 PUMPS side by side", LX, 110, 44, MAROON, s.t("two") - 0.3)
    g.label("LUNGS (short loop)", P(350, 150), 240, s.t("lungs") - 0.3, DEOXY, 38)
    g.label("RIGHT side -> lungs", P(410, 380), 350, s.t("right") - 0.3, DEOXY, 36)
    g.label("LEFT side -> body", P(470, 390), 460, s.t("left") - 0.3, OXY, 38)
    g.label("WHOLE BODY (long loop)", P(440, 560), 570, s.t("whole") - 0.3, OXY, 34)
    g.say("BLUE = low oxygen", LX, 700, 40, DEOXY, s.t("blue") - 0.3)
    g.say("RED = rich in oxygen", LX, 790, 40, OXY, s.t("red") - 0.3)
    loops(cv, s.t("right"), s.start + s.dur)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(440, 380), 2.4, 1.8)

    # ---------------- RIGHT SIDE path (4-chamber section)
    s = sc["rightside"]
    g.picture(shot(5, H1), s.start - 0.6)
    g.say("the RIGHT side", LX, 110, 46, DEOXY, s.start + 0.4)
    g.label("VENA CAVA", P(330, 130), 230, s.t("vena") - 0.3, DEOXY, 42)
    g.label("RIGHT ATRIUM", P(310, 380), 340, s.t("atrium") - 0.3, DEOXY, 40)
    g.label("TRICUSPID valve", P(355, 465), 450, s.t("tricuspid") - 0.3, VALVE_C, 38)
    g.label("RIGHT VENTRICLE", P(400, 555), 560, s.t("ventricle") - 0.3, DEOXY, 38)
    g.label("PULMONARY ARTERY -> lungs", P(560, 230), 680, s.t("artery") - 0.5, PURPLE, 32)
    cv.flow([P(x, y) for x, y in RIGHT_PATH], s.t("arrives") - 0.2, s.start + s.dur, 3.2, DEOXY, 11, 1)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(600, 220), 2.0, 1.6)

    # ---------------- LUNGS: gas exchange
    s = sc["lungs"]
    g.picture(shot(4), s.start - 0.6)
    g.label("ALVEOLI (air sacs)", P(430, 470), 220, s.t("alveoli") - 0.3, HEART_C, 40)
    g.label("CAPILLARIES", P(210, 420), 340, s.t("capillaries") - 0.3, PURPLE, 42)
    g.say("CO2 OUT", LX, 470, 50, DEOXY, s.t("carbon") - 0.3)
    g.say("O2 IN", LX, 560, 50, OXY, s.t("oxygen") - 0.3)
    g.label("dark -> BRIGHT red", P(690, 430), 690, s.t("dark") - 0.3, OXY, 38)
    cv.glow(s.t("carbon"), P(430, 470), 4.0, 150, (240, 140, 150))
    g.clear(s.start + s.dur - 1.2)

    # ---------------- LEFT SIDE path
    s = sc["leftside"]
    g.picture(shot(5, H1), s.start - 0.8, 1.4)
    g.say("the LEFT side", LX, 110, 46, OXY, s.start + 0.4)
    g.label("PULMONARY VEINS", P(650, 305), 220, s.t("pulmonary") - 0.3, OXY, 38)
    g.label("LEFT ATRIUM", P(565, 320), 320, s.t("atrium") - 0.3, OXY, 40)
    g.label("MITRAL valve", P(560, 420), 420, s.t("mitral") - 0.3, VALVE_C, 40)
    g.label("LEFT VENTRICLE", P(600, 540), 520, s.t("ventricle") - 0.3, OXY, 40)
    g.label("AORTIC valve", P(442, 352), 620, s.t("aortic") - 0.3, VALVE_C, 40)
    g.label("AORTA -> whole body", P(440, 150), 720, s.t("aorta") - 0.3, OXY, 38)
    g.say("1 trip = about 1 MINUTE", LX, 830, 36, GREEN_T, s.t("trip") - 0.4)
    cv.flow([P(x, y) for x, y in LEFT_PATH], s.t("returns") - 0.2, s.start + s.dur, 3.2, OXY, 11, 1)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- THE SPARK: conduction system
    s = sc["spark"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("its OWN electricity", LX, 110, 44, ELEC, s.t("electrical") - 0.3)
    g.label("SA NODE (pacemaker)", P(315, 315), 230, s.t("sinoatrial") - 0.3, ELEC, 38)
    g.say("atria SQUEEZE", LX, 320, 38, HEART_C, s.t("squeeze") - 0.3)
    g.label("AV NODE (short pause)", P(445, 413), 430, s.t("atrioventricular") - 0.3, ELEC, 36)
    g.say("ventricles FILL", LX, 520, 38, OXY, s.t("fill") - 0.3)
    g.label("BUNDLE (septum)", P(478, 490), 620, s.t("bundle") - 0.3, MAROON, 38)
    g.label("BUNDLE BRANCHES", P(560, 520), 710, s.t("branches") - 0.3, MAROON, 36)
    g.label("PURKINJE FIBERS", P(560, 625), 810, s.t("purkinje") - 0.3, ELEC, 38)
    g.say("squeeze BOTTOM-UP", LX, 900, 34, RED_T, s.t("bottom") - 0.4)
    cv.glow(s.t("sinoatrial"), P(315, 315), 3.0, 60, (255, 230, 90))
    cv.flow([P(x, y) for x, y in ((315, 315), (300, 370), (330, 430), (400, 420), (445, 413))], s.t("spreads") - 0.2, s.start + s.dur, 1.2, ELEC, 8, 3)
    cv.flow([P(x, y) for x, y in ((445, 413), (478, 490), (500, 580), (540, 640), (620, 600), (680, 480))], s.t("races") - 0.2, s.start + s.dur, 1.2, ELEC, 8, 3)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- VALVES open / shut
    s = sc["valves"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("VALVES = one-way", LX, 110, 46, GREEN_T, s.t("valves") - 0.3)
    g.label("OPEN: blood flows through", P(262, 330), 250, s.start + 0.8, OXY, 32)
    g.label("SHUT: tricuspid + mitral", P(745, 300), 380, s.t("snaps") - 0.3, VALVE_C, 32)
    g.label("CORDS stop flipping back", P(755, 470), 510, s.t("cords") - 0.3, PURPLE, 32)
    g.say("relax: PULMONARY + AORTIC", LX, 650, 32, MAROON, s.t("relax") - 0.3)
    g.say("valves close", LX, 720, 36, MAROON, s.t("close") - 0.3)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- SOUNDS
    s = sc["sounds"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.label("STETHOSCOPE", P(565, 375), 200, s.t("stethoscope") - 0.3, MAROON, 42)
    g.say("LUB = tricuspid + mitral", LX, 340, 36, DEOXY, s.t("lub") - 0.2)
    g.say("DUB = aortic + pulmonary", LX, 440, 36, OXY, s.t("dub") - 0.2)
    tp = s.t("normal") - 0.6
    g.labels.append(g.panel(LX - 30, 560, 1900, 800, LILAC, tp - 0.3))
    g.say("normal at rest:", LX, 620, 36, PURPLE, tp)
    g.say("60 - 100 / minute", LX, 710, 50, PURPLE, s.t("sixty") - 0.3)
    cv.glow(s.t("lub"), P(470, 430), 2.0, 140, (240, 110, 110))
    cv.glow(s.t("dub"), P(470, 430), 2.0, 140, (240, 110, 110))
    g.drift(s, 1.0, 0.8)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP on the circuits
    s = sc["recap"]
    g.picture(shot(3), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("RIGHT -> lungs", LX, 210, 42, DEOXY, s.t("right") - 0.3)
    g.say("LEFT -> body", LX, 300, 42, OXY, s.t("left") - 0.3)
    g.say("VALVES: one way", LX, 390, 42, GREEN_T, s.t("valves") - 0.3)
    g.say("SA NODE sets the pace", LX, 480, 38, ELEC, s.t("sinoatrial") - 0.3)
    loops(cv, s.start + 0.5, s.start + s.dur)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 600, 1900, 880, LILAC, tn - 0.3))
    g.say("next: HEART DISEASES", LX, 660, 38, RED_T, tn)
    g.say("+ how to PREVENT them", LX, 740, 36, GREEN_T, s.t("prevent") - 0.4)
    g.drift(s, 0.8, 0.5)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def build_short(n):
    sc, t0 = load(EP / f"short{n}")
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)
    if n == 1:
        s = sc["case"]
        g.picture(shot(7), 0.0, 0.3)
        g.say("~100,000 beats a day", LX, 260, 46, HEART_C, s.t("hundred") - 0.4)
        g.say("no ORDERS from you", LX, 360, 40, MAROON, s.t("without") - 0.3)
        g.clear(s.start + s.dur - 0.3)
        g.focus(s.start + s.dur + 0.2, P(470, 430), 2.0, 1.0)
        s = sc["turn"]
        g.picture(shot(5), s.start - 0.3, 0.8)
        g.say("ONE tiny spot", LX, 260, 52, ELEC, s.t("tiny") - 0.4)
        g.say("WHERE?", LX, 420, 80, GOLD_T, s.t("where") - 0.3)
        cv.glow(s.t("spark") - 0.5, P(315, 315), s.dur, 70, (255, 230, 90))
    else:
        s = sc["case"]
        g.picture(shot(7), 0.0, 0.3)
        g.say("LUB", LX, 260, 80, DEOXY, s.t("lub") - 0.2)
        g.say("DUB", LX + 260, 260, 80, OXY, s.t("dub") - 0.2)
        cv.glow(s.t("lub"), P(470, 430), 1.5, 140, (240, 110, 110))
        cv.glow(s.t("dub"), P(470, 430), 1.5, 140, (240, 110, 110))
        s = sc["twist"]
        g.say("NOT the muscle", LX, 420, 52, RED_T, s.t("neither") - 0.3)
        s = sc["clue"]
        g.say("SO WHAT?", LX, 580, 70, GOLD_T, s.t("what") - 0.3)
        g.focus(s.start + s.dur, P(470, 430), 1.3, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"heart2_story{n}")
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
    ov = OUT / f"heart2_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"heart2_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["heart2"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "heart2", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"h2_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"h2_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "heart2", intro=True)
        f.replace(OUT / "final_heart2.mp4")
        print("done ->", OUT / "final_heart2.mp4")
