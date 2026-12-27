"""RS12: blood + hemoglobin: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs12")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs12"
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
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_red_cell", 4: "p04_bone_marrow", 5: "p05_hemoglobin", 6: "p06_heme_iron", 7: "p07_loading", 8: "p08_delivery", 9: "p09_bus", 10: "p10_busy_muscle", 11: "p11_co2_return", 12: "p12_pulse_ox", 13: "p13_anemia", 14: "p14_iron_foods", 15: "p15_carbon_monoxide", 16: "p16_co_alarm", 17: "p17_blue_lips", 18: "p18_warning"}
EID = "rs12"
SHORT_TITLES = {1: "Why Is Carbon Monoxide So Dangerous?", 2: "What Does the Finger Clip at the Hospital Measure?"}
SHORT_Q = {1: "Do you have a carbon monoxide alarm at home?", 2: "Have you ever worn the finger clip? What did it read?"}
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
    RBC = (200, 50, 60)
    MUSC = (200, 80, 90)
    IRON = (220, 110, 40)
    CO2C = (120, 120, 130)
    SMOKE = (90, 90, 100)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("25 TRILLION red discs", p(410, 300), 170, s.t("trillion"), RBC, 28, z=1.9, hold=0.8)
    mag(1, (560, 320), p(560, 320), s.t("lungs"), OXY, half=90, hold=1.4)
    g.say("LUNGS to TOES", LX, 260, 38, OXY, s.t("toes") - 0.2)
    g.say("in UNDER A MINUTE", LX, 330, 34, PURPLE, s.t("minute") - 0.3)
    for n, cue, nxt, label, col in ((3, "first", mk(5)(450, 370), "1  the red cell + HEMOGLOBIN", RBC),
                                    (7, "loads", mk(7)(630, 450), "2  how it LOADS oxygen", BLUE_T),
                                    (15, "carbon", mk(15)(560, 300), "3  why CARBON MONOXIDE kills", SMOKE),
                                    (18, "warning", mk(18)(420, 380), "4  the WARNING signs", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 34, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    mag(2, (520, 160), p(520, 160), s.t("picks"), OXY, half=100, hold=1.4)
    g.label("LUNGS: pick up oxygen", p(520, 160), 170, st["free"] - 0.3, OXY, 26)
    part("HEART pumps it out", p(510, 410), 250, s.t("heart"), RBC, 26, z=1.9, hold=0.7)
    part("BODY: oxygen dropped", p(510, 640), 330, s.t("drops"), DEOXY, 24, z=1.9, hold=0.7)
    close(s, mk(3)(590, 245))

    # ================= RED CELL  (p03)
    s = sc["cell"]; p = mk(3)
    new(3, s.start)
    g.say("RED BLOOD CELL", LX, 140, 40, RBC, s.t("red") - 0.2)
    part("flat DISC, thin middle", p(330, 250), 220, s.t("disc"), RBC, 26, z=2.0, hold=0.8)
    mag(3, (590, 245), p(590, 245), s.t("nucleus"), PURPLE, half=110, hold=1.6)
    g.label("NO NUCLEUS: more room", p(590, 245), 300, st["free"] - 0.3, PURPLE, 26)
    g.say("thin = oxygen moves FAST", LX, 390, 26, BLUE_T, s.t("quickly") - 0.3)
    close(s, mk(4)(370, 300))

    # ================= BONE MARROW  (p04)
    s = sc["marrow"]; p = mk(4)
    new(4, s.start)
    g.say("made INSIDE your BONES", LX, 140, 34, GOLD_T, s.t("bones") - 0.2)
    mag(4, (370, 300), p(370, 300), s.t("marrow"), RBC, half=100, hold=1.6)
    g.label("RED MARROW", p(370, 300), 220, st["free"] - 0.3, RBC, 28)
    part("MILLIONS every second", p(620, 230), 300, s.t("millions"), RBC, 24, z=2.0, hold=0.8)
    g.say("lives about 120 DAYS", LX, 390, 30, PURPLE, s.t("days") - 0.4)
    close(s, mk(5)(450, 370))

    # ================= HEMOGLOBIN  (p05)
    s = sc["hemoglobin"]; p = mk(5)
    new(5, s.start)
    g.say("HEMOGLOBIN", LX, 140, 44, RBC, s.t("hemoglobin") - 0.2)
    g.say("270 MILLION per red cell", LX, 210, 26, PURPLE, s.t("million") - 0.3)
    mag(5, (450, 370), p(450, 370), s.t("four"), RBC, half=140, hold=1.6)
    g.label("4 PROTEIN CHAINS", p(450, 370), 290, st["free"] - 0.3, RBC, 28)
    part("folded into ONE ball", p(600, 250), 370, s.t("ball"), LILAC, 24, z=2.0, hold=0.8)
    close(s, mk(6)(440, 375))

    # ================= HEME + IRON  (p06)
    s = sc["heme"]; p = mk(6)
    new(6, s.start)
    g.say("HEME ring", LX, 140, 38, GOLD_T, s.t("heme") - 0.2)
    mag(6, (440, 375), p(440, 375), s.t("iron"), IRON, half=90, hold=1.4)
    g.label("one IRON atom", p(440, 375), 210, st["free"] - 0.3, IRON, 28)
    part("OXYGEN attaches here", p(550, 350), 290, s.t("attaches"), BLUE_T, 24, z=2.3, hold=0.7)
    g.say("4 irons = 4 OXYGEN", LX, 370, 30, RBC, s.t("carry") - 0.2)
    g.say("ANATOMY done", LX, 440, 28, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 490, 34, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(7)(630, 450))

    # ================= LOADING  (p07)
    s = sc["loading"]; p = mk(7)
    new(7, s.start)
    g.say("in the LUNGS", LX, 140, 38, OXY, s.t("lungs") - 0.2)
    part("AIR SAC", p(500, 400), 210, s.t("air"), BLUE_T, 28, z=1.9, hold=0.7)
    mag(7, (630, 450), p(630, 450), s.t("grabs"), BLUE_T, half=90, hold=1.6)
    g.label("hemoglobin GRABS oxygen", p(630, 450), 290, st["free"] - 0.3, BLUE_T, 24)
    flow([p(520, 410), p(600, 440), p(690, 470)], s.t("passes"), s.start + s.dur, BLUE_T)
    g.say("blood turns BRIGHT RED", LX, 380, 28, OXY, s.t("bright") - 0.2)
    close(s, mk(8)(300, 280))

    # ================= DELIVERY  (p08)
    s = sc["delivery"]; p = mk(8)
    new(8, s.start)
    g.say("in the TISSUES", LX, 140, 38, MUSC, s.t("tissues") - 0.2)
    mag(8, (300, 280), p(300, 280), s.t("lets"), BLUE_T, half=100, hold=1.6)
    g.label("hemoglobin LETS GO", p(300, 280), 220, st["free"] - 0.3, BLUE_T, 26)
    part("DARKER red", p(700, 370), 300, s.t("darker"), MAROON, 26, z=2.0, hold=0.8)
    g.say("NEVER blue", LX, 380, 34, DEOXY, s.t("never") - 0.2)
    close(s, mk(9)(450, 380))

    # ================= BUS  (p09)
    s = sc["bus"]; p = mk(9)
    new(9, s.start)
    g.say("a BUS with 4 SEATS", LX, 140, 36, RBC, s.t("bus") - 0.2)
    mag(9, (380, 300), p(380, 300), s.t("seats"), BLUE_T, half=110, hold=1.4)
    g.label("4 OXYGEN passengers", p(380, 300), 220, st["free"] - 0.3, BLUE_T, 26)
    part("FILLS UP in the lungs", p(450, 380), 300, s.t("fills"), OXY, 24, z=1.9, hold=0.6)
    part("DROPS them where needed", p(650, 530), 370, s.t("drops"), DEOXY, 24, z=2.0, hold=0.8)
    close(s, mk(10)(520, 380))

    # ================= BUSY MUSCLE  (p10)
    s = sc["muscle"]; p = mk(10)
    new(10, s.start)
    g.say("the CLEVER part", LX, 140, 36, PURPLE, s.t("clever") - 0.2)
    mag(10, (520, 380), p(520, 380), s.t("busy"), WARMC, half=90, hold=1.6)
    g.label("BUSY muscle", p(520, 380), 220, st["free"] - 0.3, WARMC, 28)
    g.say("more HEAT, ACID, CO2", LX, 300, 28, WARMC, s.t("heat") - 0.2)
    part("MORE oxygen let go HERE", p(500, 400), 380, s.t("signals"), BLUE_T, 22, z=2.2, hold=0.9)
    close(s, mk(11)(450, 420))

    # ================= CO2 RETURN  (p11)
    s = sc["co2"]; p = mk(11)
    new(11, s.start)
    g.say("the WAY BACK", LX, 140, 36, DEOXY, s.t("back") - 0.2)
    mag(11, (450, 420), p(450, 420), s.t("carbon"), CO2C, half=100, hold=1.6)
    g.label("CARBON DIOXIDE: waste gas", p(450, 420), 220, st["free"] - 0.3, CO2C, 24)
    g.say("MOST as BICARBONATE", LX, 300, 28, PURPLE, s.t("bicarbonate") - 0.3)
    part("SOME rides on hemoglobin", p(380, 470), 370, s.t("rides"), RBC, 22, z=2.2, hold=0.7)
    part("BREATHED OUT", p(670, 200), 440, s.t("breathed"), OXY, 26, z=1.9, hold=0.7)
    flow([p(200, 470), p(400, 440), p(560, 300), p(640, 220)], s.t("carries"), s.start + s.dur, CO2C)
    close(s, mk(12)(390, 500))

    # ================= PULSE OXIMETER  (p12)
    s = sc["pulseox"]; p = mk(12)
    new(12, s.start)
    g.say("the FINGER CLIP", LX, 140, 38, BLUE_T, s.t("clip") - 0.2)
    g.say("PULSE OXIMETER", LX, 200, 32, PURPLE, s.t("oximeter") - 0.3)
    mag(12, (390, 500), p(390, 500), s.t("light"), OXY, half=80, hold=1.6)
    g.label("RED LIGHT through the fingertip", p(390, 500), 280, st["free"] - 0.3, OXY, 22)
    part("estimates how FULL the seats are", p(300, 200), 360, s.t("estimate"), BLUE_T, 20, z=2.0, hold=0.8)
    g.say("normal: about 95% or HIGHER", LX, 440, 26, GREEN_T, s.t("normal") - 0.2)
    close(s, mk(13)(650, 400))

    # ================= ANEMIA  (p13)
    s = sc["anemia"]; p = mk(13)
    new(13, s.start)
    g.say("ANEMIA", LX, 140, 44, WARN, s.t("anemia") - 0.2)
    part("healthy", p(270, 400), 210, s.t("few"), GREEN_T, 26, z=2.0, hold=0.6)
    mag(13, (650, 400), p(650, 400), s.t("hemoglobin"), WARN, half=120, hold=1.6)
    g.label("TOO FEW red cells", p(650, 400), 290, st["free"] - 0.3, WARN, 26)
    g.say("TIRED, WEAK, PALE", LX, 380, 30, MAROON, s.t("tired") - 0.2)
    close(s, mk(14)(300, 260))

    # ================= IRON FOODS  (p14)
    s = sc["iron"]; p = mk(14)
    new(14, s.start)
    g.say("most common cause: LOW IRON", LX, 140, 28, IRON, s.t("iron") - 0.2)
    mag(14, (300, 260), p(300, 260), s.t("beans"), IRON, half=110, hold=1.4)
    g.label("beans + LENTILS", p(300, 260), 220, st["free"] - 0.3, IRON, 26)
    part("spinach, eggs, fish", p(450, 420), 300, s.t("spinach"), GREEN_T, 24, z=1.9, hold=0.7)
    g.say("NO iron pills without your doctor", LX, 390, 22, WARN, s.t("pills") - 0.2)
    close(s, mk(15)(560, 300))

    # ================= CARBON MONOXIDE  (p15)
    s = sc["co"]; p = mk(15)
    new(15, s.start)
    g.say("CARBON MONOXIDE", LX, 140, 40, SMOKE, s.t("carbon") - 0.2)
    mag(15, (560, 300), p(560, 300), s.t("sticks"), SMOKE, half=100, hold=1.6)
    g.label("grips about 200x TIGHTER", p(560, 300), 220, st["free"] - 0.3, SMOKE, 26)
    part("oxygen LEFT OUTSIDE", p(200, 330), 300, s.t("seats"), BLUE_T, 24, z=2.0, hold=0.8)
    g.say("finger clip can be FOOLED", LX, 390, 26, WARN, s.t("fooled") - 0.2)
    close(s, mk(16)(410, 330))

    # ================= CO ALARM  (p16)
    s = sc["alarm"]; p = mk(16)
    new(16, s.start)
    g.say("can't SEE it, can't SMELL it", LX, 140, 28, SMOKE, s.t("see") - 0.2)
    part("heaters, stoves, engines", p(460, 510), 210, s.t("heaters"), WARMC, 24, z=2.0, hold=0.8)
    g.say("HEADACHE, DIZZY, NAUSEA", LX, 290, 26, MAROON, s.t("headache") - 0.2)
    mag(16, (410, 330), p(410, 330), s.t("alarm"), WARN, half=90, hold=1.6)
    g.label("a CO ALARM saves lives", p(410, 330), 370, st["free"] - 0.3, WARN, 26)
    close(s, mk(17)(440, 300))

    # ================= BLUE LIPS  (p17)
    s = sc["lips"]; p = mk(17)
    new(17, s.start)
    g.say("very LOW oxygen", LX, 140, 36, DEOXY, s.t("low") - 0.2)
    mag(17, (440, 300), p(440, 300), s.t("lips"), DEOXY, half=70, hold=1.4)
    g.label("BLUISH lips", p(440, 300), 220, st["free"] - 0.3, DEOXY, 28)
    part("and FINGERTIPS", p(610, 520), 300, s.t("fingertips"), DEOXY, 26, z=2.0, hold=0.7)
    g.say("CYANOSIS", LX, 390, 40, PURPLE, s.t("cyanosis") - 0.3)
    close(s, mk(18)(420, 380))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("tired + weak for WEEKS", LX, 175, 24, BLUE_T, s.t("tired") - 0.2)
    g.say("unusually PALE", LX, 215, 24, BLUE_T, s.t("pale") - 0.2)
    g.say("short of breath with LIGHT activity", LX, 255, 20, BLUE_T, s.t("light") - 0.2)
    mag(18, (420, 380), p(420, 380), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 320, 38, WARN, s.t("emergency") - 0.2)
    g.say("BLUE or GREY lips or face", LX, 375, 24, WARN, s.t("blue") - 0.2)
    g.say("severe trouble BREATHING", LX, 415, 24, WARN, s.t("severe") - 0.2)
    g.say("chest pain, CONFUSION, fainting", LX, 455, 22, WARN, s.t("confusion") - 0.2)
    g.say("carbon monoxide? FRESH AIR first", LX, 510, 22, WARN, s.t("fresh") - 0.2)
    g.say("call your local emergency number", LX, 560, 24, WARN, s.t("local") - 0.2)
    part("fresh air + call for help", p(650, 450), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(5)(450, 370))

    # ================= RECAP  (p05)
    s = sc["recap"]; p = mk(5)
    new(5, s.start)
    g.say("flat disc, NO nucleus, from MARROW", LX, 150, 22, RBC, s.t("disc") - 0.2)
    g.say("4 chains, 4 irons, 4 OXYGEN", LX, 200, 24, IRON, s.t("chains") - 0.2)
    part("loads in LUNGS, unloads at MUSCLES", p(450, 370), 260, s.t("loads"), BLUE_T, 20, z=2.0, hold=0.8)
    g.say("CO steals the SEATS", LX, 320, 26, SMOKE, s.t("steals") - 0.2)
    mag(5, (530, 330), p(530, 330), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: the BRAINSTEM", LX, 560, 30, PURPLE, s.t("brainstem") - 0.3)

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
        p = mk(15)
        s = sc["case"]
        g.picture(shot(15), 0.0, 0.3)
        g.say("WHY SO DANGEROUS?", LX, 200, 46, WARN, 0.2)
        zoom(p(480, 420), 0.6, s.start + s.dur + 0.3, 2.0)
        s = sc["answer"]
        g.picture(shot(9), s.t("red") - 0.4, 0.3)
        p = mk(9)
        zoom(p(380, 300), s.t("hemoglobin") - 0.3, s.start + s.dur + 0.3, 2.3)
        g.label("HEMOGLOBIN: 4 SEATS", p(380, 300), 420, s.t("bus") - 0.3, (200, 50, 60), 30)
        s = sc["why"]
        g.picture(shot(15), s.t("carbon") - 0.4, 0.3)
        p = mk(15)
        zoom(p(560, 300), s.t("grabs") - 0.3, s.start + s.dur * 0.6, 2.5)
        cv.glow(s.t("grabs"), p(560, 300), 2.0, 60, (90, 90, 100))
        g.label("200x TIGHTER than oxygen", p(560, 300), 560, s.t("tightly") - 0.3, (90, 90, 100), 28)
        zoom(p(200, 330), s.start + s.dur * 0.6, s.start + s.dur + 0.3, 2.3)
        g.say("can't SEE or SMELL it", LX, 720, 40, WARN, s.t("see") - 0.2)
        s = sc["loop"]
        g.say("the clip is FOOLED?", LX, 820, 36, BLUE_T, s.t("fooled") - 0.3)
    else:
        p = mk(12)
        s = sc["case"]
        g.picture(shot(12), 0.0, 0.3)
        g.say("WHAT DOES IT MEASURE?", LX, 200, 42, BLUE_T, 0.2)
        zoom(p(380, 500), 0.6, s.start + s.dur + 0.3, 2.2)
        s = sc["answer"]
        zoom(p(390, 500), s.t("red") - 0.4, s.start + s.dur + 0.3, 2.8)
        cv.glow(s.t("red"), p(390, 500), 2.0, 60, (205, 40, 45))
        g.label("RED LIGHT through the fingertip", p(390, 500), 420, s.t("oximeter") - 0.2, (205, 40, 45), 26)
        s = sc["why"]
        g.picture(shot(5), s.t("hemoglobin") - 0.4, 0.3)
        p = mk(5)
        zoom(p(450, 370), s.t("hemoglobin") - 0.2, s.start + s.dur + 0.3, 2.2)
        g.label("how FULL your hemoglobin is", p(450, 370), 560, s.t("estimates") - 0.3, (200, 50, 60), 26)
        g.say("normal: about 95%+", LX, 720, 42, GREEN_T, s.t("normal") - 0.2)
        s = sc["loop"]
        g.say("one gas FOOLS it", LX, 820, 40, WARN, s.t("fool") - 0.3)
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
