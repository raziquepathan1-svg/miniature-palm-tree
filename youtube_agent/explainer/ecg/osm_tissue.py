"""F5 THE 4 TISSUE TYPES: epithelial, connective, muscle, nervous - zoom from the body into the stomach wall, into each tissue, back to the organ; repair.
Owner images art/tissue/shot3-8 + whole human art/ear/shot1.

    python3 osm_tissue.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "tissue")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "tissue"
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
EPI, CON, MUS, NER, VES = (200, 90, 140), (200, 140, 40), (190, 60, 60), (110, 90, 200), (60, 110, 190)
SHORT_TITLES = {1: "30 Trillion Cells Just 4 Kinds", 2: "Why Heart Muscle Beats As One"}
SHORT_Q = {1: "Can you name all four?", 2: "So how is it different from your arm muscle?"}
STOMACH = (715, 285)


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


def wall_labels(g, s, keys, sizes=44):
    """the 4 layers of the stomach wall, each pointed out."""
    rows = (("LINING = epithelial", P(300, 370), EPI), ("blood vessels = connective", P(530, 280), CON),
            ("smooth MUSCLE", P(470, 570), MUS), ("NERVES = nervous", P(650, 250), NER))
    for (name, pt, col), (k, y) in zip(rows, keys):
        g.label(name, pt, y, k, col, sizes if len(name) < 20 else 34)


def build():
    sc, t0 = load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    lead = kit[2]
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY: whole body -> the stomach
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("~30 TRILLION cells", 60, 220, 54, MAROON, s.t("thirty") - 0.4)
    g.say("just 4 KINDS of tissue", 60, 330, 46, GREEN_T, s.t("four") - 0.4)
    st = P(*STOMACH, 1)
    g.label("STOMACH", st, 520, s.t("stomach") - 0.3, RED_T, 52)
    cv.glow(s.t("stomach") - 0.1, st, 3.0, 50, (230, 120, 120))
    g.clear(s.start + s.dur - 1.8)
    g.focus(s.start + s.dur + 0.2, st, 2.8, 2.0)

    # ---------------- THE STOMACH WALL: 4 layers
    s = sc["wall"]
    g.picture(shot(7), s.start - 0.4)
    g.say("TISSUE = similar cells,", LX, 110, 40, MAROON, s.t("tissue") - 0.3)
    g.say("ONE job", LX, 180, 46, MAROON, s.t("job") - 0.4)
    wall_labels(g, s, ((s.t("lining") - 0.2, 330), (s.t("blood") - 0.3, 470), (s.t("muscle") - 0.3, 610), (s.t("nerves") - 0.3, 750)))
    g.drift(s, 1.0, 1.0)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(300, 370), 2.2, 1.6)

    # ---------------- 1 EPITHELIAL
    s = sc["epithelial"]
    g.picture(shot(3), s.start - 0.6)
    g.say("1  EPITHELIAL", LX, 110, 52, EPI, s.t("epithelial") - 0.3)
    g.say("COVERS + LINES", LX, 200, 40, EPI, s.t("covers") - 0.3)
    g.label("packed like TILES", P(240, 460), 330, s.t("tiles") - 0.5, MAROON, 40)
    g.label("BASEMENT MEMBRANE", P(320, 515), 460, s.t("basement") - 0.3, CON, 38)
    g.label("CILIA (sweep mucus)", P(460, 180), 590, s.t("cilia") - 0.3, BLUE_T, 38)
    g.label("MICROVILLI (absorb)", P(740, 340), 720, s.t("microvilli") - 0.3, GREEN_T, 38)
    g.labels.append(lead([(LX - 12, 716), (1150, 690), P(450, 415)], s.t("microvilli") - 0.2, GREEN_T, 4, 0.5, arrow=True))
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- 2 CONNECTIVE
    s = sc["connective"]
    g.picture(shot(4), s.start - 0.8, 1.4)
    g.say("2  CONNECTIVE", LX, 110, 52, CON, s.t("connective") - 0.3)
    g.say("supports + connects", LX, 200, 36, CON, s.t("supports") - 0.3)
    g.label("cells FAR APART", P(500, 310), 320, s.t("apart") - 0.4, MAROON, 38)
    g.label("COLLAGEN fibers", P(300, 230), 430, s.t("collagen") - 0.3, RED_T, 40)
    g.label("FIBROBLAST", P(500, 310), 540, s.t("fibroblasts") - 0.3, CON, 40)
    g.label("FAT cell", P(360, 400), 650, s.t("fat") - 0.3, GOLD_T, 40)
    g.label("BONE", P(775, 400), 760, s.t("bone") - 0.2, (150, 120, 80), 44)
    g.label("BLOOD", P(862, 395), 860, s.t("blood") - 0.2, RED_T, 44)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- 3 MUSCLE
    s = sc["muscle"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("3  MUSCLE = contracts", LX, 110, 46, MUS, s.t("contract") - 0.3)
    g.label("SKELETAL (moves bones)", P(200, 380), 250, s.t("skeletal") - 0.3, MUS, 36)
    g.label("many NUCLEI", P(225, 430), 350, s.t("nuclei") - 0.3, PURPLE, 38)
    g.label("CARDIAC (heart only)", P(460, 395), 480, s.t("cardiac") - 0.3, RED_T, 38)
    g.label("INTERCALATED DISCS", P(430, 480), 580, s.t("intercalated") - 0.3, MAROON, 36)
    g.label("SMOOTH (stomach, vessels)", P(730, 400), 720, s.t("smooth") - 0.3, (200, 110, 110), 32)
    g.say("works AUTOMATICALLY", LX, 820, 36, GREEN_T, s.t("thinking") - 0.6)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- 4 NERVOUS
    s = sc["nervous"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("4  NERVOUS", LX, 110, 52, NER, s.t("fourth") - 0.2)
    g.label("NEURON", P(245, 270), 240, s.t("neurons") - 0.3, NER, 48)
    g.say("electrical SIGNALS", LX, 320, 36, NER, s.t("electrical") - 0.3)
    g.label("DENDRITES (receive)", P(140, 210), 450, s.t("dendrites") - 0.3, BLUE_T, 38)
    g.label("AXON (sends)", P(490, 268), 570, s.t("axon") - 0.3, MAROON, 42)
    g.label("MYELIN (insulation)", P(590, 262), 690, s.t("myelin") - 0.3, GOLD_T, 38)
    g.label("GLIAL cells (support)", P(480, 320), 820, s.t("glial") - 0.3, GREEN_T, 36)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- ORGAN: back out to the stomach wall
    s = sc["organ"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("4 TISSUES = 1 ORGAN", LX, 110, 50, MAROON, s.t("organ") - 0.3)
    rows = (("LINING: acid + enzymes", P(300, 370), EPI, "acid"), ("CONNECTIVE: blood supply", P(530, 280), CON, "connective"),
            ("MUSCLE: churns food", P(470, 570), MUS, "smooth"), ("NERVES: timing", P(650, 250), NER, "nerves"))
    for k, (name, pt, col, w) in enumerate(rows):
        g.label(name, pt, 280 + 140 * k, s.t(w) - 0.3, col, 34)
    g.drift(s, 1.0, 1.0)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- REPAIR + when to get help
    s = sc["repair"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("tissues REPAIR", LX, 110, 50, GREEN_T, s.t("repair") - 0.3)
    g.label("SCAB", P(450, 240), 230, s.t("scab") - 0.3, RED_T, 48)
    g.label("new EPITHELIAL cells", P(570, 275), 350, s.t("crawl") - 0.4, EPI, 36)
    g.labels.append(lead([(LX - 12, 346), (1150, 380), P(380, 300)], s.t("crawl") - 0.3, EPI, 4, 0.5, arrow=True))
    g.label("new CONNECTIVE + vessels", P(470, 450), 470, s.t("gap") - 0.6, CON, 32)
    g.say("deep cut: SCAR (collagen)", LX, 580, 32, MAROON, s.t("scar") - 0.3)
    tp = s.t("clean") - 0.6
    g.labels.append(g.panel(LX - 30, 650, 1900, 1010, LILAC, tp - 0.3))
    g.say("keep it CLEAN + covered", LX, 700, 34, PURPLE, tp)
    g.say("get help: DEEP, won't stop", LX, 790, 32, RED_T, s.t("deep", 2) - 0.3)
    g.say("bleeding, or INFECTED", LX, 860, 32, RED_T, s.t("infection") - 0.6)
    g.say("(redness, warmth, pus)", LX, 930, 30, RED_T, s.t("redness") - 0.3)
    g.drift(s, 1.0, 1.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- RECAP on the stomach wall
    s = sc["recap"]
    g.picture(shot(7), s.start - 0.6)
    g.say("remember the 4:", LX, 110, 46, MAROON, s.start + 0.3)
    rows = (("EPITHELIAL covers", P(300, 370), EPI, "epithelial"), ("CONNECTIVE supports", P(530, 280), CON, "connective"),
            ("MUSCLE moves", P(470, 570), MUS, "muscle"), ("NERVOUS controls", P(650, 250), NER, "nervous"))
    for k, (name, pt, col, w) in enumerate(rows):
        g.label(name, pt, 230 + 110 * k, s.t(w) - 0.3, col, 38)
    tn = s.t("next") - 0.8
    g.labels.append(g.panel(LX - 30, 720, 1900, 940, LILAC, tn - 0.3))
    g.say("next: cells to SYSTEMS", LX, 780, 38, PURPLE, tn)
    g.say("the levels of the body", LX, 860, 34, PURPLE, tn + 0.5)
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
        g.say("~30 TRILLION cells", 60, 300, 54, MAROON, s.t("thirty") - 0.4)
        g.clear(s.start + s.dur - 0.3)
        g.focus(s.start + s.dur + 0.2, P(*STOMACH, 1), 2.6, 1.2)
        s = sc["turn"]
        g.picture(shot(7), s.start - 0.3, 0.8)
        g.say("just 4 KINDS", LX, 260, 56, GREEN_T, s.t("four") - 0.4)
        g.say("?", LX + 200, 650, 200, PURPLE, s.t("name") - 0.4)
        for pt, col in ((P(300, 370), EPI), (P(530, 280), CON), (P(470, 570), MUS), (P(650, 250), NER)):
            cv.glow(s.t("four"), pt, s.dur, 60, col)
    else:
        s = sc["case"]
        g.picture(shot(5), 0.0, 0.3)
        g.say("~100,000 beats", LX, 240, 50, RED_T, s.t("hundred") - 0.4)
        g.say("EVERY DAY", LX, 340, 46, MAROON, s.t("day") - 0.4)
        cv.glow(s.start + 0.3, P(460, 395), 3.5, 120, (230, 110, 110))
        s = sc["twist"]
        g.label("special JUNCTIONS", P(430, 480), 480, s.t("junctions") - 0.4, MAROON, 38)
        g.say("= contract AS ONE", LX, 570, 40, RED_T, s.t("contract") - 0.3)
        s = sc["clue"]
        g.say("vs your ARM?", LX, 720, 56, GOLD_T, s.t("arm") - 0.6)
        cv.glow(s.start, P(200, 380), s.dur, 120, (230, 190, 90))

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"tissue_story{n}")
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
    ov = OUT / f"tissue_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"tissue_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["tissue"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "tissue", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"t_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"t_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "tissue", intro=True)
        f.replace(OUT / "final_tissue.mp4")
        print("done ->", OUT / "final_tissue.mp4")
