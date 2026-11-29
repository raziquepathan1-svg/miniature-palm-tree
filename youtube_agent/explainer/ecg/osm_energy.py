"""F3 HOW CELLS MAKE ENERGY: glycolysis, Krebs cycle, electron transport chain, ATP synthase - smooth single-page cinematic build.
Owner images art/energy/shot3-8 (+ whole human art/ear/shot1, cell art/cell/shot3).

    python3 osm_energy.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "energy")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "energy"
CELL = HERE.parent / "art" / "cell"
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
GLU, ATP_C, MITO, H_C, E_C, NUC = (200, 130, 40), (210, 160, 20), (220, 100, 60), (200, 60, 60), (230, 170, 40), (150, 110, 220)
SHORT_TITLES = {1: "Your Body Weight In ATP Every Day", 2: "What Oxygen Does In Your Cells"}
SHORT_Q = {1: "So what is this molecule?", 2: "So what does oxygen do in there?"}


def shot(n, folder=None):
    if n == 1:
        return Image.open(HERE.parent / "art" / "ear" / "shot1.png").convert("RGBA")
    im = Image.open((folder or ART) / f"shot{n}.jpg").convert("RGBA")
    return im.crop((CR, CR, 1376 - CR, 768 - CR)).resize((1376, 768), Image.LANCZOS)


def P(x, y, n=0):
    if n == 1:
        return P0(0, 0, x, y)
    return P0(0, 0, (x - CR) * 1376 / (1376 - 2 * CR), (y - CR) * 768 / (768 - 2 * CR))


def load(d):
    return NU.load(d)


def build():
    sc, t0 = load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    lead = kit[2]
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY: the whole body -> dive into a muscle
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("your OWN WEIGHT", 60, 220, 56, ATP_C, s.t("weight") - 0.4)
    g.say("in ATP, every day", 60, 320, 46, MAROON, s.t("atp") - 0.3)
    g.say("where does it come from?", 60, 480, 40, PURPLE, s.t("where") - 0.4)
    g.say("follow ONE sugar", 60, 640, 50, GREEN_T, s.t("follow") - 1.2)
    arm = P(575, 300, 1)
    cv.glow(s.t("food") - 0.3, arm, 3.0, 60, (230, 120, 120))
    g.clear(s.start + s.dur - 2.2)
    g.focus(s.start + s.dur, arm, 2.6, 2.2)

    # ---------------- GLUCOSE enters the cell
    s = sc["glucose"]
    g.picture(shot(3), s.start - 0.6)
    g.label("GLUCOSE (sugar)", P(390, 155), 150, s.t("glucose") - 0.3, GLU, 46)
    g.say("carried in your BLOOD", LX, 250, 40, RED_T, s.t("blood") - 0.4)
    g.label("CELL MEMBRANE", P(150, 420), 400, s.t("membrane") - 0.6, (60, 150, 150), 44)
    g.label("TRANSPORTER protein", P(470, 330), 530, s.t("transporters") - 0.3, BLUE_T, 40)
    g.label("now INSIDE the cell", P(423, 555), 680, s.t("cell") - 0.2, GREEN_T, 40)
    cv.flow([P(x, y) for x, y in ((390, 150), (420, 250), (423, 330), (423, 410), (423, 480), (423, 560))], s.t("enters") - 0.3, s.start + s.dur, 2.4, GLU, 14, 2)
    g.drift(s, 1.0, 1.7)
    g.clear(s.start + s.dur - 1.5)
    g.focus(s.start + s.dur, P(423, 555), 1.6, 1.6)

    # ---------------- GLYCOLYSIS in the cytoplasm
    s = sc["glycolysis"]
    g.picture(shot(4), s.start - 0.6)
    g.say("step 1: GLYCOLYSIS", LX, 110, 48, MAROON, s.t("glycolysis") - 0.3)
    g.label("CYTOPLASM", P(400, 580), 230, s.t("cytoplasm") - 0.4, NUC, 46)
    g.label("2 ATP to start", P(440, 295), 350, s.t("spends") - 0.2, ATP_C, 42)
    g.label("GLUCOSE (6 carbons)", P(350, 395), 470, s.t("splits") - 0.6, GLU, 38)
    g.label("2 x PYRUVATE (3 carbons)", P(580, 350), 590, s.t("pyruvate") - 0.3, BLUE_T, 34)
    g.labels.append(lead([(LX - 12, 586), (1050, 620), P(580, 440)], s.t("pyruvate") - 0.1, BLUE_T, 4, 0.5, arrow=True))
    g.label("net +2 ATP", P(645, 295), 720, s.t("net") - 0.3, GREEN_T, 46)
    g.say("NO oxygen needed", LX, 840, 46, RED_T, s.t("oxygen") - 0.6)
    g.drift(s)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- KREBS: locate the mitochondrion in the cell, dive in
    s = sc["krebs"]
    g.picture(shot(3, CELL), s.start - 0.6)
    g.say("step 2: the MITOCHONDRIA", LX, 150, 40, MITO, s.t("mitochondria") - 0.3)
    for x, y in ((335, 195), (530, 145), (255, 410), (705, 395), (510, 515)):
        cv.glow(s.start + 0.2, P(x, y), 2.6, 55, MITO)
    g.clear(s.start + 1.8)
    g.focus(s.start + 2.4, P(510, 515), 1.5, 2.0)
    g.picture(shot(5), s.start + 1.8)
    g.label("MATRIX (inner space)", P(430, 330), 280, s.t("matrix") - 0.3, GOLD_T, 40)
    g.label("KREBS CYCLE", P(530, 380), 410, s.t("krebs") - 0.3, MITO, 50)
    g.say("strips energy-rich ELECTRONS", LX, 540, 32, E_C, s.t("electrons") - 0.8)
    g.label("CO2 released", P(650, 235), 660, s.t("carbon") - 0.3, BLUE_T, 44)
    g.say("you BREATHE it out", LX, 780, 42, GREEN_T, s.t("breathe") - 0.4)
    cv.flow([P(530 + 75 * __import__("math").cos(a / 8 * 6.283), 380 + 70 * __import__("math").sin(a / 8 * 6.283)) for a in range(9)], s.t("loop") - 0.2, s.start + s.dur, 2.4, (240, 170, 60), 10, 3)
    cv.glow(s.t("krebs") - 0.2, P(530, 380), 3.0, 120, (250, 200, 120))
    g.drift(s, 3.4, 1.8)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(330, 400), 1.6, 1.6)

    # ---------------- ELECTRON TRANSPORT CHAIN
    s = sc["etc"]
    g.picture(shot(6), s.start - 0.6)
    g.say("step 3: INNER MEMBRANE", LX, 110, 42, MAROON, s.t("inner") - 0.3)
    g.label("PROTEIN COMPLEXES", P(480, 380), 230, s.t("complexes") - 0.3, BLUE_T, 40)
    g.labels.append(lead([(LX - 12, 226), (1100, 300), P(200, 400)], s.t("complexes") - 0.1, BLUE_T, 3, 0.5, arrow=True))
    g.labels.append(lead([(LX - 12, 226), (1100, 320), P(630, 400)], s.t("complexes"), BLUE_T, 3, 0.5, arrow=True))
    g.label("ELECTRONS (relay)", P(415, 380), 350, s.t("relay") - 0.4, E_C, 40)
    g.label("H+ pumped across", P(490, 255), 470, s.t("pump") - 0.3, H_C, 42)
    g.label("O2 + electrons -> WATER", P(630, 495), 600, s.t("water") - 0.8, GREEN_T, 34)
    g.say("that's why you BREATHE oxygen", LX, 750, 32, PURPLE, s.t("breathe") - 0.6)
    cv.flow([P(x, y) for x, y in ((195, 420), (230, 400), (300, 390), (340, 385), (380, 380), (415, 378), (455, 380), (515, 375), (560, 380), (610, 400), (635, 430))], s.t("electrons") - 0.2, s.start + s.dur, 2.6, (250, 200, 60), 10, 4)
    for x in (200, 480, 625):
        cv.flow([P(x, 480), P(x, 380), P(x, 280), P(x, 240)], s.t("pump") - 0.2, s.start + s.dur, 1.8, H_C, 9, 2)
    g.drift(s, 1.2, 1.8)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(750, 440), 1.6, 1.6)

    # ---------------- ATP SYNTHASE turbine
    s = sc["synthase"]
    g.picture(shot(7), s.start - 0.6)
    g.label("H+ flow back", P(460, 230), 140, s.t("flow") - 0.3, H_C, 44)
    g.label("ATP SYNTHASE", P(450, 610), 270, s.t("synthase") - 0.3, BLUE_T, 50)
    g.label("ROTOR spins (turbine)", P(530, 360), 400, s.t("spins") - 0.3, MAROON, 38)
    g.label("new ATP", P(565, 515), 530, s.t("builds") - 0.2, ATP_C, 50)
    g.say("MOST of your energy", LX, 680, 44, GREEN_T, s.t("most") - 0.4)
    g.say("~30 ATP per glucose", LX, 790, 46, GOLD_T, s.t("thirty") - 0.4)
    cv.flow([P(x, y) for x, y in ((460, 150), (460, 260), (462, 330), (462, 400), (464, 460), (466, 490))], s.t("flow") - 0.2, s.start + s.dur, 1.6, H_C, 9, 4)
    cv.flow([P(450 + 110 * __import__("math").cos(a / 10 * 6.283), 375 + 22 * __import__("math").sin(a / 10 * 6.283)) for a in range(11)], s.t("spins") - 0.2, s.start + s.dur, 1.2, (120, 120, 140), 8, 3)
    g.drift(s, 1.2, 1.7)
    g.clear(s.start + s.dur - 1.5)
    g.focus(s.start + s.dur, P(560, 515), 1.6, 1.5)

    # ---------------- ATP: the energy coin
    s = sc["atp"]
    g.picture(shot(8), s.start - 0.6)
    g.say("ATP = the ENERGY COIN", LX, 110, 44, ATP_C, s.t("coin") - 0.3)
    g.label("adenine (base)", P(210, 265), 230, s.t("coin") + 0.4, NUC, 38)
    g.label("ribose (sugar)", P(215, 360), 330, s.t("coin") + 0.8, GLU, 38)
    g.label("3 PHOSPHATES", P(415, 372), 440, s.t("phosphate") - 0.6, BLUE_T, 42)
    g.label("last one breaks = ENERGY", P(610, 330), 560, s.t("breaks") - 0.2, RED_T, 34)
    g.label("powers MUSCLES", P(810, 450), 680, s.t("muscles") - 0.3, (200, 80, 90), 42)
    g.say("+ nerves + almost every job", LX, 800, 32, GREEN_T, s.t("nerve") - 0.4)
    cv.glow(s.t("breaks") - 0.1, P(610, 330), 2.5, 140, (255, 210, 90))
    g.drift(s)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- RECAP on the whole cell
    s = sc["recap"]
    g.picture(shot(3, CELL), s.start - 0.6)
    g.say("remember the 3 steps:", LX, 110, 44, MAROON, s.start + 0.4)
    g.label("1 glycolysis: CYTOPLASM", P(300, 560), 240, s.t("glycolysis") - 0.3, NUC, 34)
    g.label("2 Krebs: MATRIX", P(690, 380), 370, s.t("krebs") - 0.3, MITO, 40)
    g.label("3 ETC + ATP synthase", P(718, 415), 500, s.t("electron") - 0.3, BLUE_T, 36)
    g.say("on the INNER MEMBRANE", LX, 570, 32, BLUE_T, s.t("inner") - 0.3)
    tn = s.t("next") - 1.0
    g.labels.append(g.panel(LX - 30, 700, 1900, 880, LILAC, tn - 0.3))
    g.say("next: how one cell", LX, 760, 38, PURPLE, tn)
    g.say("divides into TWO", LX, 830, 44, PURPLE, tn + 0.5)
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
        g.picture(shot(1), 0.0, 0.3)
        g.say("your OWN WEIGHT", 60, 260, 56, ATP_C, s.t("weight") - 0.4)
        g.say("made + recycled DAILY", 60, 380, 40, MAROON, s.t("recycles") - 0.4)
        g.clear(s.start + s.dur - 0.4)
        g.focus(s.start + s.dur, P(575, 300, 1), 2.4, 1.2)
        s = sc["turn"]
        g.picture(shot(8), s.start - 0.4, 0.8)
        g.say("every HEARTBEAT", LX, 260, 48, RED_T, s.t("heartbeat") - 0.4)
        g.say("every THOUGHT", LX, 380, 48, PURPLE, s.t("thought") - 0.4)
        g.say("?", LX + 200, 700, 200, GOLD_T, s.t("molecule") - 0.6)
        cv.glow(s.start + 0.3, P(610, 330), s.dur, 150, (255, 210, 90))
    else:
        s = sc["case"]
        g.picture(shot(5), 0.0, 0.3)
        g.say("the OXYGEN you breathe", LX, 240, 40, BLUE_T, s.t("oxygen") - 0.4)
        g.say("goes into these machines", LX, 360, 36, MAROON, s.t("machines") - 0.6)
        s = sc["twist"]
        g.say("without it: NO most energy", LX, 500, 32, RED_T, s.t("without") - 0.3)
        g.clear(s.start + s.dur - 0.4)
        g.focus(s.start + s.dur, P(330, 400), 1.5, 1.0)
        s = sc["clue"]
        g.picture(shot(6), s.start - 0.3, 0.7)
        g.say("what does oxygen", LX, 300, 48, GOLD_T, s.t("what") - 0.3)
        g.say("DO in there?", LX, 400, 56, GOLD_T, s.t("there") - 0.6)
        cv.glow(s.start + 0.2, P(630, 470), s.dur, 100, (120, 200, 230))

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"energy_story{n}")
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
    ov = OUT / f"energy_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"energy_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["energy"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "energy", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"e_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"e_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "energy", intro=True)
        f.replace(OUT / "final_energy.mp4")
        print("done ->", OUT / "final_energy.mp4")
