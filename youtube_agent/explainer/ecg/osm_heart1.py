"""C1 THE HEART (anatomy): location, pericardium, outside + great vessels, coronary arteries, wall layers, chambers, valves.
Owner images art/heart1/shot3,4,5,7,8 (shot6 had only 3 valves -> not used; valves taught on the 4-chamber section),
outside view art/levels/shot4, whole human art/ear/shot1.

    python3 osm_heart1.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart1")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "heart1"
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
ART_C, VEIN_C, HEART_C, SAC_C, FAT_C, LUNG_C = (200, 45, 45), (60, 90, 190), (190, 60, 70), (150, 120, 80), (200, 150, 40), (210, 110, 130)
SHORT_TITLES = {1: "Why Your Heart Is Lopsided", 2: "Your Heart's Private Blood Supply"}
SHORT_Q = {1: "So why is the left side so strong?", 2: "So what if one gets blocked?"}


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

    # ---------------- STORY: whole body -> the chest
    s = sc["story"]
    g.picture(shot(1), 0.0, 0.4)
    g.say("size of your FIST", 60, 220, 52, HEART_C, s.t("fist") - 0.4)
    g.say("~100,000 beats a day", 60, 330, 46, MAROON, s.t("hundred") - 0.3)
    g.say("find it - open it - NAME it", 60, 480, 36, PURPLE, s.t("find") - 0.2)
    hp = P(680, 215, 1)
    cv.glow(s.start + 1.0, hp, s.dur, 60, (230, 100, 100))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, hp, 2.6, 1.8)

    # ---------------- LOCATION in the chest
    s = sc["location"]
    g.picture(shot(3), s.start - 0.4)
    g.say("WHERE: middle of the chest", LX, 110, 36, MAROON, s.t("middle") - 0.3)
    g.say("behind the BREASTBONE", LX, 190, 36, MAROON, s.t("breastbone") - 0.3)
    g.label("RIGHT LUNG", P(300, 400), 300, s.t("lungs") - 0.4, LUNG_C, 40)
    g.label("LEFT LUNG", P(625, 420), 400, s.t("lungs") - 0.1, LUNG_C, 40)
    g.label("HEART (2/3 to the left)", P(490, 420), 510, s.t("tilted") - 0.3, HEART_C, 36)
    g.label("APEX (points down-left)", P(560, 490), 630, s.t("apex") - 0.3, RED_T, 36)
    g.label("DIAPHRAGM", P(430, 545), 760, s.t("diaphragm") - 0.3, SAC_C, 42)
    g.drift(s, 1.0, 1.2)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(490, 400), 2.0, 1.6)

    # ---------------- PERICARDIUM
    s = sc["pericardium"]
    g.picture(shot(4), s.start - 0.6)
    g.label("PERICARDIUM (sac)", P(200, 420), 200, s.t("pericardium") - 0.3, SAC_C, 42)
    g.say("2 layers", LX, 290, 40, SAC_C, s.t("double") - 0.3)
    g.label("thin FLUID film = no rubbing", P(295, 300), 420, s.t("fluid") - 0.3, BLUE_T, 32)
    g.label("HEART", P(460, 430), 560, s.start + 0.6, HEART_C, 50)
    g.drift(s, 0.8, 0.8)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- OUTSIDE: the great vessels
    s = sc["outside"]
    g.picture(shot(4, LEV), s.start - 0.8, 1.4)
    g.say("the GREAT VESSELS", LX, 110, 44, MAROON, s.start + 0.4)
    g.label("AORTA (to the body)", P(440, 200), 240, s.t("aorta") - 0.3, ART_C, 38)
    g.label("PULMONARY TRUNK (to lungs)", P(560, 245), 370, s.t("pulmonary") - 0.3, PURPLE, 32)
    g.label("SUPERIOR VENA CAVA", P(320, 160), 500, s.t("superior") - 0.3, VEIN_C, 36)
    g.label("PULMONARY VEINS (from lungs)", P(605, 320), 630, s.t("veins") - 0.6, ART_C, 30)
    g.drift(s, 1.0, 1.2)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- CORONARY ARTERIES
    s = sc["coronary"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("its OWN blood supply", LX, 110, 42, MAROON, s.t("own") - 0.3)
    g.label("RIGHT CORONARY ARTERY", P(285, 480), 240, s.t("coronary") - 0.2, ART_C, 34)
    g.label("LEFT CORONARY branch", P(515, 470), 360, s.t("coronary") + 0.6, ART_C, 34)
    g.say("like a CROWN", LX, 450, 40, GOLD_T, s.t("crown") - 0.3)
    g.label("CARDIAC VEINS", P(540, 430), 560, s.t("cardiac") - 0.3, VEIN_C, 40)
    g.say("BLOCKED = no oxygen", LX, 690, 40, RED_T, s.t("blocked") - 0.3)
    g.say("= HEART ATTACK", LX, 780, 50, RED_T, s.t("attack") - 0.4)
    cv.flow([P(x, y) for x, y in ((440, 300), (400, 330), (340, 380), (300, 440), (280, 520), (300, 600))], s.t("branch") - 0.2, s.start + s.dur, 1.8, ART_C, 8, 2)
    cv.flow([P(x, y) for x, y in ((470, 300), (500, 360), (515, 440), (510, 530), (495, 620))], s.t("branch") - 0.2, s.start + s.dur, 1.8, ART_C, 8, 2)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(560, 520), 2.4, 1.6)

    # ---------------- WALL LAYERS
    s = sc["wall"]
    g.picture(shot(7), s.start - 0.6)
    g.say("the WALL: 3 layers", LX, 110, 44, MAROON, s.t("three") - 0.3)
    g.label("pericardial sac + FLUID", P(212, 420), 230, s.t("pericardial") - 0.3, SAC_C, 32)
    g.label("1 EPICARDIUM (outer)", P(285, 300), 350, s.t("epicardium") - 0.3, FAT_C, 36)
    g.label("coronary VESSEL", P(268, 380), 450, s.t("vessels") - 0.4, ART_C, 34)
    g.label("2 MYOCARDIUM (muscle)", P(430, 450), 570, s.t("myocardium") - 0.3, HEART_C, 36)
    g.label("3 ENDOCARDIUM (lining)", P(610, 420), 690, s.t("endocardium") - 0.3, PURPLE, 36)
    g.drift(s, 1.0, 1.2)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- CHAMBERS
    s = sc["chambers"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("4 CHAMBERS", LX, 110, 50, MAROON, s.t("four") - 0.3)
    g.label("RIGHT ATRIUM", P(310, 380), 220, s.t("atria") - 0.3, VEIN_C, 38)
    g.label("LEFT ATRIUM", P(555, 310), 310, s.t("atria") + 0.3, ART_C, 38)
    g.label("RIGHT VENTRICLE", P(400, 540), 420, s.t("ventricles") - 0.3, VEIN_C, 38)
    g.label("LEFT VENTRICLE", P(565, 500), 510, s.t("ventricles") + 0.3, ART_C, 38)
    g.label("SEPTUM", P(537, 590), 620, s.t("septum") - 0.3, MAROON, 44)
    g.label("THICKEST wall", P(665, 520), 740, s.t("thickest") - 0.4, RED_T, 40)
    g.say("pumps to the WHOLE body", LX, 830, 32, RED_T, s.t("whole") - 0.4)
    g.clear(s.start + s.dur - 1.2)

    # ---------------- VALVES (same picture, pushed in)
    s = sc["valves"]
    bd.camera(s.start, 930, 520, 1.12, 1.6)
    g.say("4 VALVES = one-way", LX, 110, 44, GREEN_T, s.t("four") - 0.3)
    g.label("TRICUSPID valve", P(355, 465), 230, s.t("tricuspid") - 0.3, VEIN_C, 38)
    g.label("MITRAL valve", P(560, 420), 340, s.t("mitral") - 0.3, ART_C, 40)
    g.label("CHORDAE TENDINEAE", P(585, 450), 450, s.t("chordae") - 0.3, PURPLE, 34)
    g.label("PAPILLARY MUSCLES", P(578, 575), 550, s.t("papillary") - 0.3, HEART_C, 34)
    g.label("PULMONARY TRUNK", P(560, 225), 660, s.t("pulmonary") - 0.3, VEIN_C, 36)
    g.label("AORTIC valve", P(442, 352), 760, s.t("aortic") - 0.3, ART_C, 40)
    bd.camera(s.start + s.dur - 1.4, 960, 540, 1.0, 1.2)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot(4, LEV), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("4 CHAMBERS", LX, 210, 46, HEART_C, s.t("four") - 0.3)
    g.say("4 VALVES", LX, 300, 46, GREEN_T, s.t("four", 2) - 0.3)
    g.say("3 WALL LAYERS", LX, 390, 46, PURPLE, s.t("three") - 0.3)
    g.say("in the PERICARDIUM", LX, 480, 40, SAC_C, s.t("pericardium") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 600, 1900, 880, LILAC, tn - 0.3))
    g.say("next: follow a DROP", LX, 660, 38, PURPLE, tn)
    g.say("of blood + the BEAT", LX, 740, 38, PURPLE, s.t("beat") - 0.4)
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
        g.picture(shot(3), 0.0, 0.3)
        g.say("size of your FIST", LX, 260, 50, HEART_C, s.t("fist") - 0.4)
        g.clear(s.start + s.dur - 0.3)
        g.focus(s.start + s.dur + 0.2, P(490, 420), 2.0, 1.0)
        s = sc["turn"]
        g.picture(shot(5), s.start - 0.3, 0.8)
        g.say("one side THICKER", LX, 260, 48, RED_T, s.t("thicker") - 0.4)
        g.say("WHY?", LX, 420, 80, GOLD_T, s.t("why") - 0.3)
        cv.glow(s.t("thicker"), P(665, 520), s.dur, 110, (230, 110, 110))
    else:
        s = sc["case"]
        g.picture(shot(8), 0.0, 0.3)
        g.say("its OWN blood supply", LX, 260, 44, MAROON, s.t("own") - 0.4)
        s = sc["twist"]
        g.say("like a CROWN", LX, 380, 52, GOLD_T, s.t("crown") - 0.4)
        cv.flow([P(x, y) for x, y in ((440, 300), (400, 330), (340, 380), (300, 440), (280, 520), (300, 600))], s.start, s.start + s.dur + 4, 1.8, ART_C, 8, 2)
        cv.flow([P(x, y) for x, y in ((470, 300), (500, 360), (515, 440), (510, 530), (495, 620))], s.start, s.start + s.dur + 4, 1.8, ART_C, 8, 2)
        s = sc["clue"]
        g.say("BLOCKED?", LX, 560, 70, RED_T, s.t("blocked") - 0.4)
        cv.glow(s.start, P(515, 470), s.dur, 100, (240, 80, 80))

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"heart1_story{n}")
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
    ov = OUT / f"heart1_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"heart1_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["heart1"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "heart1", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"h_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"h_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "heart1", intro=True)
        f.replace(OUT / "final_heart1.mp4")
        print("done ->", OUT / "final_heart1.mp4")
