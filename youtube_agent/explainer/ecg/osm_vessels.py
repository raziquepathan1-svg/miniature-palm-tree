"""C4 BLOOD VESSELS: arteries, veins, capillaries, artery wall, exchange, venous return, varicose veins, DVT.
Owner images art/vessels/shot3-8 (shot3 grey right panel whitened), whole-body vessels art/levels/shot5, whole human art/ear/shot1.

    python3 osm_vessels.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "vessels")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "vessels"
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
ART_C, VEIN_C, CAP_C, MUS_C, WARN, HEALTH = (200, 40, 45), (50, 80, 190), (140, 70, 170), (180, 60, 70), (200, 40, 40), (40, 140, 90)
SHORT_TITLES = {1: "How Blood Climbs Back From Your Feet", 2: "Where A Leg Clot Can Travel"}
SHORT_Q = {1: "So how does blood climb back up?", 2: "So where does it go?"}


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

    # ---------------- STORY: the whole network
    s = sc["story"]
    g.picture(shot(5, LEV), 0.0, 0.4)
    g.say("the heart = the PUMP", LX, 110, 44, MAROON, s.start + 0.6)
    g.say("vessels = the NETWORK", LX, 200, 44, PURPLE, s.t("delivery") - 0.3)
    g.say("THOUSANDS of km", LX, 300, 46, GOLD_T, s.t("thousands") - 0.4)
    g.label("ARTERIES", P(560, 640), 450, s.t("three") - 0.2, ART_C, 44)
    g.label("VEINS", P(455, 470), 560, s.t("three") + 0.3, VEIN_C, 44)
    g.say("+ CAPILLARIES", LX, 660, 44, CAP_C, s.t("three") + 0.8)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(560, 640), 2.4, 1.8)

    # ---------------- THREE TYPES
    s = sc["types"]
    g.picture(shot(3), s.start - 0.4)
    g.label("ARTERY: away from heart", P(130, 400), 140, s.t("arteries") - 0.3, ART_C, 32)
    g.say("THICK muscular wall", LX, 220, 34, ART_C, s.t("thick") - 0.3)
    g.say("HIGH pressure", LX, 290, 34, ART_C, s.t("high") - 0.3)
    g.label("VEIN: back to heart", P(470, 420), 400, s.t("veins") - 0.3, VEIN_C, 34)
    g.say("thinner wall, wider", LX, 470, 32, VEIN_C, s.t("thinner") - 0.3)
    g.label("VALVE", P(565, 360), 560, s.t("valves") - 0.3, VEIN_C, 42)
    g.label("CAPILLARY: 1 cell thick", P(842, 385), 680, s.t("capillaries") - 0.3, CAP_C, 32)
    g.label("red cells in SINGLE FILE", P(795, 388), 790, s.t("single") - 0.4, RED_T, 30)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(235, 380), 2.0, 1.6)

    # ---------------- ARTERY WALL
    s = sc["wall"]
    g.picture(shot(4), s.start - 0.6)
    g.say("ARTERY WALL: 3 layers", LX, 110, 42, MAROON, s.t("three") - 0.3)
    g.label("TUNICA INTIMA (lining)", P(230, 440), 230, s.t("intima") - 0.3, (190, 120, 110), 32)
    g.say("smooth = easy flow", LX, 300, 30, (190, 120, 110), s.t("smooth") - 0.3)
    g.label("TUNICA MEDIA (muscle)", P(500, 420), 400, s.t("media") - 0.3, MUS_C, 32)
    g.label("ELASTIC fibers", P(565, 330), 490, s.t("elastic") - 0.3, PURPLE, 34)
    g.say("tightens or relaxes", LX, 560, 30, MUS_C, s.t("tighten") - 0.3)
    g.label("TUNICA EXTERNA (outer)", P(760, 480), 660, s.t("externa") - 0.3, GOLD_T, 32)
    g.label("its OWN tiny vessels", P(745, 300), 770, s.t("own") - 0.4, ART_C, 32)
    g.clear(s.start + s.dur - 1.2)

    # ---------------- CAPILLARY EXCHANGE
    s = sc["capillaries"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("where the WORK happens", LX, 110, 40, CAP_C, s.t("work") - 0.3)
    g.label("ARTERIOLE", P(130, 330), 230, s.t("arterioles") - 0.3, ART_C, 42)
    g.label("CAPILLARY net", P(430, 430), 340, s.t("net") - 0.3, CAP_C, 40)
    g.label("body CELLS", P(470, 200), 450, s.t("cells") - 0.3, PURPLE, 40)
    g.say("O2 + nutrients OUT", LX, 560, 36, ART_C, s.t("oxygen") - 0.3)
    g.say("CO2 + wastes IN", LX, 640, 36, VEIN_C, s.t("carbon") - 0.3)
    g.label("VENULE -> vein", P(780, 400), 760, s.t("venules") - 0.3, VEIN_C, 38)
    cv.flow([P(x, y) for x, y in ((95, 300), (180, 370), (300, 400), (430, 430), (560, 420), (700, 400), (810, 410))], s.t("arteries") - 0.2, s.start + s.dur, 2.2, CAP_C, 9, 3)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- VENOUS RETURN
    s = sc["veins"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("LOW pressure: how up?", LX, 110, 40, VEIN_C, s.start + 0.6)
    g.label("leg MUSCLES squeeze", P(330, 360), 250, s.t("muscles") - 0.3, MUS_C, 36)
    g.labels.append(kit[2]([(LX - 12, 246), (1150, 330), P(625, 360)], s.t("muscles") - 0.2, MUS_C, 4, 0.5, arrow=True))
    g.label("blood pushed UP", P(480, 330), 380, s.t("upward") - 0.3, VEIN_C, 38)
    g.label("VALVE shut = no backflow", P(480, 240), 510, s.t("valves") - 0.3, PURPLE, 32)
    g.label("VALVE open", P(480, 460), 610, s.t("snap") - 0.3, PURPLE, 36)
    g.say("2/3 of your blood", LX, 740, 40, GOLD_T, s.t("thirds") - 0.4)
    g.say("is in your VEINS", LX, 820, 40, GOLD_T, s.t("veins", 2) - 0.3)
    cv.flow([P(480, y) for y in (680, 580, 480, 380, 280, 120)], s.t("pushing") - 0.3, s.start + s.dur, 2.0, VEIN_C, 10, 2)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- VARICOSE VEINS
    s = sc["varicose"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("VARICOSE VEINS", LX, 110, 46, VEIN_C, s.t("varicose") - 0.3)
    g.label("WEAK valve", P(700, 380), 240, s.t("weaken") - 0.3, PURPLE, 40)
    g.label("blood POOLS", P(700, 300), 350, s.t("pools") - 0.3, VEIN_C, 40)
    g.label("swollen, TWISTED veins", P(345, 340), 460, s.t("swollen") - 0.3, VEIN_C, 34)
    g.say("age, pregnancy, standing,", LX, 580, 30, MAROON, s.t("age") - 0.3)
    g.say("weight, family history", LX, 640, 30, MAROON, s.t("weight") - 0.3)
    g.say("WALK + raise your legs", LX, 760, 38, HEALTH, s.t("walking") - 0.3)
    g.clear(s.start + s.dur - 1.0)

    # ---------------- DVT
    s = sc["dvt"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("DEEP VEIN THROMBOSIS", LX, 110, 38, WARN, s.t("thrombosis") - 0.6)
    g.label("CLOT in a deep vein", P(540, 380), 230, s.t("clot") - 0.3, (140, 20, 40), 36)
    g.label("SWELLING, pain, warmth", P(440, 340), 350, s.t("swelling") - 0.3, WARN, 32)
    g.say("in ONE leg", LX, 420, 34, WARN, s.t("one") - 0.3)
    g.say("can travel to the LUNGS", LX, 530, 34, MAROON, s.t("travel") - 0.3)
    tp = s.t("sudden") - 0.4
    g.labels.append(g.panel(LX - 30, 600, 1900, 830, (250, 220, 220), tp - 0.3))
    g.say("sudden BREATHLESS / chest pain", LX, 650, 28, WARN, tp)
    g.say("= CALL EMERGENCY", LX, 740, 40, WARN, s.t("call") - 0.3)
    g.say("long trips: MOVE + drink water", LX, 900, 30, HEALTH, s.t("trips") - 0.3)
    cv.glow(s.t("clot"), P(540, 380), 4.0, 70, (200, 40, 60))
    g.clear(s.start + s.dur - 1.0)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot(3), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("ARTERIES carry away", LX, 210, 40, ART_C, s.t("arteries") - 0.3)
    g.say("VEINS bring back", LX, 290, 40, VEIN_C, s.t("veins") - 0.3)
    g.say("CAPILLARIES exchange", LX, 370, 40, CAP_C, s.t("capillaries") - 0.3)
    g.say("MUSCLES + VALVES = up", LX, 450, 40, MUS_C, s.t("muscles") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 560, 1900, 820, LILAC, tn - 0.3))
    g.say("next: BLOOD PRESSURE", LX, 620, 40, PURPLE, tn)
    g.say("the SILENT killer", LX, 700, 40, WARN, s.t("silent") - 0.4)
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
        g.picture(shot(5, LEV), 0.0, 0.3)
        g.say("2/3 of your blood", LX, 260, 48, GOLD_T, s.t("thirds") - 0.4)
        g.say("is in your VEINS", LX, 360, 46, VEIN_C, s.t("veins") - 0.4)
        s = sc["turn"]
        g.say("LOW pressure", LX, 500, 46, VEIN_C, s.t("low") - 0.3)
        g.say("how does it CLIMB?", LX, 660, 52, GOLD_T, s.t("climb") - 0.4)
        g.focus(s.start + s.dur, P(455, 600), 1.6, s.dur)
    else:
        s = sc["case"]
        g.picture(shot(8), 0.0, 0.3)
        g.say("a CLOT in your leg", LX, 260, 48, WARN, s.t("clot") - 0.4)
        g.say("may barely HURT", LX, 360, 42, MAROON, s.t("barely") - 0.3)
        cv.glow(s.t("clot"), P(540, 380), 4.0, 70, (200, 40, 60))
        s = sc["twist"]
        g.say("it can BREAK OFF", LX, 520, 52, WARN, s.t("break") - 0.3)
        s = sc["clue"]
        g.say("WHERE TO?", LX, 700, 70, GOLD_T, s.t("where") - 0.3)
        g.focus(s.start + s.dur, P(540, 380), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"vessels_story{n}")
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
    ov = OUT / f"vessels_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"vessels_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["vessels"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "vessels", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"v_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"v_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "vessels", intro=True)
        f.replace(OUT / "final_vessels.mp4")
        print("done ->", OUT / "final_vessels.mp4")
