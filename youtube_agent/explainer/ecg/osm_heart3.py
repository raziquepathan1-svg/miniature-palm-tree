"""C3 HEART DISEASES + PREVENTION: atherosclerosis, heart attack + warning signs, heart failure, arrhythmia, valve disease, prevention.
Owner images art/heart3/shot3-8 (grey right panel whitened), coronaries art/heart1/shot8, conduction art/heart2/shot5, whole human art/ear/shot1.

    python3 osm_heart3.py [stills] | short 1|2 [stills]
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart3")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "heart3"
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
WARN, PLAQ, CLOT, HEALTH, ELEC = (200, 40, 40), (200, 150, 30), (140, 20, 40), (40, 140, 90), (215, 160, 0)
SHORT_TITLES = {1: "Heart Attack Signs Beyond Chest Pain", 2: "When Plaque In Your Artery Cracks"}
SHORT_Q = {1: "So what are the other warning signs?", 2: "So what happens next?"}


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
    g.say("No. 1 cause of DEATH", 60, 220, 50, WARN, s.t("leading") - 0.4)
    g.say("in the world", 60, 320, 42, MAROON, s.t("world") - 0.3)
    g.say("MOST can be PREVENTED", 60, 470, 46, HEALTH, s.t("prevented") - 0.5)
    hp = P(680, 215, 1)
    cv.glow(s.start + 1.0, hp, s.dur, 60, (230, 100, 100))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, hp, 2.6, 1.8)

    # ---------------- PLAQUE
    s = sc["plaque"]
    g.picture(shot(3), s.start - 0.4)
    g.say("ATHEROSCLEROSIS", LX, 110, 46, PLAQ, s.t("atherosclerosis") - 0.3)
    g.label("HEALTHY artery", P(215, 380), 240, s.start + 0.6, HEALTH, 40)
    g.label("PLAQUE (fat, cholesterol)", P(430, 330), 370, s.t("plaque") - 0.3, PLAQ, 32)
    g.label("NARROWED channel", P(475, 420), 490, s.t("narrows") - 0.3, MAROON, 38)
    g.label("plaque CRACKS", P(700, 380), 610, s.t("cracks") - 0.3, PLAQ, 40)
    g.label("BLOOD CLOT = blocked", P(745, 310), 730, s.t("clot") - 0.3, CLOT, 38)
    cv.glow(s.t("clot"), P(745, 310), 3.0, 70, (230, 60, 60))
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(745, 320), 2.2, 1.6)

    # ---------------- HEART ATTACK
    s = sc["attack"]
    g.picture(shot(4), s.start - 0.6)
    g.label("BLOCKED coronary artery", P(603, 497), 230, s.t("coronary") - 0.3, CLOT, 34)
    g.label("muscle STARVED of oxygen", P(625, 610), 360, s.t("starved") - 0.3, PURPLE, 32)
    g.say("= HEART ATTACK", LX, 490, 52, WARN, s.t("heart") - 0.2)
    g.label("healthy muscle", P(430, 450), 620, s.t("faster") - 0.3, HEALTH, 38)
    g.say("FAST care saves muscle", LX, 730, 38, HEALTH, s.t("saved") - 0.6)
    cv.glow(s.t("starts"), P(625, 610), 4.0, 120, (150, 110, 170))
    g.drift(s, 1.0, 1.0)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- WARNING SIGNS
    s = sc["signs"]
    g.picture(shot(7), s.start - 0.8, 1.4)
    g.say("WARNING SIGNS", LX, 110, 48, WARN, s.t("warning") - 0.3)
    g.label("CHEST pain / pressure", P(470, 380), 230, s.t("chest") - 0.3, WARN, 36)
    g.say("more than a few minutes", LX, 300, 30, WARN, s.t("lasts") - 0.3)
    g.label("one or both ARMS", P(600, 560), 400, s.t("arms") - 0.3, RED_T, 38)
    g.label("NECK / JAW", P(470, 190), 490, s.t("jaw") - 0.6, RED_T, 38)
    g.say("+ back, stomach", LX, 570, 32, RED_T, s.t("stomach") - 0.3)
    g.say("short of BREATH, cold sweat,", LX, 660, 30, MAROON, s.t("shortness") - 0.3)
    g.say("nausea, lightheaded", LX, 720, 30, MAROON, s.t("nausea") - 0.3)
    tp = s.t("call") - 0.5
    g.labels.append(g.panel(LX - 30, 790, 1900, 1010, (250, 220, 220), tp - 0.3))
    g.say("CALL your EMERGENCY number", LX, 840, 32, WARN, tp)
    g.say("do NOT drive yourself", LX, 930, 34, WARN, s.t("drive") - 0.4)
    cv.glow(s.t("chest"), P(470, 380), 6.0, 110, (240, 90, 90))
    g.clear(s.start + s.dur - 0.9)

    # ---------------- HEART FAILURE
    s = sc["failure"]
    g.picture(shot(5), s.start - 0.8, 1.4)
    g.say("HEART FAILURE", LX, 110, 48, MAROON, s.t("failure") - 0.3)
    g.say("= NOT stopped", LX, 200, 40, MAROON, s.t("stopped") - 0.3)
    g.label("NORMAL heart", P(290, 430), 320, s.t("pump") - 0.4, HEALTH, 38)
    g.label("STRETCHED thin walls", P(880, 480), 430, s.t("walls") - 0.3, WARN, 34)
    g.label("WIDENED chambers", P(760, 470), 540, s.t("chambers") - 0.3, WARN, 36)
    g.say("breathless, TIRED,", LX, 670, 36, PURPLE, s.t("shortness") - 0.3)
    g.say("SWOLLEN legs + feet", LX, 750, 36, PURPLE, s.t("swelling") - 0.3)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- ARRHYTHMIA
    s = sc["rhythm"]
    g.picture(shot(5, H2), s.start - 0.8, 1.4)
    g.say("ARRHYTHMIA", LX, 110, 48, ELEC, s.t("arrhythmias") - 0.3)
    g.say("too FAST, too SLOW, IRREGULAR", LX, 200, 30, ELEC, s.t("fast") - 0.3)
    g.label("ATRIA quiver (AFib)", P(330, 380), 340, s.t("atrial") - 0.3, PURPLE, 38)
    g.say("raises STROKE risk", LX, 460, 40, WARN, s.t("stroke") - 0.4)
    for k in range(10):
        cv.glow(s.t("quiver") + 0.35 * k, P(330 + (k % 3) * 25, 370 + (k % 2) * 30), 0.5, 40, (255, 230, 90))
    g.clear(s.start + s.dur - 0.9)

    # ---------------- VALVE DISEASE
    s = sc["valve"]
    g.picture(shot(6), s.start - 0.8, 1.4)
    g.say("AORTIC STENOSIS", LX, 110, 46, MAROON, s.t("aortic") - 0.3)
    g.label("HEALTHY valve", P(275, 390), 240, s.start + 0.5, HEALTH, 40)
    g.label("thick, stiff + CALCIUM", P(790, 420), 360, s.t("calcium") - 0.4, PLAQ, 34)
    g.label("NARROW opening", P(712, 380), 480, s.t("opens") - 0.3, WARN, 38)
    g.say("heart works HARDER", LX, 620, 40, MAROON, s.t("harder") - 0.4)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- PREVENTION
    s = sc["prevent"]
    g.picture(shot(8), s.start - 0.8, 1.4)
    g.say("PREVENT it", LX, 110, 52, HEALTH, s.t("prevented") - 0.4)
    g.label("EAT: veg, fruit, whole grains, fish", P(270, 220), 240, s.t("eat") - 0.3, HEALTH, 26)
    g.label("MOVE: 150 min a week", P(700, 230), 360, s.t("move") - 0.3, BLUE_T, 34)
    g.label("NO smoking", P(270, 560), 480, s.t("smoke") - 0.3, WARN, 40)
    g.label("CHECK BP, cholesterol, sugar", P(640, 560), 600, s.t("check") - 0.3, PURPLE, 28)
    g.say("high levels = NO symptoms", LX, 720, 34, MAROON, s.t("symptoms") - 0.6)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot(3), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("PLAQUE narrows", LX, 210, 42, PLAQ, s.t("plaque") - 0.3)
    g.say("CLOT = heart attack", LX, 300, 42, WARN, s.t("clot") - 0.3)
    g.say("chest pain = CALL", LX, 390, 42, WARN, s.t("chest") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 520, 1900, 780, LILAC, tn - 0.3))
    g.say("next: the BLOOD", LX, 580, 40, PURPLE, tn)
    g.say("VESSELS", LX, 660, 44, PURPLE, s.t("vessels") - 0.4)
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
        g.say("NOT always", LX, 260, 54, WARN, s.t("not") - 0.3)
        g.say("crushing CHEST pain", LX, 360, 40, WARN, s.t("crushing") - 0.3)
        s = sc["turn"]
        g.say("JAW", LX, 520, 50, RED_T, s.t("jaw") - 0.3)
        g.say("BACK", LX + 200, 520, 50, RED_T, s.t("back") - 0.3)
        g.say("ARM", LX + 420, 520, 50, RED_T, s.t("arm") - 0.3)
        g.say("what ELSE?", LX, 700, 64, GOLD_T, s.t("other") - 0.3)
        cv.glow(s.t("arm"), P(600, 560), 3.0, 80, (240, 90, 90))
    else:
        s = sc["case"]
        g.picture(shot(3), 0.0, 0.3)
        g.say("growing for YEARS", LX, 260, 46, PLAQ, s.t("years") - 0.4)
        g.say("NO symptoms", LX, 360, 46, MAROON, s.t("symptom") - 0.3)
        s = sc["twist"]
        g.say("then it CRACKS", LX, 520, 54, WARN, s.t("crack") - 0.3)
        cv.glow(s.start, P(700, 380), 2.5, 80, (240, 90, 90))
        s = sc["clue"]
        g.say("WHAT NEXT?", LX, 700, 66, GOLD_T, s.t("what") - 0.3)
        g.focus(s.start + s.dur, P(720, 360), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"heart3_story{n}")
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
    ov = OUT / f"heart3_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"heart3_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["heart3"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "heart3", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"h3_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"h3_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "heart3", intro=True)
        f.replace(OUT / "final_heart3.mp4")
        print("done ->", OUT / "final_heart3.mp4")
