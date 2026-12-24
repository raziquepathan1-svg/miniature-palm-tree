"""RS8: the lungs: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
REAL ZOOM: every scene dives (z>=1.9) into the parts it names + one magnifier circle; check_zoom() stops the render otherwise.
House style: owner art (art/r1/d01-d15) + continuous camera, glows, flowing particles, word-by-word captions.
Owner pictures are portrait/square/landscape: each is fitted into the left two thirds (labels on the right).

    python3 osm_heart9.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs8")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs8"
sys.path.insert(0, str(HERE.parent / "heart"))
import board as B  # noqa: E402

B.BS = 2.0                                # sharper pictures for deep zooms (owner 18 Dec: "zooming")

B.FONT[0] = B.SC
import osm_hanat as HA  # noqa: E402
import osm_brain as OB  # noqa: E402
import osm_neuron as NU  # noqa: E402
from osm_ear2 import Cine, P as P0  # noqa: E402
from osm_cell import Stage, LX  # noqa: E402

MAROON, PURPLE, BLUE_T, GOLD_T, GREEN_T = OB.MAROON, OB.PURPLE, OB.BLUE_T, OB.GOLD_T, OB.GREEN_T
LILAC = OB.LILAC
OXY, DEOXY, WARN, LYMPH, HORM = (205, 40, 45), (55, 95, 200), (200, 40, 40), (90, 170, 110), (220, 160, 40)
PINK = (250, 220, 220)
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_lobes", 4: "p04_fissures", 5: "p05_cardiac_notch", 6: "p06_hilum", 7: "p07_segments", 8: "p08_surfaces", 9: "p09_spongy", 10: "p10_compliance", 11: "p11_elastic", 12: "p12_spirometer", 13: "p13_volumes", 14: "p14_residual", 15: "p15_obstructive", 16: "p16_restrictive", 17: "p17_smoking", 18: "p18_breath"}
EID = "rs8"
SHORT_TITLES = {1: "How Much Air Can Your Lungs Really Hold?", 2: "Do Your Lungs Ever Completely Empty?"}
SHORT_Q = {1: "Did you guess more or less than 6 liters?", 2: "Did you know your lungs are never empty?"}
BOX_W, BOX_H, BOX_CX = 900, 740, 470      # picture box (canvas px of 1376x768), left of the label column


_PREP = {}


def prep(n):
    """owner picture -> paper tone made pure white, empty margins trimmed (bigger anatomy). Returns (img, x0, y0)."""
    if n not in _PREP:
        import numpy as np
        a = np.asarray(Image.open(ART / f"{FILES[n]}.jpg").convert("RGB")).astype(np.float32)
        lo = a.min(axis=2)
        k = np.clip((lo - 215) / 25, 0, 1)[..., None]                 # near-white paper -> white
        a = a * (1 - k) + 255 * k
        ys, xs = np.where(lo < 222)
        x0, y0 = max(0, xs.min() - 24), max(0, ys.min() - 24)
        x1, y1 = min(a.shape[1], xs.max() + 24), min(a.shape[0], ys.max() + 24)
        _PREP[n] = (Image.fromarray(a.astype(np.uint8)).crop((x0, y0, x1, y1)), x0, y0)
    return _PREP[n]


def fit(n):
    w, h = prep(n)[0].size
    s = min(BOX_W / w, BOX_H / h)
    return s, BOX_CX - w * s / 2, (768 - h * s) / 2


def shot(n):
    im = prep(n)[0].convert("RGBA")
    s, ox, oy = fit(n)
    U = 2                                                    # 2x canvas: keeps detail for deep zooms
    can = Image.new("RGBA", (1376 * U, 768 * U), (255, 255, 255, 255))
    can.paste(im.resize((round(im.width * s * U), round(im.height * s * U)), Image.LANCZOS), (round(ox * U), round(oy * U)))
    return can


def mk(n):
    """point mapper for picture n: original-pixel (x, y) -> board point."""
    s, ox, oy = fit(n)
    _, cx0, cy0 = prep(n)
    return lambda x, y: P0(0, 0, ox + (x - cx0) * s, oy + (y - cy0) * s)


def push(bd, t, z, dur, cy=540):
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def beat(cv, t0, t1, p, period=0.85, r=60, col=(240, 110, 110)):
    """heartbeat pulse: about 70 a minute."""
    k = 0
    while t0 + period * k < t1:
        cv.glow(t0 + period * k, p, 0.35, r, col)
        k += 1


AIR = (80, 150, 225)
SURF = (210, 170, 50)
WARMC = (235, 140, 60)
VIEW_R = LX - 20                       # right edge of any zoomed view: the label column is never cut


def build(check=True):
    sc, t0 = NU.load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)
    st = {"free": 0.0, "mags": []}

    def cam_ok(cx, cy, z):
        vw, vh = 1920 / z, 1080 / z
        return min(max(cx, vw / 2), VIEW_R - vw / 2), min(max(cy, vh / 2), 1080 - vh / 2)

    def dive(pt, tc, hold=1.8, z=2.0):
        """REAL zoom: push into the part as it is named, hold, glide back out. Returns when labels may appear."""
        t_in = max(tc - 0.9, st["free"])
        if t_in > tc + 0.3:                                   # no room: skip the dive, label straight away
            return tc
        cx, cy = cam_ok(pt[0], pt[1], z)
        bd.camera(t_in, cx, cy, z, 0.9)
        bd.camera(t_in + 0.9 + hold, 960, 540, 1.0, 0.8)
        cv.glow(t_in + 0.6, pt, hold + 0.4, 70, (255, 235, 150))
        st["free"] = t_in + 0.9 + hold + 0.85
        return t_in + 0.9 + hold + 0.85

    def part(name, pt, y, tc, col, size=36, z=2.0, hold=1.8):
        t = dive(pt, tc, hold, z)
        g.label(name, pt, y, t, col, size)

    def mag(n, px, pt, tc, col=AIR, half=110, r=200, z=1.9, hold=2.6):
        """magnifier circle out of the part, then the camera dives into it."""
        from PIL import ImageDraw as D
        im, ax, ay = prep(n)
        im = im.convert("RGBA")
        x, y = px[0] - ax, px[1] - ay
        crop = im.crop((x - half, y - half, x + half, y + half)).resize((700, 700), Image.LANCZOS)
        m = Image.new("L", (700, 700), 0); D.Draw(m).ellipse((8, 8, 692, 692), fill=255)
        out = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); out.paste(crop, (0, 0), m)
        D.Draw(out).ellipse((8, 8, 692, 692), outline=col + (255,), width=16)
        cx = min(max(pt[0], r + 20), VIEW_R - r - 10)
        cy = min(max(pt[1], r + 20), 1060 - r)
        t_in = max(tc - 0.5, st["free"])
        it = kit[3](out, cx, cy, w=2 * r, t=t_in, dur=0.5)
        zx, zy = cam_ok(cx, cy, z)
        bd.camera(t_in + 0.4, zx, zy, z, 1.0)
        bd.camera(t_in + 1.4 + hold, 960, 540, 1.0, 0.8)
        bd.erase(t_in + 1.4 + hold + 0.3, [it], 0.5)
        st["free"] = t_in + 1.4 + hold + 0.85
        st["mags"].append(t_in)
        return st["free"]

    def new(n, t, dur=0.6):
        g.picture(shot(n), t, dur)
        st["free"] = max(st["free"], t + 2.0)                # let the dive settle before the next zoom

    def drift(s):
        if st["free"] < s.start + s.dur - 3.5:
            bd.camera(st["free"], 960, 520, 1.05, s.start + s.dur - 2.2 - st["free"])

    def close(s, pt):
        """end of scene: labels off; the next picture dives into pt (Stage auto-dive)."""
        drift(s)
        g.last_part = pt

    def flow(pts, a, b, col=AIR, period=1.2, r=9, n=3):
        cv.flow(pts, a, b, period, col, r, n)

    def wave(pts, a, b, col=(120, 200, 170), step=0.18, r=40):
        """travelling glow along pts, again and again: cilia beat / mucus moving."""
        k, T = 0, a
        while T < b:
            cv.glow(T, pts[k % len(pts)], 0.5, r, col)
            k += 1; T += step

    FOOD = (220, 150, 70)
    LEAF = (70, 150, 90)

    VOICE = (230, 170, 60)
    MUCUS = (150, 170, 60)
    SURF = (210, 170, 50)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("RIGHT lung", p(370, 520), 170, s.t("twins"), BLUE_T, 30, z=1.9, hold=0.8)
    mag(1, (540, 470), p(540, 470), s.t("dent"), OXY, half=90, hold=1.4)
    g.say("a DENT for your HEART", LX, 260, 40, OXY, s.t("heart") - 0.2)
    g.say("YOUR LUNGS", LX, 340, 48, PURPLE, s.t("explore") - 0.2)
    for n, cue, nxt, label, col in ((3, "first", mk(3)(250, 430), "1  built LOBE by LOBE", BLUE_T),
                                    (13, "much", mk(13)(640, 400), "2  how much AIR they hold", OXY),
                                    (12, "test", mk(12)(500, 230), "3  the BREATHING TEST", GOLD_T),
                                    (16, "warning", mk(16)(700, 450), "4  the WARNING signs", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 40, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    part("two CONE-shaped lungs", p(260, 400), 170, s.t("cone"), MAROON, 26, z=2.0, hold=0.8)
    part("protected by the RIBS", p(160, 350), 240, s.t("ribs"), GOLD_T, 26, z=2.2, hold=0.7)
    part("the HEART between", p(460, 430), 310, s.t("heart"), OXY, 26, z=2.2, hold=0.7)
    part("DIAPHRAGM below", p(450, 570), 380, s.t("diaphragm"), PURPLE, 26, z=2.1, hold=0.7)
    mag(2, (340, 160), p(340, 160), s.t("apex"), BLUE_T, half=90, hold=1.4)
    g.label("APEX above the collarbone", p(340, 160), 450, st["free"] - 0.3, BLUE_T, 24)
    close(s, mk(3)(250, 430))

    # ================= LOBES  (p03)
    s = sc["lobes"]; p = mk(3)
    new(3, s.start)
    g.say("divided into LOBES", LX, 140, 34, MAROON, s.t("lobes") - 0.2)
    part("RIGHT: UPPER", p(250, 250), 220, s.t("three"), OXY, 26, z=2.0, hold=0.6)
    mag(3, (250, 430), p(250, 430), s.t("middle"), GOLD_T, half=90, hold=1.2)
    g.label("RIGHT: MIDDLE", p(250, 430), 290, st["free"] - 0.3, GOLD_T, 26)
    part("RIGHT: LOWER", p(200, 600), 360, s.t("lower"), OXY, 26, z=2.0, hold=0.6)
    part("LEFT: only TWO", p(620, 400), 430, s.t("only"), PURPLE, 26, z=2.0, hold=0.8)
    g.say("right lung = a little BIGGER", LX, 510, 26, BLUE_T, s.t("bigger") - 0.2)
    close(s, mk(4)(470, 400))

    # ================= FISSURES  (p04)
    s = sc["fissures"]; p = mk(4)
    new(4, s.start)
    g.say("deep grooves: FISSURES", LX, 140, 32, MAROON, s.t("fissures") - 0.2)
    part("OBLIQUE fissure", p(580, 520), 220, s.t("oblique"), BLUE_T, 26, z=2.2, hold=0.8)
    mag(4, (470, 400), p(470, 400), s.t("horizontal"), GOLD_T, half=90, hold=1.4)
    g.label("HORIZONTAL fissure", p(470, 400), 290, st["free"] - 0.3, GOLD_T, 26)
    part("-> the MIDDLE lobe", p(460, 480), 360, s.t("creating"), OXY, 24, z=2.3, hold=0.8)
    g.say("left lung: ONE oblique fissure", LX, 440, 26, PURPLE, s.t("left") - 0.2)
    close(s, mk(5)(580, 450))

    # ================= CARDIAC NOTCH  (p05)
    s = sc["notch"]; p = mk(5)
    new(5, s.start)
    g.say("why is the LEFT lung smaller?", LX, 140, 30, MAROON, s.t("why") - 0.2)
    part("the HEART leans LEFT", p(470, 420), 220, s.t("leans"), OXY, 26, z=2.0, hold=0.8)
    mag(5, (580, 450), p(580, 450), s.t("cardiac"), OXY, half=90, hold=1.6)
    g.label("CARDIAC NOTCH", p(580, 450), 300, st["free"] - 0.3, OXY, 30)
    part("the LINGULA", p(650, 620), 390, s.t("lingula"), PURPLE, 26, z=2.3, hold=0.8)
    close(s, mk(6)(490, 360))

    # ================= HILUM  (p06)
    s = sc["hilum"]; p = mk(6)
    new(6, s.start)
    g.say("the doorway: HILUM", LX, 140, 34, MAROON, s.t("hilum") - 0.2)
    part("main BRONCHUS", p(490, 360), 220, s.t("bronchus"), BLUE_T, 26, z=2.4, hold=0.7)
    part("pulmonary ARTERY", p(450, 320), 280, s.t("artery"), DEOXY, 26, z=2.6, hold=0.7)
    mag(6, (500, 430), p(500, 430), s.t("veins"), OXY, half=70, hold=1.2)
    g.label("pulmonary VEINS", p(500, 430), 340, st["free"] - 0.3, OXY, 26)
    g.say("+ NERVES + LYMPH vessels", LX, 410, 26, GOLD_T, s.t("nerves") - 0.2)
    g.say("cables in ONE socket", LX, 470, 28, PURPLE, s.t("cables") - 0.2)
    close(s, mk(7)(220, 330))

    # ================= SEGMENTS  (p07)
    s = sc["segments"]; p = mk(7)
    new(7, s.start)
    g.say("BRONCHOPULMONARY SEGMENTS", LX, 140, 28, PURPLE, s.t("bronchopulmonary") - 0.2)
    g.say("about 10 in each lung", LX, 200, 28, BLUE_T, s.t("ten") - 0.2)
    mag(7, (220, 330), p(220, 330), s.t("every"), GREEN_T, half=90, hold=1.4)
    g.label("own AIRWAY + own ARTERY", p(220, 330), 280, st["free"] - 0.3, GREEN_T, 24)
    part("one segment can be REMOVED", p(570, 450), 370, s.t("surgeons"), OXY, 24, z=2.0, hold=0.9)
    close(s, mk(8)(480, 110))

    # ================= SURFACES  (p08)
    s = sc["surfaces"]; p = mk(8)
    new(8, s.start)
    g.say("the SHAPE of one lung", LX, 140, 32, MAROON, s.t("shape") - 0.2)
    mag(8, (480, 110), p(480, 110), s.t("apex"), BLUE_T, half=80, hold=1.2)
    g.label("APEX", p(480, 110), 220, st["free"] - 0.3, BLUE_T, 30)
    part("outer surface along the RIBS", p(330, 350), 290, s.t("smooth"), GOLD_T, 24, z=2.0, hold=0.8)
    part("BASE on the diaphragm", p(460, 640), 360, s.t("hollow"), PURPLE, 24, z=2.0, hold=0.8)
    close(s, mk(9)(420, 250))

    # ================= SPONGY  (p09)
    s = sc["spongy"]; p = mk(9)
    new(9, s.start)
    g.say("LIGHT + SPONGY", LX, 140, 36, MAROON, s.t("light") - 0.2)
    mag(9, (420, 250), p(420, 250), s.t("millions"), BLUE_T, half=100, hold=1.6)
    g.label("millions of tiny AIR SPACES", p(420, 250), 240, st["free"] - 0.3, BLUE_T, 24)
    part("+ BLOOD VESSELS", p(480, 300), 320, s.t("blood"), OXY, 24, z=2.3, hold=0.8)
    g.say("ANATOMY done", LX, 430, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 490, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(10)(270, 400))

    # ================= COMPLIANCE  (p10)
    s = sc["compliance"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 1: STRETCHING", LX, 140, 34, BLUE_T, s.t("job") - 0.2)
    g.say("COMPLIANCE = how easily lungs stretch", LX, 200, 22, PURPLE, s.t("compliance") - 0.2)
    mag(10, (270, 400), p(270, 400), s.t("healthy"), GREEN_T, half=100, hold=1.4)
    g.label("HEALTHY: soft balloon", p(270, 400), 290, st["free"] - 0.3, GREEN_T, 26)
    part("STIFF: hard to fill", p(650, 420), 370, s.t("stiff"), WARN, 26, z=2.0, hold=0.9)
    close(s, mk(11)(650, 400))

    # ================= ELASTIC  (p11)
    s = sc["elastic"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 2: SPRINGING BACK", LX, 140, 32, GOLD_T, s.t("job") - 0.2)
    part("ELASTIC FIBERS", p(220, 300), 220, s.t("elastic"), GOLD_T, 28, z=2.0, hold=0.8)
    mag(11, (650, 400), p(650, 400), s.t("recoil"), SURF, half=90, hold=1.4)
    g.label("RECOIL like rubber bands", p(650, 400), 300, st["free"] - 0.3, SURF, 24)
    g.say("breathing OUT at rest: almost no effort", LX, 390, 22, GREEN_T, s.t("breathing") - 0.2)
    close(s, mk(12)(500, 230))

    # ================= SPIROMETER  (p12)
    s = sc["spirometer"]; p = mk(12)
    new(12, s.start)
    g.say("how much AIR?", LX, 140, 36, BLUE_T, s.t("much") - 0.2)
    g.say("SPIROMETRY", LX, 210, 40, PURPLE, s.t("spirometry") - 0.2)
    part("DEEPEST breath in", p(400, 400), 290, s.t("deepest"), BLUE_T, 26, z=1.9, hold=0.7)
    mag(12, (500, 230), p(500, 230), s.t("blow"), GOLD_T, half=80, hold=1.4)
    g.label("blow HARD + FAST", p(500, 230), 360, st["free"] - 0.3, GOLD_T, 26)
    part("the meter", p(790, 480), 430, s.t("tube"), PURPLE, 24, z=2.2, hold=0.7)
    close(s, mk(13)(640, 415))

    # ================= VOLUMES  (p13)
    s = sc["volumes"]; p = mk(13)
    new(13, s.start)
    mag(13, (640, 415), p(640, 415), s.t("quiet"), BLUE_T, half=70, hold=1.4)
    g.label("quiet breath: ~0.5 L", p(640, 415), 160, st["free"] - 0.3, BLUE_T, 26)
    part("extra IN: ~3 L", p(640, 300), 240, s.t("three"), OXY, 26, z=2.0, hold=0.8)
    part("extra OUT: ~1 L", p(640, 490), 310, s.t("push"), PURPLE, 26, z=2.0, hold=0.8)
    g.say("TOTAL: about 6 liters", LX, 400, 34, MAROON, s.t("six") - 0.2)
    close(s, mk(14)(380, 400))

    # ================= RESIDUAL  (p14)
    s = sc["residual"]; p = mk(14)
    new(14, s.start)
    g.say("NEVER fully empty", LX, 140, 36, WARN, s.t("never") - 0.2)
    mag(14, (380, 400), p(380, 400), s.t("hardest"), BLUE_T, half=100, hold=1.6)
    g.label("~1.2 L always stays", p(380, 400), 230, st["free"] - 0.3, BLUE_T, 28)
    part("RESIDUAL air", p(650, 380), 310, s.t("residual"), PURPLE, 26, z=2.0, hold=0.8)
    g.say("keeps air sacs from COLLAPSING", LX, 390, 24, GREEN_T, s.t("collapsing") - 0.2)
    close(s, mk(15)(530, 330))

    # ================= OBSTRUCTIVE  (p15)
    s = sc["obstructive"]; p = mk(15)
    new(15, s.start)
    g.say("TWO patterns of trouble", LX, 140, 32, WARN, s.t("two") - 0.2)
    g.say("OBSTRUCTIVE: COPD, asthma", LX, 200, 28, WARN, s.t("obstructive") - 0.2)
    part("open airway: FAST out", p(330, 250), 270, s.t("airways"), BLUE_T, 24, z=2.0, hold=0.7)
    mag(15, (530, 330), p(530, 330), s.t("narrowed"), MUCUS, half=90, hold=1.4)
    g.label("NARROWED: slow out", p(530, 330), 340, st["free"] - 0.3, MUCUS, 26)
    part("air TRAPPED", p(680, 500), 410, s.t("trapped"), WARN, 26, z=2.0, hold=0.8)
    g.say("1st-second volume DROPS", LX, 480, 26, MAROON, s.t("second") - 0.2)
    close(s, mk(16)(700, 450))

    # ================= RESTRICTIVE  (p16)
    s = sc["restrictive"]; p = mk(16)
    new(16, s.start)
    g.say("RESTRICTIVE: pulmonary fibrosis", LX, 140, 26, WARN, s.t("restrictive") - 0.2)
    part("HEALTHY lung", p(300, 450), 220, s.t("scar") - 0.6, BLUE_T, 24, z=1.9, hold=0.7)
    mag(16, (700, 450), p(700, 450), s.t("scar"), WARN, half=100, hold=1.6)
    g.label("SCAR tissue: STIFF lung", p(700, 450), 290, st["free"] - 0.3, WARN, 24)
    g.say("can't FILL as much", LX, 370, 28, MAROON, s.t("cannot") - 0.2)
    g.say("total volume goes DOWN", LX, 430, 26, PURPLE, s.t("total") - 0.2)
    close(s, mk(17)(580, 380))

    # ================= SMOKING  (p17)
    s = sc["smoking"]; p = mk(17)
    new(17, s.start)
    g.say("the biggest harm: SMOKING", LX, 140, 30, WARN, s.t("smoking") - 0.2)
    part("HEALTHY lung", p(250, 380), 220, s.t("biggest"), OXY, 24, z=1.9, hold=0.7)
    mag(17, (580, 380), p(580, 380), s.t("main"), WARN, half=100, hold=1.6)
    g.label("main cause of COPD", p(580, 380), 290, st["free"] - 0.3, WARN, 26)
    g.say("leading cause of LUNG CANCER", LX, 360, 24, WARN, s.t("leading") - 0.2)
    part("QUITTING helps at any age", p(620, 650), 440, s.t("quitting"), GREEN_T, 24, z=2.2, hold=0.9)
    close(s, mk(18)(510, 320))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("breathless, slowly WORSE", LX, 175, 24, BLUE_T, s.t("shortness") - 0.2)
    g.say("a cough that won't go AWAY", LX, 215, 24, BLUE_T, s.t("cough") - 0.2)
    g.say("coughing up BLOOD", LX, 255, 24, BLUE_T, s.t("coughing") - 0.2)
    mag(18, (510, 320), p(510, 320), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 330, 38, WARN, s.t("emergency") - 0.2)
    g.say("SEVERE trouble breathing", LX, 385, 24, WARN, s.t("severe") - 0.2)
    g.say("CHEST PAIN", LX, 425, 24, WARN, s.t("chest") - 0.2)
    g.say("CONFUSION", LX, 465, 24, WARN, s.t("confusion") - 0.2)
    g.say("BLUE or gray lips/fingertips", LX, 505, 22, WARN, s.t("blue") - 0.2)
    g.say("call your local emergency number", LX, 570, 24, WARN, s.t("local") - 0.2)
    part("lungs", p(510, 320), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(3)(590, 330))

    # ================= RECAP  (p03)
    s = sc["recap"]; p = mk(3)
    new(3, s.start)
    g.say("3 lobes RIGHT, 2 LEFT", LX, 150, 28, PURPLE, s.t("three") - 0.2)
    g.say("a NOTCH for your heart", LX, 200, 26, OXY, s.t("notch") - 0.2)
    g.say("HILUM + ~10 SEGMENTS", LX, 250, 26, BLUE_T, s.t("hilum") - 0.2)
    part("STRETCH + SPRING back", p(250, 430), 300, s.t("stretch"), GREEN_T, 24, z=2.0, hold=0.8)
    g.say("~6 L, never EMPTY", LX, 360, 32, MAROON, s.t("six") - 0.2)
    mag(3, (590, 330), p(590, 330), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: RIBS + BREATHING MUSCLES", LX, 560, 28, PURPLE, s.t("ribs") - 0.3)

    bd.total = t0
    if check:
        check_zoom(bd, sc, st["mags"])
    return bd, sc


def check_zoom(bd, sc, mags):
    """OWNER RULE (18 Dec 2026): no scene without a REAL zoom (>= 1.8x) AND a magnifier circle. Stops the render."""
    bad = []
    for v in sc.values():
        a, b = v.start - 1.2, v.start + v.dur
        z = [c for c in bd.cam if a <= c[0] < b and c[3] >= 1.8]
        m = [t for t in mags if a <= t < b]
        if not z or not m:
            bad.append(f"{v.id}: zooms={len(z)} magnifiers={len(m)}")
    if bad:
        raise SystemExit("ZOOM CHECK FAILED (owner rule):\n  " + "\n  ".join(bad))
    print("zoom check OK:", len(sc), "scenes, every one with a deep zoom + magnifier")


def build_short(n):
    sc, t0 = NU.load(EP / f"short{n}")
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    def zoom(pt, a, b, z=2.0):
        cx = min(max(pt[0], 960 / z), VIEW_R - 960 / z); cy = min(max(pt[1], 540 / z), 1080 - 540 / z)
        bd.camera(a, cx, cy, z, 1.0)
        bd.camera(b, 960, 540, 1.0, 0.8)

    if n == 1:
        p = mk(13)
        s = sc["case"]
        g.picture(shot(13), 0.0, 0.3)
        g.say("HOW MUCH AIR?", LX, 200, 52, BLUE_T, 0.2)
        s = sc["answer"]
        g.say("about 6 LITERS", LX, 300, 44, MAROON, s.t("six") - 0.3)
        zoom(p(640, 400), s.t("six") - 0.4, s.t("normal") - 0.2, 1.8)
        zoom(p(640, 415), s.t("normal") - 0.2, s.start + s.dur + 0.5, 2.8)
        g.label("quiet breath: ~0.5 L", p(640, 415), 420, s.t("half") - 0.2, BLUE_T, 30)
        s = sc["why"]
        g.say("+3 L in, +1 L out", LX, 620, 36, OXY, s.t("three") - 0.3)
        zoom(p(640, 300), s.t("reserve") - 0.3, s.t("hard") - 0.2, 2.2)
        zoom(p(640, 490), s.t("hard") - 0.2, s.start + s.dur, 2.2)
        s = sc["loop"]
        g.say("never fully EMPTY?", LX, 820, 36, WARN, s.t("never") - 0.3)
    else:
        p = mk(14)
        s = sc["case"]
        g.picture(shot(14), 0.0, 0.3)
        g.say("EVER EMPTY?", LX, 200, 52, WARN, 0.2)
        s = sc["answer"]
        g.say("NO: ~1.2 L stays", LX, 320, 40, BLUE_T, s.t("no") - 0.3)
        zoom(p(380, 400), s.t("hardest") - 0.4, s.start + s.dur + 0.5, 2.4)
        cv.glow(s.t("stays"), p(380, 400), 2.0, 60, (120, 160, 220))
        s = sc["why"]
        g.say("RESIDUAL VOLUME", LX, 500, 38, PURPLE, s.t("residual") - 0.3)
        zoom(p(650, 380), s.t("residual") - 0.3, s.start + s.dur, 2.4)
        g.label("keeps air sacs OPEN", p(650, 380), 620, s.t("collapsing") - 0.3, GREEN_T, 30)
        s = sc["loop"]
        g.say("a dent for your HEART?", LX, 820, 32, OXY, s.t("dent") - 0.3)
    bd.total = t0
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"{EID}_story{n}")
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
    ov = OUT / f"{EID}_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"{EID}_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS[EID] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, EID, n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"{EID}_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"{EID}_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, EID, sting_after="hook")  # cold open: hook + preview, then the 2 s logo
        import captions
        captions.burn(f, OUT / f"final_{EID}.mp4", EP, intro=0, gap=("hook", NU.STING))
        print("done ->", OUT / f"final_{EID}.mp4")
