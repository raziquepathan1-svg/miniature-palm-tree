"""F6 LEVELS OF ORGANIZATION: organism -> organ system -> organ -> tissue -> cell -> chemical, then built back up.
Owner images art/levels/shot3-6 (shot3: two extra balls on the oxygen + stray bond lines painted out, water = H2O),
whole human art/ear/shot1, cardiac muscle art/tissue/shot5, cell art/cell/shot3, recap grid art/levels/recap.jpg.

    python3 osm_levels.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "levels")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "levels"
CELL = HERE.parent / "art" / "cell"
TIS = HERE.parent / "art" / "tissue"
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
CHEM, CELLC, TISC, ORG, SYS, ORGM = (60, 110, 190), (150, 110, 220), (190, 60, 60), (200, 80, 90), (90, 90, 180), (40, 140, 110)
ART_C, VEIN_C = (200, 50, 50), (60, 90, 190)
SHORT_TITLES = {1: "Your Body Is Built In 6 Levels", 2: "11 Organ Systems Inside You"}
SHORT_Q = {1: "So what are the other five?", 2: "So which system is your heart in?"}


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


def build():
    sc, t0 = load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    lead = kit[2]
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY: the whole person
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("ATOM  ->  PERSON", 60, 220, 52, MAROON, s.t("atom") - 0.4)
    g.say("built in LEVELS", 60, 330, 48, GREEN_T, s.t("levels") - 0.4)
    g.say("dive DOWN, then build UP", 60, 480, 38, PURPLE, s.t("dive") - 0.3)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- 6 ORGANISM + organ systems
    s = sc["organism"]
    g.picture(shot(6), s.start - 0.6)
    g.say("6  ORGANISM = you", LX, 110, 48, ORGM, s.t("organism") - 0.3)
    g.say("11 ORGAN SYSTEMS", LX, 210, 44, MAROON, s.t("eleven") - 0.3)
    g.label("SKELETAL (holds you up)", P(148, 261), 360, s.t("skeleton") - 0.3, (150, 120, 80), 34)
    g.label("MUSCULAR (moves you)", P(432, 279), 490, s.t("muscles") - 0.3, RED_T, 34)
    g.label("NERVOUS (controls)", P(769, 270), 620, s.t("nervous") - 0.3, PURPLE, 38)
    g.labels.append(lead([(LX - 12, 616), (1250, 560), P(769, 108)], s.t("nervous") - 0.1, PURPLE, 4, 0.5, arrow=True))
    g.drift(s, 1.0, 1.0)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- 5 ORGAN SYSTEM: cardiovascular
    s = sc["system"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("5  ORGAN SYSTEM", LX, 110, 48, SYS, s.t("cardiovascular") - 0.3)
    g.say("CARDIOVASCULAR", LX, 190, 44, RED_T, s.t("cardiovascular") + 0.3)
    g.say("organs + ONE big job", LX, 290, 36, MAROON, s.t("group") - 0.3)
    g.label("HEART", P(475, 355), 420, s.t("heart") - 0.3, RED_T, 50)
    g.label("ARTERIES (away)", P(560, 640), 560, s.t("arteries") - 0.3, ART_C, 40)
    g.label("VEINS (back)", P(455, 470), 690, s.t("veins") - 0.3, VEIN_C, 40)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(475, 355), 2.4, 1.8)

    # ---------------- 4 ORGAN: the heart
    s = sc["organ"]
    g.picture(shot(4), s.start - 0.6)
    g.say("4  ORGAN", LX, 110, 52, ORG, s.t("zoom") - 0.2)
    g.say("2+ TISSUE types together", LX, 200, 34, MAROON, s.t("structure") - 0.3)
    g.label("AORTA", P(440, 200), 320, s.t("aorta") - 0.3, ART_C, 46)
    g.label("PULMONARY ARTERY", P(560, 245), 430, s.t("pulmonary") - 0.3, PURPLE, 38)
    g.label("VENA CAVA", P(320, 160), 540, s.t("vena") - 0.3, VEIN_C, 44)
    g.label("heart WALL = muscle", P(560, 520), 680, s.t("wall") - 0.3, ORG, 40)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(560, 520), 2.4, 1.8)

    # ---------------- 3 TISSUE: cardiac muscle
    s = sc["tissue"]
    g.picture(shot(5, TIS), s.start - 0.6)
    g.say("3  TISSUE", LX, 110, 52, TISC, s.t("tissue") - 0.3)
    g.say("similar cells, ONE job", LX, 200, 36, MAROON, s.t("similar") - 0.3)
    g.label("CARDIAC MUSCLE", P(460, 395), 340, s.t("cardiac") - 0.3, TISC, 44)
    g.label("INTERCALATED DISCS", P(430, 480), 470, s.t("intercalated") - 0.3, MAROON, 36)
    g.say("= beat TOGETHER", LX, 570, 40, RED_T, s.t("together") - 0.4)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(460, 395), 2.4, 1.8)

    # ---------------- 2 CELL
    s = sc["cell"]
    g.picture(shot(3, CELL), s.start - 0.6)
    g.say("2  CELL", LX, 110, 52, CELLC, s.t("cells") - 0.3)
    g.say("smallest LIVING unit", LX, 200, 38, MAROON, s.t("smallest") - 0.3)
    g.label("MEMBRANE", P(175, 420), 340, s.t("membrane") - 0.3, (70, 150, 160), 44)
    g.label("NUCLEUS (DNA)", P(450, 345), 470, s.t("nucleus") - 0.3, CELLC, 44)
    g.label("MITOCHONDRIA", P(690, 380), 600, s.t("mitochondria") - 0.3, (220, 100, 60), 42)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(450, 345), 2.4, 1.8)

    # ---------------- 1 CHEMICAL
    s = sc["chemical"]
    g.picture(shot(3), s.start - 0.6)
    g.say("1  CHEMICAL", LX, 110, 52, CHEM, s.t("chemical") - 0.3)
    g.label("ATOMS", P(125, 245), 240, s.t("atoms") - 0.3, GOLD_T, 46)
    g.label("WATER (H2O)", P(264, 370), 360, s.t("water") - 0.3, CHEM, 42)
    g.label("PROTEIN", P(490, 380), 480, s.t("proteins") - 0.3, PURPLE, 44)
    g.label("DNA", P(680, 370), 600, s.t("dna") - 0.2, BLUE_T, 48)
    g.say("= MOLECULES", LX, 720, 46, MAROON, s.t("everything") - 0.3)
    g.drift(s, 1.0, 1.0)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- RECAP: build it back up
    s = sc["recap"]
    g.picture(shot("recap"), s.start - 0.6)
    g.say("build it UP:", LX, 110, 48, MAROON, s.start + 0.3)
    for k, (w, txt, col) in enumerate((("atoms", "molecules", CHEM), ("cells", "-> cells", CELLC), ("tissues", "-> tissues", TISC),
                                        ("organs", "-> organs", ORG), ("systems", "-> systems", SYS), ("you", "-> YOU", ORGM))):
        g.say(txt, LX, 200 + 80 * k, 40, col, s.t(w) - 0.3)
    g.say("1 bad cell type can", LX, 720, 32, RED_T, s.t("problem") - 0.3)
    g.say("affect a WHOLE system", LX, 780, 32, RED_T, s.t("affect") - 0.4)
    g.drift(s, 0.8, 0.5)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- NEXT: the cardiovascular system begins
    s = sc["next"]
    g.picture(shot(4), s.start - 0.6)
    g.say("FOUNDATION: done", LX, 150, 44, GREEN_T, s.t("foundation") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 300, 1900, 620, LILAC, tn - 0.3))
    g.say("next: CARDIOVASCULAR", LX, 360, 40, PURPLE, tn)
    g.say("1  the HEART", LX, 440, 44, RED_T, s.t("heart") - 0.3)
    g.say("where - what - how", LX, 530, 36, PURPLE, s.t("where") - 0.3)
    cv.glow(s.t("heart") - 0.2, P(430, 420), 4.0, 200, (230, 110, 110))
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
        g.picture(shot("recap"), 0.0, 0.3)
        g.say("6 LEVELS", LX, 260, 64, MAROON, s.t("six") - 0.4)
        g.clear(s.start + s.dur - 0.3)
        g.focus(s.start + s.dur + 0.2, P(250, 220), 2.2, 1.2)
        s = sc["turn"]
        g.picture(shot(3), s.start - 0.3, 0.8)
        g.say("ATOMS -> MOLECULES", LX, 260, 40, CHEM, s.t("atoms") - 0.4)
        g.say("then...?", LX, 400, 56, PURPLE, s.t("other") - 0.4)
        g.say("?", LX + 200, 700, 200, GOLD_T, s.t("five") - 0.4)
    else:
        s = sc["case"]
        g.picture(shot(6), 0.0, 0.3)
        g.say("11 ORGAN SYSTEMS", LX, 260, 46, MAROON, s.t("eleven") - 0.4)
        g.say("working TOGETHER", LX, 360, 40, GREEN_T, s.t("together") - 0.4)
        g.clear(s.start + s.dur - 0.3)
        s = sc["twist"]
        g.picture(shot(4), s.start - 0.3, 0.8)
        g.say("1 organ", LX, 260, 56, RED_T, s.t("organ") - 0.4)
        g.say("in 1 system", LX, 360, 48, MAROON, s.t("one", 2) - 0.4)
        s = sc["clue"]
        g.say("WHICH system?", LX, 560, 52, GOLD_T, s.t("which") - 0.3)
        cv.glow(s.start, P(430, 420), s.dur, 200, (230, 110, 110))

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"levels_story{n}")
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
    ov = OUT / f"levels_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"levels_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["levels"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "levels", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"l_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"l_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "levels", intro=True)
        f.replace(OUT / "final_levels.mp4")
        print("done ->", OUT / "final_levels.mp4")
