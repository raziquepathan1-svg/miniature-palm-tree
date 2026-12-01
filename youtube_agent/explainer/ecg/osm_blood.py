"""C6 BLOOD: composition, cells, bone marrow, clotting, blood types, anemia, donation.
Owner images art/blood/shot3-8 (shot3 tube re-proportioned to ~55% plasma / 45% red cells; grey right panels evened), whole human art/ear/shot1.

    python3 osm_blood.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "blood")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "blood"
LEV = HERE.parent / "art" / "levels"
H2 = HERE.parent / "art" / "heart2"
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
RBC, WBC, PLT, PLASMA, WARN, HEALTH, BONE = (190, 30, 40), (120, 70, 170), (115, 75, 45), (200, 160, 40), (200, 40, 40), (40, 140, 90), (150, 120, 80)
SHORT_TITLES = {1: "2 Million New Cells Every Second", 2: "More Than Half Your Blood Isn't Red"}
SHORT_Q = {1: "So what happens to the old ones?", 2: "So what is that yellow liquid?"}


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

    # ---------------- STORY
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("~5 LITERS of blood", 60, 220, 52, RBC, s.t("five") - 0.4)
    g.say("7-8% of body weight", 60, 320, 40, MAROON, s.t("seven") - 0.3)
    g.say("~2 MILLION new red cells", 60, 470, 42, RBC, s.t("million") - 0.6)
    g.say("EVERY SECOND", 60, 560, 46, GOLD_T, s.t("second") - 0.4)
    arm = P(575, 300, 1)
    cv.glow(s.start + 1.0, arm, s.dur, 60, (230, 80, 80))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, arm, 2.6, 1.8)

    # ---------------- PARTS (spun tube)
    s = sc["parts"]
    g.picture(shot(3), s.start - 0.4)
    g.say("spin it: LAYERS", LX, 110, 46, MAROON, s.t("spin") - 0.3)
    g.label("PLASMA ~55%", P(320, 300), 240, s.t("plasma") - 0.3, PLASMA, 46)
    g.say("water, nutrients, hormones,", LX, 320, 28, PLASMA, s.t("water") - 0.3)
    g.say("salts, proteins", LX, 370, 28, PLASMA, s.t("salts") - 0.3)
    g.label("RED BLOOD CELLS ~45%", P(320, 600), 490, s.t("bottom") - 0.3, RBC, 38)
    g.label("WHITE CELLS + PLATELETS", P(330, 482), 620, s.t("thin") - 0.3, WBC, 32)
    g.say("under 1%", LX, 690, 36, WBC, s.t("less") - 0.3)
    g.label("WHOLE BLOOD", P(550, 550), 800, s.start + 0.6, RBC, 38)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(320, 485), 2.2, 1.6)

    # ---------------- CELLS
    s = sc["cells"]
    g.picture(shot(4), s.start - 0.6)
    g.label("RED BLOOD CELL", P(140, 190), 140, s.t("red") - 0.3, RBC, 42)
    g.say("disc, NO nucleus", LX, 210, 32, RBC, s.t("dimple") - 0.3)
    g.say("HEMOGLOBIN carries O2", LX, 270, 32, RBC, s.t("hemoglobin") - 0.3)
    g.say("lives ~120 days", LX, 330, 32, RBC, s.t("hundred") - 0.3)
    g.say("old ones: SPLEEN + LIVER", LX, 390, 30, MAROON, s.t("spleen") - 0.3)
    g.label("NEUTROPHIL (lobed)", P(280, 260), 500, s.t("neutrophils") - 0.3, WBC, 36)
    g.label("LYMPHOCYTE", P(600, 500), 610, s.t("lymphocytes") - 0.3, WBC, 38)
    g.say("WHITE cells = DEFENSE", LX, 690, 32, WBC, s.t("fight") - 0.3)
    g.label("PLATELETS (fragments)", P(464, 450), 800, s.t("platelets") - 0.3, PLT, 34)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- MARROW
    s = sc["marrow"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("made in RED BONE MARROW", LX, 110, 38, RBC, s.t("marrow") - 0.3)
    g.label("SPONGY BONE", P(360, 172), 230, s.t("spongy") - 0.3, BONE, 40)
    g.label("children: fills the shaft", P(320, 432), 350, s.t("children") - 0.3, RBC, 32)
    g.say("adults: hip, breastbone, ribs,", LX, 450, 28, MAROON, s.t("adults") - 0.3)
    g.say("skull, spine, bone ENDS", LX, 510, 28, MAROON, s.t("skull") - 0.3)
    g.label("STEM CELLS mature", P(600, 292), 640, s.t("stem") - 0.3, WBC, 34)
    g.label("new cells -> BLOOD", P(680, 492), 760, s.t("slip") - 0.3, RBC, 36)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- CLOT
    s = sc["clot"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("a CUT: 3 steps", LX, 110, 46, MAROON, s.t("cut") - 0.3)
    g.label("1 vessel TIGHTENS", P(480, 512), 240, s.t("tightens") - 0.3, MAROON, 38)
    g.label("2 PLATELET PLUG", P(400, 392), 370, s.t("platelets") - 0.3, PLT, 40)
    g.label("3 FIBRIN mesh", P(620, 232), 500, s.t("fibrin") - 0.3, GOLD_T, 40)
    g.label("traps RED CELLS = CLOT", P(680, 312), 630, s.t("traps") - 0.3, RBC, 34)
    cv.glow(s.t("platelets"), P(400, 392), 3.0, 90, (240, 200, 170))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- BLOOD TYPES (text board over the cells)
    s = sc["types"]
    g.picture(shot(4), s.start - 0.8, 1.4)
    g.say("BLOOD TYPES", LX, 110, 50, MAROON, s.start + 0.4)
    g.say("A    B    AB    O", LX, 230, 56, RBC, s.t("giving") - 0.3)
    g.say("A or B markers, both, neither", LX, 320, 26, MAROON, s.t("markers") - 0.3)
    g.say("+ Rh factor: POS or NEG", LX, 420, 34, BLUE_T, s.t("rh") - 0.3)
    g.say("O NEG red cells:", LX, 540, 36, HEALTH, s.t("negative", 2) - 0.6)
    g.say("usually given to ANYONE", LX, 610, 32, HEALTH, s.t("anyone") - 0.4)
    g.say("in an emergency", LX, 660, 30, HEALTH, s.t("emergency") - 0.3)
    g.say("MATCH before transfusion", LX, 780, 34, WARN, s.t("matched") - 0.4)
    g.labels.append(kit[2]([(LX - 12, 226), (1150, 220), P(140, 190)], s.t("giving"), RBC, 4, 0.5, arrow=True))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- ANEMIA
    s = sc["anemia"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("ANEMIA", LX, 110, 56, WARN, s.t("anemia") - 0.3)
    g.label("NORMAL", P(242, 385), 240, s.start + 0.6, HEALTH, 42)
    g.label("too FEW red cells", P(662, 385), 360, s.t("few") - 0.3, WARN, 36)
    g.say("less OXYGEN delivered", LX, 450, 34, WARN, s.t("oxygen") - 0.3)
    g.say("tired, weak, breathless, PALE", LX, 550, 28, MAROON, s.t("tired") - 0.3)
    g.say("No.1 cause: low IRON", LX, 650, 38, GOLD_T, s.t("iron") - 0.4)
    g.say("symptoms? SEE A DOCTOR", LX, 760, 34, HEALTH, s.t("doctor") - 0.5)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- DONATE
    s = sc["donate"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("only from DONORS", LX, 110, 46, RBC, s.t("donors") - 0.3)
    g.label("needle in the ELBOW vein", P(510, 410), 240, s.start + 1.0, MAROON, 32)
    g.label("~0.5 LITER", P(690, 640), 360, s.t("half") - 0.3, RBC, 44)
    g.say("helps MORE than 1 patient", LX, 470, 32, HEALTH, s.t("patient") - 0.4)
    g.say("plasma back in ~1 DAY", LX, 590, 34, PLASMA, s.t("plasma") - 0.3)
    g.say("red cells in 4-6 WEEKS", LX, 680, 34, RBC, s.t("weeks") - 0.5)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot(4), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("PLASMA carries", LX, 200, 40, PLASMA, s.t("plasma") - 0.3)
    g.say("RED cells: oxygen", LX, 280, 40, RBC, s.t("red") - 0.3)
    g.say("WHITE cells defend", LX, 360, 40, WBC, s.t("white") - 0.3)
    g.say("PLATELETS clot", LX, 440, 40, PLT, s.t("platelets") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 560, 1900, 820, LILAC, tn - 0.3))
    g.say("next: RESPIRATORY", LX, 620, 40, PURPLE, tn)
    g.say("system: the AIRWAYS", LX, 700, 38, BLUE_T, s.t("airways") - 0.4)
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
        g.picture(shot(5), 0.0, 0.3)
        g.say("~2 MILLION", LX, 260, 60, RBC, s.t("million") - 0.4)
        g.say("new red cells / SECOND", LX, 360, 36, MAROON, s.t("second") - 0.4)
        cv.glow(s.start + 0.5, P(600, 292), s.dur, 120, (230, 90, 90))
        s = sc["turn"]
        g.say("live ~4 MONTHS", LX, 500, 46, GOLD_T, s.t("four") - 0.3)
        g.say("then WHAT?", LX, 660, 64, WARN, s.t("old") - 0.4)
    else:
        s = sc["case"]
        g.picture(shot(3), 0.0, 0.3)
        g.say("it SPLITS", LX, 260, 56, MAROON, s.t("splits") - 0.3)
        s = sc["twist"]
        g.say("over HALF", LX, 400, 56, PLASMA, s.t("half") - 0.3)
        g.say("is NOT red", LX, 490, 50, PLASMA, s.t("red") - 0.3)
        cv.glow(s.start, P(320, 300), s.dur + 3, 110, (240, 210, 110))
        s = sc["clue"]
        g.say("WHAT IS IT?", LX, 660, 60, GOLD_T, s.t("yellow") - 0.4)
        g.focus(s.start + s.dur, P(320, 300), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"blood_story{n}")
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
    ov = OUT / f"blood_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"blood_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["blood"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "blood", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"bl_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"bl_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "blood", intro=True)
        f.replace(OUT / "final_blood.mp4")
        print("done ->", OUT / "final_blood.mp4")
