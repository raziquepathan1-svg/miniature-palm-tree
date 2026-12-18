"""RS1: the nose, nasal cavity + paranasal sinuses: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs1")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs1"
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
FILES = {1: "p01_bodymap", 2: "p02_head", 3: "p03_external", 4: "p04_cavity", 5: "p05_septum", 6: "p06_blood", 7: "p07_nerves",
         8: "p08_sinus_front", 9: "p09_sinus_side", 10: "p10_lining", 11: "p11_cilia", 12: "p12_hairs", 13: "p13_warming", 14: "p14_concha",
         15: "p15_smell", 16: "p16_drainage", 17: "p17_breathing", 18: "p18_sinusitis", 19: "p19_nosebleed", 20: "p20_hook"}
EID = "rs1"
SHORT_TITLES = {1: "Why Do Most Nosebleeds Start at the Front?", 2: "Where Does Your Nose Mucus Go?"}
SHORT_Q = {1: "Have you ever had a nosebleed that would not stop?", 2: "Did you know you swallow mucus all day?"}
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

    # ================= HOOK  (p20 colourful cut-away)
    s = sc["hook"]; p = mk(20)
    new(20, 0.0, 0.4)
    g.say("HEATER", LX, 170, 46, WARMC, s.t("heater") - 0.2)
    g.say("HUMIDIFIER", LX, 250, 46, BLUE_T, s.t("humidifier") - 0.2)
    g.say("AIR FILTER", LX, 330, 46, GREEN_T, s.t("filter") - 0.2)
    g.say("~20,000 breaths / day", LX, 440, 34, MAROON, s.t("twenty") - 0.2)
    flow([p(x, y) for x, y in ((60, 400), (180, 400), (300, 370), (450, 330), (580, 400), (620, 560))], 0.4, s.start + s.dur - 1.5)
    mag(20, (400, 330), p(400, 330), s.t("hidden"), WARMC)
    g.say("TODAY: THE NOSE", LX, 600, 44, PURPLE, s.t("nose") - 0.2)
    g.say("1  how it is BUILT", LX, 700, 34, BLUE_T, s.t("built") - 0.2)
    g.say("2  how it WORKS", LX, 770, 34, GREEN_T, s.t("works") - 0.2)
    close(s, p(170, 390))

    # ================= MAP  location first: body -> head
    s = sc["map"]; p = mk(1)
    new(1, s.start)
    part("THE NOSE: front door", p(570, 270), 220, s.t("nose"), PURPLE, 34, z=2.4, hold=1.4)
    mag(1, (565, 265), p(565, 265), s.t("enters"), AIR, half=70, hold=1.8)
    g.say("nose -> nasal cavity", LX, 330, 32, BLUE_T, s.t("cavity") - 0.2)
    g.say("-> throat -> lungs", LX, 390, 32, BLUE_T, s.t("lungs") - 0.2)
    flow([p(x, y) for x, y in ((600, 290), (540, 250), (470, 330), (440, 470), (440, 600))], s.start + 1.5, s.t("zoom") - 0.5)
    t = s.t("zoom")
    g.focus(t + 0.4, p(570, 270), 2.0, 1.4)
    new(2, t + 0.4)
    p = mk(2)
    flow([p(x, y) for x, y in ((440, 380), (560, 340), (680, 400), (700, 560))], t + 1.6, s.start + s.dur - 0.5)
    close(s, p(470, 360))

    # ================= EXTERNAL  (p03)
    s = sc["external"]; p = mk(3)
    new(3, s.start)
    part("NASAL BONES (hard)", p(390, 200), 180, s.t("bone"), MAROON, 34)
    part("CARTILAGE (soft)", p(390, 340), 330, s.t("cartilage"), BLUE_T, 34)
    mag(3, (390, 340), p(390, 340), s.t("cartilage") + 1.2, BLUE_T)
    part("NOSTRILS = nares", p(345, 555), 480, s.t("nares"), PURPLE, 34)
    part("ALA (wing)", p(880, 500), 620, s.t("alae"), GREEN_T, 34)
    close(s, p(390, 400))

    # ================= CAVITY  (p04 sagittal)
    s = sc["cavity"]; p = mk(4)
    new(4, s.start)
    part("NASAL CAVITY", p(600, 300), 150, s.t("hollow"), PURPLE, 34, z=1.9)
    part("VESTIBULE + hairs", p(440, 375), 250, s.t("vestibule"), MAROON, 30)
    part("CONCHAE / turbinates", p(620, 300), 350, s.t("superior"), BLUE_T, 30, hold=2.6)
    mag(4, (600, 300), p(600, 300), s.t("turbinates") + 0.4, BLUE_T, half=120)
    part("MEATUS (air groove)", p(625, 325), 470, s.t("meatus"), GREEN_T, 30)
    part("PALATE (floor)", p(600, 405), 580, s.t("palate"), MAROON, 30)
    part("CHOANAE -> throat", p(760, 340), 690, s.t("openings"), PURPLE, 30)
    flow([p(x, y) for x, y in ((360, 385), (440, 375), (560, 330), (680, 330), (760, 360), (790, 480))], s.start + 1.0, s.start + s.dur - 1.6)
    close(s, p(620, 300))

    # ================= SEPTUM  (p05 front section)
    s = sc["septum"]; p = mk(5)
    new(5, s.start)
    part("NASAL SEPTUM", p(672, 420), 200, s.t("septum"), PURPLE, 34, z=2.2)
    g.say("back: thin BONE", LX, 300, 30, MAROON, s.t("bone") - 0.2)
    g.say("front: CARTILAGE", LX, 360, 30, BLUE_T, s.t("cartilage") - 0.2)
    part("scroll CONCHAE", p(595, 490), 480, s.t("scroll"), BLUE_T, 30)
    mag(5, (595, 480), p(595, 480), s.t("squeeze"), AIR, half=100)
    flow([p(x, y) for x, y in ((610, 600), (600, 520), (585, 440), (600, 360))], s.t("air"), s.start + s.dur - 1.6)
    flow([p(x, y) for x, y in ((735, 600), (745, 520), (760, 440), (745, 360))], s.t("air"), s.start + s.dur - 1.6)
    close(s, p(500, 450))

    # ================= BLOOD  (p06)
    s = sc["blood"]; p = mk(6)
    new(6, s.start)
    part("packed with BLOOD VESSELS", p(640, 300), 200, s.t("vessels"), OXY, 30, z=1.9)
    part("dense network: FRONT septum", p(500, 450), 330, s.t("network"), WARN, 30, z=2.4, hold=2.4)
    mag(6, (500, 450), p(500, 450), s.t("nosebleeds") - 0.2, WARN, half=90)
    g.say("most NOSEBLEEDS start here", LX, 470, 30, WARN, s.t("front", 2) - 0.2)
    for k in range(6):
        cv.glow(s.start + 1.0 + 1.1 * k, p(500, 450), 0.5, 60, (240, 90, 90))
    close(s, p(650, 230))

    # ================= NERVES  (p07)
    s = sc["nerves"]; p = mk(7)
    new(7, s.start)
    part("OLFACTORY NERVE (smell)", p(600, 330), 170, s.t("olfactory"), GOLD_T, 30)
    part("holes in a thin bone plate", p(630, 240), 290, s.t("holes"), MAROON, 28, z=2.4)
    mag(7, (650, 225), p(650, 225), s.t("bulb") - 0.4, GOLD_T, half=100)
    g.label("OLFACTORY BULB", p(720, 195), 400, st["free"] - 0.3, GOLD_T, 30)
    g.say("other nerves: touch -> SNEEZE", LX, 520, 28, PURPLE, s.t("touch") - 0.2)
    flow([p(x, y) for x, y in ((560, 420), (600, 330), (640, 230), (720, 195), (840, 195))], s.t("olfactory"), s.start + s.dur - 1.6, GOLD_T)
    close(s, p(640, 300))

    # ================= SINUS front  (p08)
    s = sc["sinus"]; p = mk(8)
    new(8, s.start)
    g.say("4 PAIRS of air spaces", LX, 150, 34, PURPLE, s.t("four") - 0.2)
    part("FRONTAL", p(610, 265), 260, s.t("frontal"), BLUE_T, 32)
    part("ETHMOID", p(640, 355), 360, s.t("ethmoid"), GREEN_T, 32)
    part("SPHENOID (deep)", p(585, 355), 460, s.t("sphenoid"), PURPLE, 32)
    g.label("MAXILLARY (largest)", p(755, 450), 560, mag(8, (755, 450), p(755, 450), s.t("maxillary"), WARMC, half=110, hold=2.0) - 0.4, WARMC, 32)
    close(s, p(640, 355))

    # ================= SINUS side  (p09)
    s = sc["sinus2"]; p = mk(9)
    new(9, s.start)
    part("same moist LINING", p(830, 470), 180, s.t("membrane"), BLUE_T, 30)
    part("small DRAINAGE OPENING", p(875, 455), 290, s.t("opening"), GREEN_T, 30, z=2.4)
    mag(9, (860, 440), p(860, 440), s.t("cavity") + 0.5, GREEN_T, half=110)
    g.say("lighter SKULL", LX, 420, 32, MAROON, s.t("lighter") - 0.2)
    g.say("+ MUCUS", LX, 480, 32, GREEN_T, s.t("mucus") - 0.2)
    g.say("+ VOICE sound", LX, 540, 32, PURPLE, s.t("voice") - 0.2)
    flow([p(x, y) for x, y in ((900, 260), (890, 330), (880, 380), (875, 455))], s.t("drains"), s.start + s.dur - 1.6, GREEN_T)
    close(s, p(830, 470))

    # ================= LINING  (p10 cells)
    s = sc["lining"]; p = mk(10)
    new(10, s.start)
    part("tall CILIATED CELLS", p(330, 450), 200, s.t("tall"), MAROON, 30, z=1.9)
    part("CILIA (tiny hairs)", p(700, 265), 300, s.t("cilia"), BLUE_T, 30, z=2.4)
    part("GOBLET cell = mucus", p(465, 410), 400, s.t("goblet"), GREEN_T, 30)
    mag(10, (465, 400), p(465, 400), s.t("cups"), GREEN_T, half=110)
    part("MUCUS blanket traps dust", p(700, 180), 510, s.t("blanket"), PURPLE, 28)
    wave([p(x, 265) for x in range(120, 1240, 70)], s.start + 1.0, s.start + s.dur - 1.4)
    close(s, p(700, 265))

    # ================= CILIA close-up  (p11)
    s = sc["cilia"]; p = mk(11)
    new(11, s.start)
    part("cilia beat in a WAVE", p(650, 420), 200, s.t("wave"), BLUE_T, 32, z=2.2)
    mag(11, (520, 380), p(520, 380), s.t("pushes"), AIR, half=120)
    wave([p(x, 400) for x in range(80, 1280, 60)], s.start + 0.8, s.start + s.dur - 1.0, step=0.12)
    flow([p(x, 240) for x in range(100, 1300, 200)], s.start + 0.8, s.start + s.dur - 1.0, (110, 190, 160))
    g.say("ANATOMY done", LX, 520, 34, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 600, 40, PURPLE, s.t("physiology") - 0.2)
    close(s, p(650, 380))

    # ================= FILTER  (p12)
    s = sc["filter"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 1: FILTER", LX, 150, 44, GREEN_T, s.t("job") - 0.2)
    part("coarse HAIRS trap big particles", p(600, 330), 280, s.t("hairs"), MAROON, 26, z=2.2)
    mag(12, (620, 420), p(620, 420), s.t("smaller") - 0.3, GOLD_T, half=120)
    g.say("dust + pollen -> MUCUS", LX, 400, 30, GREEN_T, s.t("mucus") - 0.2)
    flow([p(x, y) for x, y in ((300, 600), (450, 520), (580, 450), (700, 330), (850, 220))], s.start + 0.6, s.start + s.dur - 1.0)
    close(s, p(620, 330))

    # ================= WARMING  (p13)
    s = sc["warming"]; p = mk(13)
    new(13, s.start)
    g.say("JOB 2: WARM + MOISTEN", LX, 150, 38, WARMC, s.t("job") - 0.2)
    part("COLD, DRY air in", p(290, 460), 260, s.t("cold"), BLUE_T, 30)
    part("vessels give off HEAT", p(630, 350), 360, s.t("heat"), OXY, 30, z=2.3)
    mag(13, (630, 340), p(630, 340), s.t("water"), WARMC, half=110)
    part("WARM, WET air -> throat", p(910, 530), 470, s.t("throat"), WARMC, 28)
    g.say("protects the LUNGS", LX, 580, 32, PURPLE, s.t("protects") - 0.2)
    flow([p(x, y) for x, y in ((220, 470), (340, 450), (450, 390), (600, 350), (780, 380), (900, 520))], s.start + 0.6, s.t("throat"), AIR)
    flow([p(x, y) for x, y in ((630, 360), (780, 400), (910, 540))], s.t("heat"), s.start + s.dur - 1.0, WARMC)
    close(s, p(620, 330))

    # ================= SWIRL  (p14)
    s = sc["swirl"]; p = mk(14)
    new(14, s.start)
    part("CURLED concha", p(520, 430), 200, s.t("curled"), BLUE_T, 32, z=2.2)
    mag(14, (520, 420), p(520, 420), s.t("spin"), AIR, half=130)
    g.say("air SPINS + SWIRLS", LX, 320, 34, BLUE_T, s.t("swirl") - 0.2)
    g.say("more TRAPPED", LX, 420, 32, GREEN_T, s.t("trapped") - 0.2)
    g.say("more HEAT", LX, 480, 32, WARMC, s.t("heat") - 0.2)
    flow([p(x, y) for x, y in ((150, 420), (300, 300), (480, 230), (640, 300), (600, 470), (420, 500), (330, 400), (480, 330), (900, 140))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(520, 430))

    # ================= SMELL  (p15)
    s = sc["smell"]; p = mk(15)
    new(15, s.start)
    g.say("JOB 3: SMELL", LX, 150, 44, GOLD_T, s.t("job") - 0.2)
    flow([p(x, y) for x, y in ((200, 600), (330, 540), (420, 470), (500, 420), (560, 380))], s.start + 0.5, s.start + s.dur - 1.0, GOLD_T)
    part("scent dissolves in MUCUS", p(560, 395), 270, s.t("dissolve"), GREEN_T, 28, z=2.2)
    part("SMELL RECEPTOR cells", p(660, 360), 370, s.t("receptor"), GOLD_T, 28, z=2.6)
    mag(15, (670, 320), p(670, 320), s.t("signals"), GOLD_T, half=100)
    part("OLFACTORY BULB -> brain", p(720, 255), 480, s.t("bulb"), PURPLE, 28)
    flow([p(x, y) for x, y in ((660, 360), (690, 300), (720, 255), (820, 260), (900, 250))], s.t("signals"), s.start + s.dur - 1.0, GOLD_T)
    close(s, p(540, 330))

    # ================= DRAINAGE  (p16)
    s = sc["drainage"]; p = mk(16)
    new(16, s.start)
    g.say("JOB 4: CLEAN", LX, 150, 44, GREEN_T, s.t("job") - 0.2)
    part("cilia sweep mucus BACK", p(540, 330), 270, s.t("sweep"), GREEN_T, 28)
    part("-> THROAT, swallowed", p(735, 520), 370, s.t("swallow"), BLUE_T, 28, z=2.0)
    mag(16, (725, 460), p(725, 460), s.t("stomach") - 0.3, GREEN_T, half=120)
    g.say("stomach ACID kills germs", LX, 480, 30, WARN, s.t("acid") - 0.2)
    part("SINUSES drain here too", p(500, 210), 590, s.t("sinuses"), PURPLE, 28)
    flow([p(x, y) for x, y in ((500, 210), (540, 330), (650, 320), (710, 380), (730, 500), (745, 650))], s.start + 0.6, s.start + s.dur - 1.0, (110, 190, 160))
    close(s, p(540, 330))

    # ================= BREATHING  (p17)
    s = sc["breathing"]; p = mk(17)
    new(17, s.start)
    part("NOSE breathing", p(530, 370), 200, s.t("nose"), BLUE_T, 34, z=2.2)
    g.say("CLEANER  WARMER  WETTER", LX, 320, 30, GREEN_T, s.t("cleaner") - 0.2)
    mag(17, (540, 370), p(540, 370), s.t("mouth") - 0.2, AIR, half=120)
    g.say("MOUTH: skips the work", LX, 440, 30, WARN, s.t("skips") - 0.2)
    g.say("-> DRY throat", LX, 510, 30, WARN, s.t("dry") - 0.2)
    flow([p(x, y) for x, y in ((300, 400), (450, 380), (560, 360), (680, 380), (720, 500), (730, 640))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(530, 370))

    # ================= SINUSITIS  (p18)
    s = sc["sinusitis"]; p = mk(18)
    new(18, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.start + 0.3)
    part("HEALTHY sinus: air", p(410, 310), 240, s.t("sinusitis"), BLUE_T, 30)
    part("blocked OPENING", p(740, 330), 340, s.t("blocked"), WARN, 30, z=2.3)
    part("mucus BUILDS UP", p(900, 430), 440, s.t("builds"), WARN, 30)
    mag(18, (900, 430), p(900, 430), s.t("pressure"), WARN, half=130)
    g.say("most = VIRUS, ~10 days", LX, 560, 30, GREEN_T, s.t("viruses") - 0.2)
    for k in range(5):
        cv.glow(s.t("pressure") + 1.2 * k, p(900, 430), 0.6, 110, (240, 100, 90))
    close(s, p(650, 290))

    # ================= NOSEBLEED  (p19)
    s = sc["nosebleed"]; p = mk(19)
    new(19, s.start)
    g.say("NOSEBLEED first aid", LX, 140, 38, OXY, s.start + 0.3)
    part("sit UP, lean FORWARD", p(620, 350), 250, s.t("upright"), BLUE_T, 30, z=1.9)
    part("pinch the SOFT part", p(762, 205), 350, s.t("pinch"), WARN, 30, z=2.5)
    mag(19, (762, 205), p(762, 205), s.t("pressing"), WARN, half=110)
    g.say("10-15 MINUTES", LX, 460, 40, WARN, s.t("ten") - 0.2)
    g.say("breathe through MOUTH", LX, 540, 30, PURPLE, s.t("mouth") - 0.2)
    close(s, p(762, 205))

    # ================= WARNING  (back to the cavity)
    s = sc["warning"]; p = mk(4)
    new(4, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("sinus > 10 days", LX, 180, 28, BLUE_T, s.t("ten") - 0.2)
    g.say("worse after better", LX, 230, 28, BLUE_T, s.t("worse") - 0.2)
    g.say("fever > 3-4 days", LX, 280, 28, BLUE_T, s.t("fever") - 0.2)
    mag(4, (440, 375), p(440, 375), s.t("emergency") - 0.4, WARN, half=100, hold=2.0)
    g.say("EMERGENCY / ER", LX, 400, 36, WARN, s.t("emergency") - 0.2)
    g.say("bleed > 20 min of pressure", LX, 460, 26, WARN, s.t("twenty") - 0.2)
    g.say("after a HEAD injury", LX, 510, 26, WARN, s.t("head") - 0.2)
    g.say("hard to BREATHE", LX, 560, 26, WARN, s.t("breathe") - 0.2)
    g.say("eye swelling / vision change", LX, 640, 26, WARN, s.t("swelling") - 0.2)
    g.say("severe headache / stiff neck", LX, 690, 26, WARN, s.t("severe") - 0.2)
    part("SINUSES near eye + brain", p(520, 150), 780, s.t("eye"), PURPLE, 26, z=2.0, hold=1.4)
    close(s, p(430, 370))

    # ================= RECAP  (p20 colourful)
    s = sc["recap"]; p = mk(20)
    new(20, s.start)
    part("BONE top, CARTILAGE below", p(200, 300), 150, s.t("bone"), MAROON, 26)
    part("3 CONCHAE + SEPTUM", p(400, 320), 230, s.t("three"), BLUE_T, 26, z=2.2)
    g.say("4 PAIRS of sinuses", LX, 310, 26, PURPLE, s.t("pairs") - 0.2)
    g.say("CILIA + MUCUS lining", LX, 370, 26, GREEN_T, s.t("lining") - 0.2)
    mag(20, (400, 320), p(400, 320), s.t("jobs"), GREEN_T, half=120, hold=2.0)
    g.say("filter - warm - smell - clean", LX, 450, 26, GREEN_T, s.t("jobs") + 1.0)
    g.say("NEXT: the PHARYNX", LX, 620, 38, PURPLE, s.t("pharynx") - 0.3)
    g.say("air + food crossroads", LX, 690, 28, MAROON, s.t("crossroads") - 0.3)
    flow([p(x, y) for x, y in ((60, 400), (180, 400), (300, 370), (450, 330), (580, 400), (620, 560))], s.t("pharynx"), s.start + s.dur)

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
        p = mk(6)
        s = sc["case"]
        g.picture(shot(6), 0.0, 0.3)
        g.say("NOSEBLEED?", LX, 200, 52, WARN, 0.2)
        g.say("why the FRONT?", LX, 300, 44, MAROON, s.t("front") - 0.3)
        s = sc["answer"]
        zoom(p(500, 450), s.t("front") - 0.6, s.t("surface") + 0.6, 2.4)
        g.label("artery NETWORK", p(500, 450), 450, s.t("surface") + 1.4, WARN, 38)
        for k in range(8):
            cv.glow(s.start + 0.5 + 1.0 * k, p(500, 450), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("dry air - cold - picking", LX, 580, 32, PURPLE, s.t("dry") - 0.3)
        s = sc["tip"]
        g.say("LEAN FORWARD + PINCH", LX, 700, 36, BLUE_T, s.t("lean") - 0.3)
        g.say("10-15 MIN", LX, 790, 44, WARN, s.t("ten") - 0.3)
        s = sc["loop"]
        zoom(p(650, 230), s.start, s.start + s.dur - 0.5, 1.9)
    else:
        p = mk(11)
        s = sc["case"]
        g.picture(shot(11), 0.0, 0.3)
        g.say("you SWALLOW it", LX, 200, 48, MAROON, s.t("swallow") - 0.3)
        g.say("all day long", LX, 290, 40, PURPLE, s.t("day") - 0.3)
        s = sc["answer"]
        zoom(p(650, 400), s.t("cilia") - 0.6, s.t("throat") + 0.4, 2.3)
        g.label("CILIA beat in waves", p(650, 400), 420, s.t("throat") + 1.3, BLUE_T, 36)
        k, T = 0, 0.5
        while T < t0 - 0.5:
            cv.glow(T, p(80 + (k % 20) * 60, 400), 0.5, 40, (120, 200, 170)); k += 1; T += 0.12
        s = sc["why"]
        g.say("traps DUST + GERMS", LX, 560, 34, GREEN_T, s.t("dust") - 0.3)
        g.say("stomach ACID", LX, 650, 36, WARN, s.t("acid") - 0.3)
        s = sc["loop"]
        zoom(p(600, 240), s.start, s.start + s.dur - 0.5, 1.9)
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
        f = NU.render_board(bd, sc, EID, intro=True)
        import captions
        captions.burn(f, OUT / f"final_{EID}.mp4", EP)
        print("done ->", OUT / f"final_{EID}.mp4")
