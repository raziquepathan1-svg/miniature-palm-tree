"""C5 BLOOD PRESSURE: what it is, systolic/diastolic, measuring, AHA levels, control (baroreceptors, kidneys), damage, emergency, prevention.
Owner images art/bpress/shot3-8 (shot8 grey right panel whitened), whole human art/ear/shot1.

    python3 osm_bpress.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "bpress")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "bpress"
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
SYS_C, DIA_C, WARN, HEALTH, KID, ORANGE = (200, 40, 80), (60, 90, 190), (200, 40, 40), (40, 140, 90), (150, 70, 60), (215, 120, 20)
SHORT_TITLES = {1: "Half Don't Know They Have It", 2: "What 120 Over 80 Really Means"}
SHORT_Q = {1: "So how can you find out?", 2: "So what does each number tell you?"}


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
    g.say("~1.3 BILLION adults", 60, 220, 50, SYS_C, s.t("billion") - 0.5)
    g.say("NEARLY HALF don't know", 60, 320, 42, MAROON, s.t("nearly") - 0.3)
    g.say("usually NO symptoms", 60, 470, 44, WARN, s.t("symptoms") - 0.5)
    g.say("what do the 2 NUMBERS mean?", 60, 600, 36, PURPLE, s.t("numbers") - 0.6)
    hp = P(680, 215, 1)
    cv.glow(s.start + 1.0, hp, s.dur, 60, (230, 100, 140))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, hp, 2.6, 1.8)

    # ---------------- WHAT IT IS
    s = sc["pressure"]
    g.picture(shot(3), s.start - 0.4)
    g.say("BLOOD PRESSURE =", LX, 110, 46, SYS_C, s.start + 0.4)
    g.say("blood PUSHING on the walls", LX, 200, 34, SYS_C, s.t("force") - 0.3)
    g.label("ARTERY WALL", P(470, 470), 330, s.t("walls") - 0.3, MAROON, 42)
    g.label("wall STRETCHES", P(540, 300), 450, s.t("stretches") - 0.3, SYS_C, 40)
    g.say("then SPRINGS back", LX, 560, 40, DIA_C, s.t("springs") - 0.3)
    for k in range(5):
        cv.glow(s.t("beats") + 1.0 * k, P(540, 330), 0.6, 110, (240, 110, 150))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- TWO NUMBERS
    s = sc["numbers"]
    g.picture(shot(4), s.start - 0.8, 1.4)
    g.say("2 NUMBERS", LX, 110, 50, MAROON, s.t("two") - 0.3)
    g.label("SQUEEZE = SYSTOLIC (top)", P(370, 470), 250, s.t("systolic") - 0.3, SYS_C, 30)
    g.label("blood pushed OUT", P(500, 190), 360, s.t("pushes") - 0.3, SYS_C, 34)
    g.label("RELAX = DIASTOLIC (bottom)", P(800, 500), 490, s.t("diastolic") - 0.3, DIA_C, 28)
    g.say("in mmHg", LX, 610, 40, PURPLE, s.t("millimeters") - 0.3)
    tp = s.t("measured") - 0.4
    g.labels.append(g.panel(LX - 30, 680, 1900, 920, LILAC, tp - 0.3))
    g.say("120", LX + 40, 760, 64, SYS_C, tp)
    g.say("/ 80", LX + 200, 760, 64, DIA_C, tp + 0.3)
    g.say("top / bottom", LX + 40, 860, 30, PURPLE, tp + 0.5)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- MEASURE
    s = sc["measure"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("MEASURE it right", LX, 110, 46, HEALTH, s.start + 0.4)
    g.say("sit quietly 5 MINUTES", LX, 200, 34, HEALTH, s.t("five") - 0.4)
    g.label("BACK supported", P(640, 330), 300, s.t("back") - 0.3, MAROON, 36)
    g.label("FEET flat", P(310, 690), 400, s.t("feet") - 0.3, MAROON, 38)
    g.label("arm at HEART level", P(300, 330), 500, s.t("arm") - 0.3, MAROON, 36)
    g.label("CUFF on bare upper arm", P(445, 300), 600, s.t("cuff") - 0.3, PURPLE, 32)
    g.say("no talking", LX, 700, 34, MAROON, s.t("talk") - 0.4)
    g.say("no caffeine, exercise, smoking", LX, 790, 28, WARN, s.t("caffeine") - 0.3)
    g.say("30 min before", LX, 850, 30, WARN, s.t("thirty") - 0.3)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- LEVELS (same picture, table on the right)
    s = sc["levels"]
    g.say("ADULT LEVELS (AHA)", LX, 110, 40, MAROON, s.start + 0.3)
    rows = (("normal", "NORMAL", "below 120 / 80", HEALTH), ("elevated", "ELEVATED", "120-129 / below 80", GOLD_T),
            ("starts", "HIGH: STAGE 1", "130-139 or 80-89", ORANGE), ("two", "HIGH: STAGE 2", "140 / 90 or higher", WARN))
    for k, (w, name, val, col) in enumerate(rows):
        t = s.t(w) - 0.4
        g.say(name, LX, 220 + 170 * k, 40, col, t)
        g.say(val, LX, 290 + 170 * k, 34, col, t + 0.3)
    cv.glow(s.start + 0.5, P(445, 300), s.dur - 1, 70, (180, 120, 220))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- CONTROL
    s = sc["control"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("your body ADJUSTS it", LX, 110, 42, MAROON, s.t("adjusts") - 0.3)
    g.say("SENSORS in big arteries -> brain", LX, 200, 28, SYS_C, s.t("sensors") - 0.3)
    g.say("heart faster / slower", LX, 260, 30, SYS_C, s.t("speed") - 0.3)
    g.say("vessels tighten / relax", LX, 320, 30, SYS_C, s.t("tighten") - 0.3)
    g.label("AORTA", P(520, 470), 400, s.t("tighten") + 0.6, SYS_C, 40)
    g.label("KIDNEYS: salt + water", P(290, 410), 500, s.t("kidneys") - 0.3, KID, 34)
    g.labels.append(kit[2]([(LX - 12, 496), (1100, 430), P(660, 400)], s.t("kidneys") - 0.2, KID, 4, 0.5, arrow=True))
    g.label("ADRENAL glands (hormones)", P(615, 220), 610, s.t("adrenal") - 0.3, GOLD_T, 30)
    g.labels.append(kit[2]([(LX - 12, 606), (1100, 450), P(330, 220)], s.t("adrenal") - 0.2, GOLD_T, 4, 0.5, arrow=True))
    g.label("VENA CAVA", P(445, 560), 730, s.t("blood") - 0.3, DIA_C, 36)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- DAMAGE + emergency
    s = sc["damage"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("HIGH for YEARS", LX, 110, 44, WARN, s.t("years") - 0.4)
    g.label("BRAIN: stroke", P(420, 120), 210, s.t("stroke") - 0.3, WARN, 38)
    g.label("HEART: attack, failure", P(490, 440), 300, s.t("heart") - 0.3, WARN, 34)
    g.label("KIDNEYS: disease", P(560, 560), 390, s.t("kidney") - 0.3, WARN, 36)
    g.label("EYES: vision loss", P(548, 155), 480, s.t("vision") - 0.3, WARN, 36)
    g.say("= the SILENT KILLER", LX, 580, 42, MAROON, s.t("silent") - 0.3)
    tp = s.t("reading") - 0.4
    g.labels.append(g.panel(LX - 30, 650, 1900, 1010, (250, 220, 220), tp - 0.3))
    g.say("above 180 / 120 = DANGER", LX, 700, 32, WARN, tp)
    g.say("+ chest pain, breathless, numb,", LX, 780, 26, WARN, s.t("chest") - 0.3)
    g.say("weak, vision, speech", LX, 830, 26, WARN, s.t("weakness") - 0.3)
    g.say("= CALL EMERGENCY", LX, 920, 40, WARN, s.t("call") - 0.3)
    for pt in ((420, 120), (490, 440), (410, 560), (560, 560), (548, 155)):
        cv.glow(s.t("damages"), P(*pt), 5.0, 60, (240, 80, 80))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- PREVENT
    s = sc["prevent"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("LOWER your risk", LX, 110, 46, HEALTH, s.t("lower") - 0.3)
    g.label("LESS SALT, more veg + fruit", P(150, 240), 230, s.t("salt") - 0.3, HEALTH, 28)
    g.label("ACTIVE: 150 min a week", P(720, 250), 340, s.t("active") - 0.3, BLUE_T, 32)
    g.label("LIMIT alcohol", P(380, 560), 450, s.t("alcohol") - 0.3, WARN, 38)
    g.label("SLEEP 7-9 hours", P(690, 560), 560, s.t("sleep") - 0.3, PURPLE, 38)
    g.say("healthy weight, NO smoking", LX, 670, 30, MAROON, s.t("weight") - 0.3)
    g.say("CHECK it regularly", LX, 760, 40, HEALTH, s.t("check") - 0.3)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot(4), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("TOP = squeeze", LX, 210, 42, SYS_C, s.t("top") - 0.3)
    g.say("BOTTOM = rest", LX, 290, 42, DIA_C, s.t("bottom") - 0.3)
    g.say("normal: below 120/80", LX, 370, 40, HEALTH, s.t("normal") - 0.3)
    g.say("no symptoms: MEASURE", LX, 450, 40, WARN, s.t("measure") - 0.4)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 560, 1900, 780, LILAC, tn - 0.3))
    g.say("next: the BLOOD itself", LX, 640, 40, PURPLE, tn)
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
        g.say("NEARLY HALF", LX, 260, 56, WARN, s.t("nearly") - 0.3)
        g.say("don't KNOW", LX, 360, 46, MAROON, s.t("know") - 0.3)
        s = sc["turn"]
        g.say("NO pain", LX, 500, 50, WARN, s.t("pain") - 0.3)
        g.say("NO warning", LX, 590, 50, WARN, s.t("warning") - 0.3)
        g.say("HOW to find out?", LX, 740, 48, GOLD_T, s.t("find") - 0.4)
        for pt in ((420, 120), (490, 440), (410, 560), (560, 560)):
            cv.glow(s.start, P(*pt), s.dur, 60, (240, 80, 80))
    else:
        s = sc["case"]
        g.picture(shot(5), 0.0, 0.3)
        g.say("120", LX, 280, 90, SYS_C, s.t("twenty") - 0.4)
        g.say("/ 80", LX + 250, 280, 90, DIA_C, s.t("eighty") - 0.3)
        s = sc["twist"]
        g.say("what do they MEAN?", LX, 480, 46, MAROON, s.t("mean") - 0.3)
        s = sc["clue"]
        g.say("TOP?  BOTTOM?", LX, 640, 56, GOLD_T, s.t("each") - 0.3)
        g.focus(s.start + s.dur, P(445, 300), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"bpress_story{n}")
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
    ov = OUT / f"bpress_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"bpress_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["bpress"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "bpress", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"b_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"b_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "bpress", intro=True)
        f.replace(OUT / "final_bpress.mp4")
        print("done ->", OUT / "final_bpress.mp4")
