"""C7 CARDIAC CYCLE, CARDIAC OUTPUT, NERVE CONTROL + ECG. New house style (2 Dec 2026): whiteboard art + live motion
(continuous camera, flowing particles, pulses, magnifier insets) + word-by-word captions (captions.py).
Owner images art/heart7/shot3-6 (shot3 shrunk to keep the right third free), ECG drawn exactly in code (art/heart7/ecg.jpg),
reused: two hearts art/bpress/shot4, conduction art/heart2/shot5.

    python3 osm_heart7.py [stills] | short 1|2 [stills]
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "heart7")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "heart7"
BP = HERE.parent / "art" / "bpress"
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
OXY, DEOXY, ELEC, ECGC, NERVE, WARN = (205, 40, 45), (55, 95, 200), (215, 160, 0), (20, 140, 70), (170, 130, 20), (200, 40, 40)
SHORT_TITLES = {1: "Your Heart Rests More Than It Works", 2: "What Each ECG Wave Means"}
SHORT_Q = {1: "So how long is one heartbeat?", 2: "So what is your heart doing in each one?"}
K = json.load(open(ART / "ecg_points.json"))
TRACE = json.load(open(ART / "ecg_trace.json"))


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


def push(bd, t, z, dur, cy=540):
    """continuous camera push-in that keeps the label column on screen (house style 2 Dec 2026)."""
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def inset(g, kit, src_name, folder, focus, r_px, centre, link, t, col):
    """magnifier circle: a round close-up of another picture pops out next to the part (house style, 2 Dec 2026)."""
    from PIL import ImageDraw as D
    im = Image.open(folder / f"{src_name}.jpg").convert("RGBA")
    fx, fy, half = focus
    crop = im.crop((fx - half, fy - half, fx + half, fy + half)).resize((600, 600), Image.LANCZOS)
    m = Image.new("L", (600, 600), 0); D.Draw(m).ellipse((6, 6, 594, 594), fill=255)
    out = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); out.paste(crop, (0, 0), m)
    D.Draw(out).ellipse((6, 6, 594, 594), outline=col + (255,), width=14)
    ln = kit[2]([link, centre], t - 0.2, col, 4, 0.4, arrow=False)
    it = kit[3](out, centre[0], centre[1], w=2 * r_px, t=t, dur=0.6)
    g.labels += [ln, it]


def build():
    sc, t0 = load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    # ---------------- STORY: rest vs run
    s = sc["story"]
    g.picture(shot(6), 0.0, 0.4)
    g.label("ASLEEP: ~60 / min", P(280, 250), 230, s.t("sixty") - 0.4, DEOXY, 40)
    g.label("RUNNING: more than 2x", P(750, 300), 360, s.t("double") - 0.4, WARN, 36)
    g.say("1 heartbeat = ?", LX, 520, 48, MAROON, s.t("single") - 0.3)
    g.say("WHO sets the speed?", LX, 620, 42, PURPLE, s.t("decides") - 0.5)
    for k in range(8):
        cv.glow(s.start + 0.6 + 1.2 * k, P(285, 330), 0.5, 60, (230, 120, 140))
        cv.glow(s.start + 0.6 + 0.5 * k, P(760, 330), 0.35, 60, (240, 90, 90))
    push(bd, s.start + 0.5, 1.06, s.dur - 2.4, 540)
    g.clear(s.start + s.dur - 1.8)
    g.focus(s.start + s.dur, P(760, 330), 2.4, 1.8)

    # ---------------- CARDIAC CYCLE: 3 hearts
    s = sc["cycle"]
    g.picture(shot(3), s.start - 0.6)
    g.say("the CARDIAC CYCLE", LX, 110, 44, MAROON, s.t("cardiac") - 0.3)
    g.label("1 RELAX: all 4 fill", P(195, 365), 230, s.t("relaxes") - 0.3, DEOXY, 36)
    g.label("2 ATRIA squeeze", P(500, 330), 350, s.t("atria") - 0.3, PURPLE, 38)
    g.label("3 VENTRICLES squeeze", P(813, 453), 470, s.t("ventricles", 2) - 0.3, OXY, 34)
    g.say("tricuspid + mitral SHUT", LX, 570, 32, MAROON, s.t("snap") - 0.4)
    g.label("pulmonary + aortic OPEN", P(867, 360), 670, s.t("open") - 0.3, OXY, 30)
    push(bd, s.start + 0.6, 1.03, s.dur - 2.2)
    cv.glow(s.t("relaxes") - 0.2, P(195, 380), 3.0, 230, (150, 170, 240))
    cv.glow(s.t("atria") - 0.2, P(500, 330), 3.0, 200, (200, 150, 230))
    cv.glow(s.t("ventricles", 2) - 0.2, P(813, 430), 4.0, 230, (240, 120, 120))
    cv.flow([P(x, y) for x, y in ((120, 250), (115, 330), (150, 420), (190, 470))], s.t("flows") - 0.2, s.t("atria"), 1.4, DEOXY, 9, 3)
    cv.flow([P(x, y) for x, y in ((795, 480), (790, 400), (780, 333), (760, 260))], s.t("pushed") - 0.4, s.start + s.dur - 1.7, 1.2, DEOXY, 9, 3)
    cv.flow([P(x, y) for x, y in ((840, 480), (850, 400), (867, 360), (900, 330))], s.t("pushed") - 0.4, s.start + s.dur - 1.7, 1.2, OXY, 9, 3)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(813, 453), 2.2, 1.6)

    # ---------------- SYSTOLE / DIASTOLE
    s = sc["phases"]
    g.picture(shot(4, BP), s.start - 0.6)
    g.label("SYSTOLE = squeeze", P(370, 470), 230, s.t("systole") - 0.3, OXY, 40)
    g.label("DIASTOLE = relax + fill", P(800, 500), 360, s.t("diastole") - 0.3, DEOXY, 34)
    tp = s.t("seventy") - 0.4
    g.labels.append(g.panel(LX - 30, 470, 1900, 760, LILAC, tp - 0.3))
    g.say("at 75 beats / min:", LX, 520, 34, PURPLE, tp)
    g.say("1 cycle = 0.8 s", LX, 600, 50, PURPLE, s.t("zero") - 0.3)
    g.say("relaxing > squeezing", LX, 690, 32, DEOXY, s.t("relaxing") - 0.3)
    for k in range(int(s.dur / 0.8)):
        cv.glow(s.start + 0.4 + 0.8 * k, P(370, 470), 0.3, 120, (240, 100, 100))
    push(bd, s.start + 0.5, 1.05, s.dur - 1.0, 540)
    g.clear(s.start + s.dur - 0.8)

    # ---------------- CARDIAC OUTPUT
    s = sc["output"]
    g.label("STROKE VOLUME ~70 mL", P(500, 190), 230, s.t("seventy") - 0.4, OXY, 34)
    tp = s.t("multiply") - 0.3
    g.labels.append(g.panel(LX - 30, 330, 1900, 640, LILAC, tp - 0.3))
    g.say("CARDIAC OUTPUT =", LX, 390, 38, MAROON, tp)
    g.say("heart rate x stroke volume", LX, 460, 30, MAROON, tp + 0.6)
    g.say("75 x 70 mL = ~5 L / min", LX, 560, 38, OXY, s.t("five") - 0.4)
    g.say("hard exercise: up to ~4x", LX, 720, 36, WARN, s.t("exercise") - 0.4)
    cv.flow([P(x, y) for x, y in ((380, 360), (420, 260), (470, 200), (540, 170))], s.t("pushes") - 0.2, s.start + s.dur - 1.7, 1.0, OXY, 10, 4)
    push(bd, s.start + 0.3, 1.08, s.dur - 2.2, 470)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(450, 380), 2.2, 1.6)

    # ---------------- NERVES
    s = sc["nerves"]
    g.picture(shot(5), s.start - 0.6)
    g.say("nerves set the SPEED", LX, 110, 44, NERVE, s.t("nerves") - 0.3)
    g.label("BRAINSTEM", P(400, 93), 230, s.t("brainstem") - 0.4, PURPLE, 40)
    g.label("VAGUS NERVE: slows", P(360, 333), 350, s.t("vagus") - 0.3, DEOXY, 36)
    g.label("SYMPATHETIC chain: speeds", P(460, 333), 480, s.t("sympathetic") - 0.3, WARN, 30)
    g.say("+ stronger beats", LX, 560, 32, WARN, s.t("stronger") - 0.3)
    g.say("+ ADRENALINE: exercise,", LX, 660, 32, GOLD_T, s.t("adrenaline") - 0.3)
    g.say("fear, stress", LX, 720, 32, GOLD_T, s.t("fear") - 0.3)
    g.label("HEART", P(420, 600), 830, s.start + 0.8, OXY, 42)
    cv.flow([P(x, y) for x, y in ((385, 110), (365, 200), (360, 333), (370, 450), (395, 540))], s.t("vagus") - 0.2, s.t("sympathetic"), 1.6, DEOXY, 9, 3)
    cv.flow([P(x, y) for x, y in ((460, 250), (480, 333), (500, 430), (470, 520), (440, 560))], s.t("sympathetic") - 0.2, s.start + s.dur - 1.7, 0.9, WARN, 9, 4)
    push(bd, s.start + 0.5, 1.15, s.dur - 1.0, 420)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECORDING AN ECG
    s = sc["record"]
    g.picture(shot(4), s.start - 0.6)
    g.say("record it from the SKIN", LX, 110, 40, ECGC, s.t("record") - 0.3)
    g.label("ELECTRODES (10)", P(387, 285), 250, s.t("ten") - 0.3, ECGC, 40)
    g.labels.append(kit[2]([(LX - 12, 246), (1150, 330), P(460, 519)], s.t("ten"), ECGC, 4, 0.5, arrow=True))
    g.label("ECG MACHINE", P(680, 165), 390, s.t("standard") - 0.3, MAROON, 40)
    g.say("quick + PAINLESS", LX, 530, 40, GREEN_T, s.t("painless") - 0.4)
    cv.flow([P(x, y) for x, y in ((390, 290), (470, 270), (560, 230), (640, 200))], s.t("signals") - 0.2, s.start + s.dur - 1.7, 1.4, ECGC, 8, 3)
    push(bd, s.start + 0.5, 1.12, s.dur - 2.2, 480)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(680, 165), 2.6, 1.6)

    # ---------------- THE NORMAL ECG (drawn exactly)
    s = sc["waves"]
    g.picture(shot("ecg"), s.start - 0.6)
    g.say("a NORMAL ECG", LX, 110, 46, ECGC, s.start + 0.4)
    g.label("P wave: ATRIA", P(*K["P"]), 230, s.t("small") - 0.3, BLUE_T, 40)
    g.label("QRS: VENTRICLES", P(*K["R"]), 350, s.t("tall") - 0.3, OXY, 40)
    g.label("T wave: RECOVERY", P(*K["T"]), 470, s.t("recovering") - 0.6, GREEN_T, 38)
    tp = s.t("gap") - 0.3
    g.labels.append(g.panel(LX - 30, 590, 1900, 830, LILAC, tp - 0.3))
    g.say("P-R: 0.12 - 0.20 s", LX, 650, 40, PURPLE, tp)
    g.say("= the AV node pause", LX, 740, 34, PURPLE, s.t("pause") - 0.4)
    cv.flow([P(x, y) for x, y in TRACE[::3]], s.start + 0.3, s.start + s.dur - 1.7, 4.0, ECGC, 12, 1)
    push(bd, s.start + 0.5, 1.12, s.dur - 2.2, 560)
    g.clear(s.start + s.dur - 1.6)
    g.focus(s.start + s.dur, P(*K["R"]), 2.4, 1.6)

    # ---------------- LINK each wave to the conduction system
    s = sc["link"]
    g.picture(shot(5, HERE.parent / "art" / "heart2"), s.start - 0.6)
    g.label("P = SA NODE fires", P(315, 315), 220, s.t("node") - 0.4, BLUE_T, 38)
    g.label("P-R = AV NODE pause", P(445, 413), 330, s.t("pause") - 0.4, PURPLE, 36)
    g.label("QRS = bundle + Purkinje", P(560, 625), 440, s.t("bundle") - 0.4, OXY, 32)
    inset(g, kit, "ecg", ART, (int(K["R"][0]), int(K["base"]) - 40, 150), 125, P(840, 600), P(600, 520), s.t("purkinje") + 0.6, ECGC)
    g.say("finds heart attacks +", LX, 560, 32, MAROON, s.t("spot") - 0.4)
    g.say("irregular rhythms", LX, 620, 32, MAROON, s.t("irregular") - 0.3)
    tp = s.t("chest") - 0.4
    g.labels.append(g.panel(LX - 30, 690, 1900, 920, (250, 220, 220), tp - 0.3))
    g.say("chest pain / racing +", LX, 740, 30, WARN, tp)
    g.say("fainting = CALL EMERGENCY", LX, 820, 30, WARN, s.t("fainting") - 0.3)
    cv.glow(s.t("node") - 0.2, P(315, 315), 2.0, 60, (255, 230, 90))
    cv.flow([P(x, y) for x, y in ((315, 315), (300, 370), (330, 430), (400, 420), (445, 413))], s.t("node"), s.start + s.dur - 1.7, 1.2, ELEC, 8, 3)
    cv.flow([P(x, y) for x, y in ((445, 413), (478, 490), (500, 580), (540, 640), (620, 600), (680, 480))], s.t("bundle") - 0.2, s.start + s.dur - 1.7, 1.2, ELEC, 8, 3)
    push(bd, s.start + 0.5, 1.1, s.dur - 1.0, 500)
    g.clear(s.start + s.dur - 0.9)

    # ---------------- RECAP
    s = sc["recap"]
    g.picture(shot("ecg"), s.start - 0.6)
    g.say("remember:", LX, 110, 46, MAROON, s.start + 0.3)
    g.say("SYSTOLE squeezes", LX, 200, 38, OXY, s.t("systole") - 0.3)
    g.say("DIASTOLE fills", LX, 270, 38, DEOXY, s.t("diastole") - 0.3)
    g.say("OUTPUT = rate x volume", LX, 340, 34, MAROON, s.t("output") - 0.3)
    g.say("P atria - QRS ventricles", LX, 420, 32, ECGC, s.t("atria") - 0.3)
    g.say("T recovery", LX, 480, 32, ECGC, s.t("recovery") - 0.3)
    tn = s.t("next") - 0.6
    g.labels.append(g.panel(LX - 30, 580, 1900, 800, LILAC, tn - 0.3))
    g.say("next: MAP of the main", LX, 640, 36, PURPLE, tn)
    g.say("ARTERIES + VEINS", LX, 710, 40, PURPLE, s.t("arteries") - 0.4)
    cv.flow([P(x, y) for x, y in TRACE[::3]], s.start + 0.3, s.start + s.dur - 1.7, 4.0, ECGC, 12, 1)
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
        g.picture(shot(4, BP), 0.0, 0.3)
        g.say("RELAX > SQUEEZE", LX, 260, 50, DEOXY, s.t("relaxing") - 0.4)
        for k in range(12):
            cv.glow(0.4 + 0.8 * k, P(370, 470), 0.3, 120, (240, 100, 100))
        s = sc["turn"]
        g.say("that's when it FILLS", LX, 420, 42, OXY, s.t("fills") - 0.4)
        g.say("1 beat = ? seconds", LX, 620, 48, GOLD_T, s.t("long") - 0.4)
        push(bd, 0.5, 1.1, t0 - 1, 540)
    else:
        s = sc["case"]
        g.picture(shot("ecg"), 0.0, 0.3)
        g.say("every BUMP means something", LX, 260, 34, ECGC, s.t("bump") - 0.3)
        cv.flow([P(x, y) for x, y in TRACE[::3]], 0.3, t0, 4.0, ECGC, 12, 1)
        s = sc["twist"]
        g.say("small - TALL - hill", LX, 420, 44, MAROON, s.t("small") - 0.3)
        s = sc["clue"]
        g.say("what is the heart DOING?", LX, 600, 38, GOLD_T, s.t("doing") - 0.4)
        g.focus(s.start + s.dur, P(*K["R"]), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"heart7_story{n}")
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
    ov = OUT / f"heart7_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"heart7_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["heart7"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "heart7", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"h7_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"h7_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "heart7", intro=True)
        import captions
        captions.burn(f, OUT / "final_heart7.mp4", EP)
        print("done ->", OUT / "final_heart7.mp4")
