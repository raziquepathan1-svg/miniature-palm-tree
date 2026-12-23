"""RS7: the alveoli: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs7")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs7"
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
FILES = {1: "p01_hook", 2: "p02_lobule", 3: "p03_sac", 4: "p04_capillary", 5: "p05_type1", 6: "p06_type2", 7: "p07_macrophage", 8: "p08_membrane", 9: "p09_surface", 10: "p10_exchange", 11: "p11_pressure", 12: "p12_rbc", 13: "p13_surfactant", 14: "p14_vq", 15: "p15_pneumonia", 16: "p16_emphysema", 17: "p17_premature", 18: "p18_oxygen"}
EID = "rs7"
SHORT_TITLES = {1: "How Thin Is the Wall Between Air and Blood?", 2: "Why Do Premature Babies Struggle to Breathe?"}
SHORT_Q = {1: "Did you think it was thicker or thinner?", 2: "Was anyone in your family born early?"}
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
    flow([p(x, y) for x, y in ((430, 270), (430, 380), (390, 420), (350, 490), (320, 545))], 0.3, s.t("alveoli"))
    mag(1, (320, 545), p(320, 545), s.t("bubbles"), OXY, half=80, hold=1.4)
    g.say("HUNDREDS OF MILLIONS", LX, 170, 34, OXY, s.t("hundreds") - 0.2)
    g.say("THE ALVEOLI", LX, 260, 48, PURPLE, s.t("alveoli") - 0.2)
    for n, cue, nxt, label, col in ((3, "first", mk(3)(470, 380), "1  how they are BUILT", BLUE_T),
                                    (8, "thinner", mk(8)(510, 350), "2  the THINNEST wall", OXY),
                                    (13, "collapse", mk(13)(680, 400), "3  why they don't COLLAPSE", SURF),
                                    (16, "warning", mk(16)(650, 470), "4  the WARNING signs", WARN)):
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
    part("TERMINAL bronchiole", p(370, 150), 170, s.t("terminal"), BLUE_T, 26, z=2.2, hold=0.8)
    part("alveolar DUCTS", p(430, 350), 240, s.t("ducts"), GOLD_T, 26, z=2.2, hold=0.7)
    mag(2, (240, 470), p(240, 470), s.t("grape"), OXY, half=100, hold=1.4)
    g.label("ALVEOLAR SACS", p(240, 470), 310, st["free"] - 0.3, OXY, 30)
    part("pulmonary ARTERY (in)", p(300, 330), 390, s.t("artery"), DEOXY, 24, z=2.1, hold=0.7)
    part("pulmonary VEIN (out)", p(430, 150), 460, s.t("vein"), OXY, 24, z=2.1, hold=0.7)
    flow([p(x, y) for x, y in ((360, 80), (380, 200), (420, 330), (300, 420), (240, 470))], s.start + 0.5, s.start + s.dur - 0.6)
    close(s, mk(3)(470, 380))

    # ================= SAC  (p03)
    s = sc["sac"]; p = mk(3)
    new(3, s.start)
    g.say("like a HONEYCOMB", LX, 140, 34, MAROON, s.t("honeycomb") - 0.2)
    mag(3, (470, 380), p(470, 380), s.t("cup"), OXY, half=110, hold=1.4)
    g.label("one ALVEOLUS", p(470, 380), 230, st["free"] - 0.3, OXY, 30)
    g.say("~200 micrometers wide", LX, 300, 28, PURPLE, s.t("two") - 0.2)
    part("shared thin WALLS", p(330, 420), 370, s.t("sharing"), MAROON, 26, z=2.3, hold=0.8)
    part("alveolar PORES", p(540, 410), 440, s.t("pores"), BLUE_T, 26, z=2.6, hold=0.9)
    close(s, mk(4)(450, 420))

    # ================= CAPILLARY  (p04)
    s = sc["capillary"]; p = mk(4)
    new(4, s.start)
    g.say("wrapped in CAPILLARIES", LX, 140, 32, MAROON, s.t("wrapped") - 0.2)
    part("blood IN: low oxygen", p(120, 300), 230, s.t("arrives"), DEOXY, 26, z=2.2, hold=0.8)
    mag(4, (450, 420), p(450, 420), s.t("passing"), PURPLE, half=110, hold=1.4)
    part("blood OUT: oxygen-rich", p(760, 300), 320, s.t("leaves"), OXY, 26, z=2.2, hold=0.8)
    flow([p(x, y) for x, y in ((80, 300), (250, 300), (450, 300), (650, 300), (780, 300))], s.start + 0.6, s.start + s.dur - 0.6, OXY)
    close(s, mk(5)(170, 600))

    # ================= TYPE 1  (p05)
    s = sc["type1"]; p = mk(5)
    new(5, s.start)
    g.say("the WALL, up close", LX, 140, 32, MAROON, s.t("zoom") - 0.2)
    mag(5, (170, 605), p(170, 605), s.t("flat"), LILAC, half=90, hold=1.6)
    g.label("TYPE I cells: flat + thin", p(170, 605), 230, st["free"] - 0.3, PURPLE, 26)
    g.say("~97% of the surface", LX, 310, 30, PURPLE, s.t("ninety") - 0.2)
    part("CAPILLARY right against it", p(520, 250), 390, s.t("capillary"), OXY, 24, z=2.1, hold=0.8)
    close(s, mk(6)(560, 420))

    # ================= TYPE 2  (p06)
    s = sc["type2"]; p = mk(6)
    new(6, s.start)
    part("TYPE II cell", p(560, 420), 150, s.t("type"), MAROON, 30, z=2.1, hold=0.9)
    mag(6, (580, 400), p(580, 400), s.t("stores"), SURF, half=90, hold=1.4)
    g.label("stores of SURFACTANT", p(580, 400), 240, st["free"] - 0.3, SURF, 26)
    part("released onto the SURFACE", p(800, 320), 330, s.t("release"), SURF, 26, z=2.2, hold=0.9)
    g.say("a SOAPY liquid", LX, 410, 30, GOLD_T, s.t("soapy") - 0.2)
    close(s, mk(7)(320, 400))

    # ================= MACROPHAGE  (p07)
    s = sc["macrophage"]; p = mk(7)
    new(7, s.start)
    part("ALVEOLAR MACROPHAGE", p(320, 400), 150, s.t("macrophages"), LILAC, 28, z=2.0, hold=0.9)
    g.say("the CLEANERS", LX, 220, 32, PURPLE, s.t("cleaners") - 0.2)
    mag(7, (530, 250), p(530, 250), s.t("dust"), GOLD_T, half=90, hold=1.4)
    g.label("swallows DUST + GERMS", p(530, 250), 300, st["free"] - 0.3, GOLD_T, 26)
    g.say("keeps the surface CLEAN", LX, 390, 28, GREEN_T, s.t("keeping") - 0.2)
    close(s, mk(8)(510, 350))

    # ================= MEMBRANE  (p08)
    s = sc["membrane"]; p = mk(8)
    new(8, s.start)
    g.say("the RESPIRATORY MEMBRANE", LX, 130, 30, PURPLE, s.t("respiratory") - 0.2)
    part("AIR side", p(280, 400), 200, s.t("air"), AIR, 26, z=2.0, hold=0.7)
    part("alveolar CELL", p(430, 350), 260, s.t("cell"), MAROON, 24, z=2.6, hold=0.7)
    mag(8, (510, 350), p(510, 350), s.t("basement"), GOLD_T, half=70, hold=1.4)
    g.label("shared BASEMENT membrane", p(510, 350), 320, st["free"] - 0.3, GOLD_T, 22)
    part("CAPILLARY cell + BLOOD", p(690, 400), 380, s.t("capillary"), OXY, 24, z=2.2, hold=0.8)
    g.say("~0.5 micrometer thick", LX, 460, 32, WARN, s.t("half") - 0.2)
    close(s, mk(9)(350, 500))

    # ================= SURFACE  (p09)
    s = sc["surface"]; p = mk(9)
    new(9, s.start)
    g.say("a HUGE surface", LX, 140, 36, MAROON, s.t("huge") - 0.2)
    part("spread FLAT", p(350, 500), 220, s.t("spread"), OXY, 28, z=2.0, hold=0.8)
    g.say("~70 square meters", LX, 300, 34, PURPLE, s.t("seventy") - 0.2)
    mag(9, (720, 570), p(720, 570), s.t("tennis"), GREEN_T, half=110, hold=1.4)
    g.label("a big part of a TENNIS COURT", p(720, 570), 370, st["free"] - 0.3, GREEN_T, 24)
    g.say("ANATOMY done", LX, 470, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 530, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(10)(420, 310))

    # ================= EXCHANGE  (p10)
    s = sc["exchange"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 1: GAS EXCHANGE", LX, 140, 34, BLUE_T, s.t("job") - 0.2)
    mag(10, (430, 310), p(430, 310), s.t("oxygen"), OXY, half=90, hold=1.4)
    g.label("OXYGEN -> blood", p(430, 310), 230, st["free"] - 0.3, OXY, 28)
    part("CARBON DIOXIDE -> air", p(420, 480), 310, s.t("carbon"), DEOXY, 26, z=2.3, hold=0.9)
    g.say("so you can BREATHE IT OUT", LX, 390, 26, PURPLE, s.t("breathe") - 0.2)
    flow([p(x, y) for x, y in ((250, 310), (350, 310), (450, 310), (560, 320))], s.t("oxygen"), s.start + s.dur - 0.5, OXY)
    flow([p(x, y) for x, y in ((580, 520), (480, 490), (380, 470), (280, 470))], s.t("carbon"), s.start + s.dur - 0.5, DEOXY)
    close(s, mk(11)(330, 360))

    # ================= PRESSURE  (p11)
    s = sc["pressure"]; p = mk(11)
    new(11, s.start)
    g.say("NOTHING pumps them", LX, 140, 32, MAROON, s.t("nothing") - 0.2)
    g.say("more -> less, like water DOWNHILL", LX, 210, 24, BLUE_T, s.t("downhill") - 0.2)
    part("alveolus: ~104 mmHg", p(330, 360), 290, s.t("hundred"), OXY, 26, z=2.0, hold=0.8)
    mag(11, (650, 320), p(650, 320), s.t("forty"), DEOXY, half=90, hold=1.4)
    g.label("blood arriving: ~40 mmHg", p(650, 320), 370, st["free"] - 0.3, DEOXY, 24)
    g.say("-> oxygen FLOWS IN", LX, 450, 30, OXY, s.t("flows") - 0.2)
    flow([p(x, y) for x, y in ((330, 360), (460, 380), (590, 400), (650, 420))], s.t("flows") - 0.5, s.start + s.dur - 0.4, OXY)
    close(s, mk(12)(470, 340))

    # ================= RBC  (p12)
    s = sc["rbc"]; p = mk(12)
    new(12, s.start)
    part("RED BLOOD CELLS, single file", p(230, 420), 150, s.t("red"), MAROON, 24, z=2.2, hold=0.8)
    g.say("< 1 second to pass", LX, 220, 30, PURPLE, s.t("second") - 0.2)
    mag(12, (650, 450), p(650, 450), s.t("bright"), OXY, half=90, hold=1.4)
    g.label("loaded: BRIGHT RED", p(650, 450), 300, st["free"] - 0.3, OXY, 28)
    g.say("-> back to the HEART", LX, 380, 28, OXY, s.t("heart") - 0.2)
    flow([p(x, y) for x, y in ((80, 340), (230, 430), (420, 560), (600, 500), (760, 320))], s.start + 0.5, s.start + s.dur - 0.5, OXY)
    close(s, mk(13)(390, 400))

    # ================= SURFACTANT  (p13)
    s = sc["surfactant"]; p = mk(13)
    new(13, s.start)
    g.say("JOB 2: STAY OPEN", LX, 140, 34, SURF, s.t("job") - 0.2)
    part("WET surface pulls inward", p(680, 400), 220, s.t("water"), WARN, 24, z=2.1, hold=0.8)
    mag(13, (390, 400), p(390, 400), s.t("surfactant"), SURF, half=90, hold=1.6)
    g.label("SURFACTANT film", p(390, 400), 300, st["free"] - 0.3, SURF, 28)
    g.say("like SOAP in water", LX, 380, 28, GOLD_T, s.t("soap") - 0.2)
    part("stays OPEN, inflates easily", p(280, 420), 450, s.t("stay"), GREEN_T, 24, z=2.0, hold=0.8)
    close(s, mk(14)(330, 450))

    # ================= VQ  (p14)
    s = sc["vq"]; p = mk(14)
    new(14, s.start)
    g.say("JOB 3: MATCH AIR + BLOOD", LX, 140, 30, BLUE_T, s.t("job") - 0.2)
    part("fresh AIR + BLOOD meet", p(330, 450), 220, s.t("fresh"), GREEN_T, 24, z=2.0, hold=0.8)
    mag(14, (560, 280), p(560, 280), s.t("blocked"), WARN, half=80, hold=1.4)
    g.label("airway BLOCKED", p(560, 280), 300, st["free"] - 0.3, WARN, 26)
    part("vessels NARROW", p(790, 330), 370, s.t("narrow"), DEOXY, 24, z=2.3, hold=0.8)
    g.say("blood sent where AIR is", LX, 440, 26, OXY, s.t("toward") - 0.2)
    flow([p(x, y) for x, y in ((420, 60), (390, 200), (350, 330), (330, 420))], s.start + 0.5, s.start + s.dur - 0.5, AIR)
    close(s, mk(15)(650, 500))

    # ================= PNEUMONIA  (p15)
    s = sc["pneumonia"]; p = mk(15)
    new(15, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.t("wrong") - 0.2)
    g.say("PNEUMONIA", LX, 210, 40, WARN, s.t("pneumonia") - 0.2)
    part("HEALTHY: full of air", p(250, 480), 290, s.t("infection"), BLUE_T, 24, z=2.0, hold=0.8)
    mag(15, (650, 500), p(650, 500), s.t("fluid"), MUCUS, half=100, hold=1.6)
    g.label("FLUID or PUS inside", p(650, 500), 360, st["free"] - 0.3, MUCUS, 26)
    g.say("cough, FEVER, chills, hard to breathe", LX, 440, 22, MAROON, s.t("cough") - 0.2)
    g.say("riskier: BABIES + OLDER adults", LX, 500, 22, WARN, s.t("babies") - 0.2)
    close(s, mk(16)(650, 470))

    # ================= EMPHYSEMA  (p16)
    s = sc["emphysema"]; p = mk(16)
    new(16, s.start)
    g.say("EMPHYSEMA (a type of COPD)", LX, 140, 30, WARN, s.t("emphysema") - 0.2)
    part("HEALTHY: many small sacs", p(250, 450), 220, s.t("thin"), BLUE_T, 24, z=2.0, hold=0.8)
    mag(16, (650, 470), p(650, 470), s.t("merge"), WARN, half=110, hold=1.6)
    g.label("walls BROKEN, big floppy sacs", p(650, 470), 300, st["free"] - 0.3, WARN, 22)
    g.say("much LESS surface", LX, 380, 28, MAROON, s.t("less") - 0.2)
    g.say("main cause: SMOKING", LX, 450, 30, WARN, s.t("smoking") - 0.2)
    close(s, mk(17)(210, 210))

    # ================= PREMATURE  (p17)
    s = sc["premature"]; p = mk(17)
    new(17, s.start)
    part("born too EARLY", p(540, 350), 140, s.t("born"), PURPLE, 28, z=2.0, hold=0.8)
    mag(17, (210, 210), p(210, 210), s.t("collapsing"), WARN, half=100, hold=1.6)
    g.label("not enough SURFACTANT", p(210, 210), 230, st["free"] - 0.3, SURF, 26)
    g.say("RESPIRATORY DISTRESS SYNDROME", LX, 310, 24, WARN, s.t("distress") - 0.2)
    part("surfactant + BREATHING SUPPORT", p(520, 360), 390, s.t("doctors"), GREEN_T, 22, z=2.3, hold=0.8)
    close(s, mk(18)(570, 620))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("cough with FEVER or chills", LX, 175, 24, BLUE_T, s.t("cough") - 0.2)
    g.say("breathless, slowly WORSE", LX, 215, 24, BLUE_T, s.t("shortness") - 0.2)
    g.say("oxygen reading LOWER than expected", LX, 255, 22, BLUE_T, s.t("reading") - 0.2)
    mag(18, (570, 620), p(570, 620), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 330, 38, WARN, s.t("emergency") - 0.2)
    g.say("SEVERE trouble breathing", LX, 385, 24, WARN, s.t("severe") - 0.2)
    g.say("CHEST PAIN", LX, 425, 24, WARN, s.t("chest") - 0.2)
    g.say("CONFUSION", LX, 465, 24, WARN, s.t("confusion") - 0.2)
    g.say("BLUE or gray lips/face/fingertips", LX, 505, 22, WARN, s.t("blue") - 0.2)
    g.say("call your local emergency number", LX, 570, 24, WARN, s.t("local") - 0.2)
    part("lungs", p(420, 300), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(4)(450, 420))

    # ================= RECAP  (p04)
    s = sc["recap"]; p = mk(4)
    new(4, s.start)
    g.say("100s of MILLIONS of air sacs", LX, 150, 26, OXY, s.t("hundreds") - 0.2)
    g.say("TYPE I + TYPE II cells", LX, 200, 26, PURPLE, s.t("lined") - 0.2)
    g.say("guarded by MACROPHAGES", LX, 250, 24, LILAC, s.t("guarded") - 0.2)
    part("wrapped in CAPILLARIES", p(450, 420), 300, s.t("capillaries"), OXY, 24, z=2.0, hold=0.8)
    g.say("O2 IN, CO2 OUT", LX, 360, 32, BLUE_T, s.t("oxygen") - 0.2)
    mag(4, (680, 400), p(680, 400), s.t("next"), OXY, half=110, hold=1.4)
    g.say("NEXT: HOW YOU BREATHE", LX, 560, 34, PURPLE, s.t("mechanics") - 0.3)
    flow([p(x, y) for x, y in ((80, 300), (250, 300), (450, 300), (650, 300), (780, 300))], s.t("next"), s.start + s.dur, OXY)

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
        p = mk(8)
        s = sc["case"]
        g.picture(shot(8), 0.0, 0.3)
        g.say("HOW THIN?", LX, 200, 56, OXY, 0.2)
        g.say("air -> BLOOD wall", LX, 290, 40, MAROON, s.t("blood") - 0.3)
        s = sc["answer"]
        g.say("~0.5 micrometer", LX, 410, 44, WARN, s.t("half") - 0.3)
        zoom(p(430, 350), s.t("half") - 0.4, s.t("cell") - 0.2, 2.2)
        zoom(p(510, 350), s.t("membrane") - 0.3, s.start + s.dur + 0.5, 2.8)
        g.label("1 cell + membrane + 1 cell", p(510, 350), 520, s.t("cell") + 0.3, PURPLE, 28)
        s = sc["why"]
        g.say("OXYGEN in < 1 second", LX, 620, 34, OXY, s.t("oxygen") - 0.3)
        zoom(p(690, 400), s.t("oxygen") - 0.3, s.t("every") + 0.3, 2.3)
        for k in range(6):
            cv.glow(s.t("oxygen") + 0.8 * k, p(690, 400), 0.5, 60, (240, 90, 90))
        s = sc["loop"]
        g.say("one SOAPY liquid?", LX, 820, 36, SURF, s.t("soapy") - 0.3)
    else:
        p = mk(17)
        s = sc["case"]
        g.picture(shot(17), 0.0, 0.3)
        g.say("PREMATURE BABIES", LX, 200, 44, PURPLE, 0.2)
        g.say("why is breathing HARD?", LX, 290, 36, MAROON, s.t("struggle") - 0.3)
        s = sc["answer"]
        g.say("not enough SURFACTANT", LX, 410, 34, SURF, s.t("surfactant") - 0.3)
        zoom(p(540, 350), s.t("lungs") - 0.3, s.t("surfactant") - 0.2, 2.0)
        zoom(p(210, 210), s.t("surfactant"), s.start + s.dur + 0.5, 2.6)
        g.label("air sacs STICK SHUT", p(210, 210), 520, s.t("sticking") - 0.2, WARN, 30)
        s = sc["why"]
        g.say("collapse after EVERY breath", LX, 620, 30, WARN, s.t("collapse") - 0.3)
        g.say("treated: surfactant + BREATHING SUPPORT", LX, 700, 22, GREEN_T, s.t("doctors") - 0.3)
        zoom(p(520, 360), s.t("doctors") - 0.3, s.start + s.dur, 2.2)
        s = sc["loop"]
        g.say("a TENNIS COURT inside you?", LX, 820, 30, PURPLE, s.t("tennis") - 0.3)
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
