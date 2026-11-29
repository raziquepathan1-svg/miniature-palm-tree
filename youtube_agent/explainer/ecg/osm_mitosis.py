"""F4 HOW CELLS DIVIDE (mitosis): interphase, prophase, metaphase, anaphase, telophase, cytokinesis - smooth single-page cinematic build.
Owner images art/mitosis/shot3-8 (shot6 = owner's anaphase rotated 90 deg so the chromatids move away from the metaphase row),
whole human art/ear/shot1, cell + nucleus art/cell/shot3-4, recap grid art/mitosis/recap.jpg.

    python3 osm_mitosis.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "mitosis")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "mitosis"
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
CHR, SPN, NUC, POLE, MEM, DNA_C = (150, 80, 170), (60, 150, 90), (150, 110, 220), (70, 120, 70), (70, 150, 160), (90, 120, 200)
SHORT_TITLES = {1: "Millions Of New Cells Every Second", 2: "Why A Cell Lines Up Its Chromosomes"}
SHORT_Q = {1: "So how does one cell become two?", 2: "So what happens once they are all attached?"}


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
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY: the whole body -> dive into the skin of the arm
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("MILLIONS of new cells", 60, 220, 52, GREEN_T, s.t("millions") - 0.4)
    g.say("every SECOND", 60, 320, 52, MAROON, s.t("second") - 0.4)
    g.say("blood  -  skin  -  gut lining", 60, 440, 36, PURPLE, s.t("replace") - 0.2)
    g.say("1 cell  ->  2 cells", 60, 600, 54, GOLD_T, s.t("splitting") - 0.6)
    arm = P(575, 300, 1)
    cv.glow(s.t("skin") - 0.3, arm, 3.0, 60, (230, 120, 120))
    g.clear(s.start + s.dur - 2.2)
    g.focus(s.start + s.dur, arm, 2.6, 2.2)

    # ---------------- ZOOM: one cell -> its nucleus (DNA)
    s = sc["zoom"]
    g.picture(shot(3, CELL), s.start - 0.6)
    g.say("ONE cell", LX, 150, 56, MAROON, s.t("one") - 0.3)
    g.label("NUCLEUS", P(450, 345), 300, s.t("nucleus") - 0.4, NUC, 50)
    tz = s.t("before") - 0.2
    g.clear(tz)
    g.focus(tz + 2.0, P(450, 345), 1.8, 2.0)
    g.picture(shot(4, CELL), tz + 1.4)
    g.label("DNA (instructions)", P(300, 250), 330, s.t("dna", 2) - 0.2, DNA_C, 42)
    g.say("must be COPIED first", LX, 480, 42, RED_T, s.t("copied") - 0.4)
    g.say("a FULL SET for each cell", LX, 590, 38, GREEN_T, s.t("full") - 0.4)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- INTERPHASE
    s = sc["interphase"]
    g.picture(shot(3), s.start - 0.6)
    g.say("INTERPHASE = getting ready", LX, 110, 40, MAROON, s.t("interphase") - 0.3)
    g.label("cell GROWS", P(740, 470), 230, s.t("grows") - 0.3, MEM, 44)
    g.label("NUCLEUS", P(600, 300), 350, s.t("nucleus") - 0.3, NUC, 46)
    g.label("DNA copied (loose threads)", P(450, 340), 470, s.t("copies") - 0.3, DNA_C, 32)
    g.label("NUCLEOLUS", P(520, 375), 590, s.t("threads") + 0.2, NUC, 40)
    g.label("CENTROSOMES (copied)", P(520, 170), 720, s.t("centrosomes") - 0.3, POLE, 36)
    g.labels.append(kit[2]([(LX - 12, 716), (1100, 700), P(672, 330)], s.t("centrosomes") - 0.1, POLE, 4, 0.5, arrow=True))
    g.say("they build the PULLING machine", LX, 850, 30, GREEN_T, s.t("machinery") - 0.5)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- PROPHASE (same framing: the drawing morphs phase to phase)
    s = sc["prophase"]
    g.picture(shot(4), s.start - 0.8, 1.4)
    g.say("1  PROPHASE", LX, 110, 52, CHR, s.t("prophase") - 0.3)
    g.label("CHROMOSOMES (coiled DNA)", P(525, 400), 240, s.t("chromosomes") - 0.4, CHR, 32)
    g.label("2 SISTER CHROMATIDS", P(540, 345), 370, s.t("sister") - 0.3, PURPLE, 36)
    g.say("joined in the MIDDLE", LX, 450, 32, PURPLE, s.t("joined") - 0.3)
    g.label("NUCLEAR ENVELOPE breaks", P(605, 470), 580, s.t("envelope") - 0.3, NUC, 32)
    g.label("SPINDLE FIBERS", P(300, 380), 710, s.t("spindle") - 0.3, SPN, 42)
    g.label("CENTROSOME", P(220, 400), 840, s.t("centrosomes") - 0.2, POLE, 42)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- METAPHASE
    s = sc["metaphase"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("2  METAPHASE", LX, 110, 52, BLUE_T, s.t("metaphase") - 0.3)
    g.label("fibers ATTACH to the middle", P(480, 350), 240, s.t("attach") - 0.3, SPN, 30)
    g.label("ONE ROW in the center", P(480, 260), 370, s.t("single") - 0.3, CHR, 38)
    g.label("POLE", P(225, 400), 500, s.t("across") - 0.2, POLE, 44)
    g.labels.append(kit[2]([(LX - 12, 496), (1150, 470), P(675, 390)], s.t("across"), POLE, 4, 0.5, arrow=True))
    g.say("CHECKPOINT:", LX, 650, 46, RED_T, s.t("checks") - 0.3)
    g.say("all attached? then go on", LX, 740, 34, RED_T, s.t("attached") - 0.6)
    cv.glow(s.t("single") - 0.1, P(480, 400), 3.0, 150, (200, 160, 230))
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- ANAPHASE
    s = sc["anaphase"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("3  ANAPHASE", LX, 110, 52, RED_T, s.t("anaphase") - 0.3)
    g.label("chromatids PULLED APART", P(375, 440), 240, s.t("pulled") - 0.4, CHR, 32)
    g.labels.append(kit[2]([(LX - 12, 236), (1150, 260), P(530, 440)], s.t("pulled") - 0.3, CHR, 4, 0.5, arrow=True))
    g.label("fibers SHORTEN", P(450, 350), 380, s.t("shorten") - 0.3, SPN, 40)
    g.say("one copy to EACH END", LX, 500, 38, MAROON, s.t("each") - 0.4)
    g.say("46 chromosomes", LX, 650, 50, GREEN_T, s.t("forty") - 0.4)
    g.say("on EACH side (human)", LX, 740, 36, GREEN_T, s.t("human") - 0.4)
    cv.flow([P(x, 445) for x in (440, 400, 360, 320, 260)], s.t("drag") - 0.3, s.start + s.dur, 1.6, CHR, 9, 2)
    cv.flow([P(x, 445) for x in (460, 500, 540, 590, 640)], s.t("drag") - 0.3, s.start + s.dur, 1.6, CHR, 9, 2)
    g.drift(s, 1.2, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- TELOPHASE
    s = sc["telophase"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("4  TELOPHASE", LX, 110, 52, GREEN_T, s.t("telophase") - 0.3)
    g.label("NEW NUCLEAR ENVELOPE", P(225, 380), 250, s.t("envelope") - 0.3, NUC, 32)
    g.labels.append(kit[2]([(LX - 12, 246), (1150, 280), P(648, 380)], s.t("envelope") - 0.2, NUC, 4, 0.5, arrow=True))
    g.label("chromosomes LOOSEN", P(330, 380), 400, s.t("loosen") - 0.3, CHR, 38)
    g.say("2 NUCLEI in 1 cell", LX, 560, 46, MAROON, s.t("two") - 0.3)
    g.drift(s, 1.0, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- CYTOKINESIS
    s = sc["cytokinesis"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("5  CYTOKINESIS", LX, 110, 50, GOLD_T, s.t("cytokinesis") - 0.3)
    g.label("membrane PINCHES in", P(445, 112), 250, s.t("pinches") - 0.3, MEM, 38)
    g.say("like a belt tightening", LX, 340, 32, MEM, s.t("belt") - 0.3)
    g.label("DAUGHTER CELL 1", P(300, 395), 500, s.t("daughter") - 0.6, GREEN_T, 40)
    g.label("DAUGHTER CELL 2", P(570, 400), 610, s.t("daughter") - 0.2, GREEN_T, 40)
    g.say("SAME DNA in both", LX, 760, 42, DNA_C, s.t("same") - 0.3)
    cv.flow([P(445 + (y - 110) * 0.1, y) for y in (110, 200, 300, 400, 500, 600, 690)], s.t("pinches") - 0.2, s.start + s.dur, 2.0, (200, 140, 60), 9, 2)
    g.drift(s, 1.0, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- WHY IT MATTERS: growth, healing - and cancer + prevention
    s = sc["health"]
    g.picture(shot(8), s.start - 0.3, 0.3)
    g.say("mitosis = GROWTH", LX, 110, 44, GREEN_T, s.t("grows") - 0.3)
    g.say("+ HEALING + REPLACING", LX, 200, 36, GREEN_T, s.t("heals") - 0.3)
    g.say("controls BREAK DOWN?", LX, 340, 40, RED_T, s.t("controls") - 0.3)
    g.say("= CANCER", LX, 440, 60, RED_T, s.t("cancer") - 0.3)
    cv.glow(s.t("keep") - 0.2, P(450, 400), 5.0, 230, (230, 70, 70))
    tp = s.t("smoking") - 0.6
    g.labels.append(g.panel(LX - 30, 540, 1900, 960, LILAC, tp - 0.3))
    g.say("LOWER THE RISK:", LX, 590, 38, PURPLE, tp)
    g.say("- no smoking", LX, 670, 36, MAROON, s.t("smoking") - 0.2)
    g.say("- sun protection", LX, 750, 36, MAROON, s.t("sun") - 0.3)
    g.say("- vaccines + screenings", LX, 830, 34, MAROON, s.t("vaccines") - 0.3)
    g.drift(s, 1.0, 1.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP: the whole sequence on one board
    s = sc["recap"]
    g.picture(shot("recap"), s.start - 0.6)
    g.say("remember the ORDER:", LX, 150, 44, MAROON, s.start + 0.3)
    g.say("P - M - A - T", LX, 280, 70, PURPLE, s.t("prophase") - 0.2)
    g.say("+ cytokinesis", LX, 380, 44, GOLD_T, s.t("cytokinesis") - 0.3)
    tn = s.t("next") - 1.0
    g.labels.append(g.panel(LX - 30, 640, 1900, 880, LILAC, tn - 0.3))
    g.say("next: cells team up", LX, 700, 38, PURPLE, tn)
    g.say("to build TISSUES", LX, 770, 44, PURPLE, tn + 0.5)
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
        g.say("MILLIONS of new cells", 60, 260, 52, GREEN_T, s.t("millions") - 0.4)
        g.say("every SECOND", 60, 380, 52, MAROON, s.t("second") - 0.4)
        g.clear(s.start + s.dur - 0.4)
        g.focus(s.start + s.dur, P(575, 300, 1), 2.4, 1.2)
        s = sc["turn"]
        g.picture(shot(8), s.start - 0.4, 0.8)
        g.say("1 cell -> 2 copies", LX, 260, 46, GOLD_T, s.t("splitting") - 0.4)
        g.say("?", LX + 200, 650, 200, PURPLE, s.t("how") - 0.4)
        cv.glow(s.start + 0.3, P(445, 380), s.dur, 150, (230, 190, 90))
    else:
        s = sc["case"]
        g.picture(shot(5), 0.0, 0.3)
        g.say("ALL chromosomes", LX, 240, 46, CHR, s.t("chromosomes") - 0.4)
        g.say("in ONE perfect row", LX, 340, 42, BLUE_T, s.t("row") - 0.5)
        cv.glow(s.t("row") - 0.2, P(480, 400), 3.0, 150, (200, 160, 230))
        s = sc["twist"]
        g.say("1 not attached = STOP", LX, 500, 36, RED_T, s.t("attached") - 0.3)
        s = sc["clue"]
        g.say("what happens", LX, 660, 48, GOLD_T, s.t("what") - 0.3)
        g.say("NEXT?", LX, 760, 60, GOLD_T, s.t("attached") - 0.4)
        g.focus(s.start + s.dur, P(480, 400), 1.25, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"mitosis_story{n}")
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
    ov = OUT / f"mitosis_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"mitosis_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["mitosis"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "mitosis", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"m_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"m_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "mitosis", intro=True)
        f.replace(OUT / "final_mitosis.mp4")
        print("done ->", OUT / "final_mitosis.mp4")
