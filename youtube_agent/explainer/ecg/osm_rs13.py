"""RS13: brainstem control of breathing: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs13")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs13"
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
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_brainstem", 4: "p04_medulla_centers", 5: "p05_pons", 6: "p06_nerve_path", 7: "p07_central_sensor", 8: "p08_carotid_body", 9: "p09_rhythm", 10: "p10_co2_trigger", 11: "p11_breath_hold", 12: "p12_exercise", 13: "p13_voluntary", 14: "p14_sleep_apnea", 15: "p15_opioid", 16: "p16_hyperventilation", 17: "p17_sleep_study", 18: "p18_warning"}
EID = "rs13"
SHORT_TITLES = {1: "Why Can't You Hold Your Breath Forever?", 2: "Why Does Your Breathing Speed Up When You Exercise?"}
SHORT_Q = {1: "Did you know carbon dioxide, not low oxygen, makes you breathe?", 2: "What exercise leaves you most out of breath?"}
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
    MUSC = (200, 80, 90)
    NERVE = (210, 160, 40)
    STEM = (110, 120, 200)
    CO2C = (120, 120, 130)
    CALM = (90, 160, 200)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("7,000 breaths a night", p(430, 380), 170, s.t("seven"), CALM, 28, z=1.9, hold=0.8)
    mag(1, (310, 190), p(310, 190), s.t("counting"), NERVE, half=90, hold=1.4)
    g.say("it NEVER stops counting", LX, 260, 34, NERVE, s.t("counting") + 0.3)
    g.say("WHO tells you to BREATHE?", LX, 330, 34, PURPLE, s.t("tells") - 0.2)
    for n, cue, nxt, label, col in ((3, "first", mk(3)(540, 560), "1  the CONTROL CENTER", STEM),
                                    (8, "sensors", mk(8)(490, 370), "2  the SENSORS in your blood", NERVE),
                                    (11, "hold", mk(11)(470, 250), "3  why you can't HOLD it", BLUE_T),
                                    (18, "warning", mk(18)(590, 310), "4  the WARNING signs", WARN)):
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
    mag(2, (430, 260), p(430, 260), s.t("base"), NERVE, half=90, hold=1.4)
    g.label("BASE of the brain", p(430, 260), 170, st["free"] - 0.3, NERVE, 26)
    part("down the SPINAL CORD", p(460, 420), 250, s.t("spinal"), NERVE, 24, z=1.9, hold=0.7)
    part("to the DIAPHRAGM", p(500, 560), 330, s.t("diaphragm"), MUSC, 26, z=1.9, hold=0.7)
    close(s, mk(3)(450, 400))

    # ================= BRAINSTEM  (p03)
    s = sc["stem"]; p = mk(3)
    new(3, s.start)
    g.say("the BRAINSTEM", LX, 140, 42, STEM, s.t("brainstem") - 0.2)
    part("MIDBRAIN", p(480, 260), 220, s.t("midbrain"), OXY, 26, z=2.0, hold=0.6)
    mag(3, (450, 400), p(450, 400), s.t("pons"), STEM, half=100, hold=1.4)
    g.label("PONS", p(450, 400), 300, st["free"] - 0.3, STEM, 30)
    part("MEDULLA", p(540, 580), 380, s.t("medulla"), GREEN_T, 30, z=2.0, hold=0.8)
    close(s, mk(4)(420, 280))

    # ================= MEDULLA CENTERS  (p04)
    s = sc["medulla"]; p = mk(4)
    new(4, s.start)
    g.say("MAIN breathing center", LX, 140, 32, GREEN_T, s.t("main") - 0.2)
    mag(4, (420, 280), p(420, 280), s.t("drives"), NERVE, half=90, hold=1.4)
    g.label("group 1: drives breathing IN", p(420, 280), 220, st["free"] - 0.3, NERVE, 24)
    part("group 2: breathe HARDER + OUT", p(530, 290), 300, s.t("harder"), CALM, 22, z=2.2, hold=0.9)
    close(s, mk(5)(480, 240))

    # ================= PONS  (p05)
    s = sc["pons"]; p = mk(5)
    new(5, s.start)
    g.say("in the PONS", LX, 140, 38, STEM, s.t("pons") - 0.2)
    mag(5, (480, 240), p(480, 240), s.t("tune"), CALM, half=90, hold=1.6)
    g.label("FINE TUNES the rhythm", p(480, 240), 220, st["free"] - 0.3, CALM, 26)
    part("signals down to the medulla", p(440, 420), 300, s.t("switch"), STEM, 22, z=2.0, hold=0.8)
    g.say("steady + CALM", LX, 380, 32, GREEN_T, s.t("steady") - 0.2)
    close(s, mk(6)(420, 120))

    # ================= NERVE PATH  (p06)
    s = sc["path"]; p = mk(6)
    new(6, s.start)
    g.say("the SIGNAL path", LX, 140, 36, NERVE, s.t("signals") - 0.2)
    part("down the SPINAL CORD", p(420, 180), 210, s.t("spinal"), NERVE, 24, z=2.0, hold=0.6)
    mag(6, (470, 620), p(470, 620), s.t("phrenic"), MUSC, half=110, hold=1.4)
    g.label("PHRENIC nerves: DIAPHRAGM", p(470, 620), 290, st["free"] - 0.3, MUSC, 22)
    part("nerves between the RIBS", p(320, 420), 360, s.t("ribs"), OXY, 22, z=2.0, hold=0.6)
    g.say("ANATOMY done", LX, 440, 28, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 490, 34, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(7)(330, 330))

    # ================= CENTRAL SENSOR  (p07)
    s = sc["central"]; p = mk(7)
    new(7, s.start)
    g.say("its OWN sensors", LX, 140, 36, CALM, s.t("sensors") - 0.2)
    part("clear FLUID around the brain", p(130, 400), 210, s.t("fluid"), CALM, 22, z=2.0, hold=0.7)
    mag(7, (330, 330), p(330, 330), s.t("react"), NERVE, half=90, hold=1.6)
    g.label("react to CO2 + ACID", p(330, 330), 290, st["free"] - 0.3, NERVE, 26)
    g.say("the STRONGEST driver", LX, 380, 30, PURPLE, s.t("powerful") - 0.3)
    close(s, mk(8)(490, 370))

    # ================= CAROTID BODY  (p08)
    s = sc["carotid"]; p = mk(8)
    new(8, s.start)
    g.say("sensors in your NECK", LX, 140, 34, MUSC, s.t("neck") - 0.2)
    part("the artery SPLITS", p(470, 450), 210, s.t("splits"), OXY, 24, z=2.0, hold=0.6)
    mag(8, (490, 370), p(490, 370), s.t("tiny"), NERVE, half=70, hold=1.6)
    g.label("CAROTID BODY", p(490, 370), 290, st["free"] - 0.3, NERVE, 28)
    g.say("watches for LOW OXYGEN", LX, 370, 28, BLUE_T, s.t("low") - 0.2)
    part("alarm UP to the brainstem", p(560, 230), 450, s.t("alarms"), NERVE, 22, z=2.0, hold=0.7)
    close(s, mk(9)(170, 290))

    # ================= RHYTHM  (p09)
    s = sc["rhythm"]; p = mk(9)
    new(9, s.start)
    g.say("a STEADY RHYTHM", LX, 140, 38, NERVE, s.t("steady") - 0.2)
    mag(9, (170, 290), p(170, 290), s.t("fires"), NERVE, half=110, hold=1.6)
    g.label("in, out, in, out", p(170, 290), 220, st["free"] - 0.3, NERVE, 28)
    part("12-20 breaths a minute at rest", p(680, 380), 300, s.t("twelve"), OXY, 22, z=1.9, hold=0.8)
    g.say("you NEVER have to think", LX, 390, 28, PURPLE, s.t("think") - 0.3)
    close(s, mk(10)(510, 480))

    # ================= CO2 TRIGGER  (p10)
    s = sc["co2"]; p = mk(10)
    new(10, s.start)
    g.say("the SURPRISE", LX, 140, 38, PURPLE, s.t("surprise") - 0.2)
    g.say("NOT low oxygen...", LX, 200, 30, BLUE_T, s.t("not") - 0.2)
    part("RISING CARBON DIOXIDE", p(380, 520), 270, s.t("rising"), CO2C, 26, z=2.0, hold=0.8)
    mag(10, (510, 480), p(510, 480), s.t("fire"), WARMC, half=100, hold=1.6)
    g.label("sensors FIRE", p(510, 480), 350, st["free"] - 0.3, WARMC, 28)
    part("brainstem orders a BREATH", p(520, 150), 430, s.t("orders"), NERVE, 24, z=2.0, hold=0.7)
    close(s, mk(11)(470, 250))

    # ================= BREATH HOLD  (p11)
    s = sc["hold"]; p = mk(11)
    new(11, s.start)
    g.say("can't HOLD it forever", LX, 140, 34, BLUE_T, s.t("forever") - 0.2)
    part("CO2 keeps RISING", p(520, 300), 210, s.t("rising"), CO2C, 26, z=2.0, hold=0.7)
    mag(11, (470, 250), p(470, 250), s.t("takes"), NERVE, half=90, hold=1.6)
    g.label("brainstem TAKES OVER", p(470, 250), 290, st["free"] - 0.3, NERVE, 26)
    g.say("NEVER hold your breath in WATER", LX, 380, 22, WARN, s.t("water") - 0.4)
    close(s, mk(12)(370, 240))

    # ================= EXERCISE  (p12)
    s = sc["exercise"]; p = mk(12)
    new(12, s.start)
    g.say("during EXERCISE", LX, 140, 38, WARMC, s.t("exercise") - 0.2)
    mag(12, (370, 240), p(370, 240), s.t("muscles"), OXY, half=100, hold=1.4)
    g.label("MORE carbon dioxide", p(370, 240), 220, st["free"] - 0.3, CO2C, 26)
    part("muscles + joints add signals", p(420, 470), 300, s.t("joints"), MUSC, 22, z=2.0, hold=0.7)
    part("FASTER + DEEPER", p(560, 180), 380, s.t("faster"), BLUE_T, 28, z=2.0, hold=0.8)
    close(s, mk(13)(440, 170))

    # ================= VOLUNTARY  (p13)
    s = sc["voluntary"]; p = mk(13)
    new(13, s.start)
    g.say("YOU can take control", LX, 140, 34, PURPLE, s.t("control") - 0.2)
    part("talk, SING, deep breath", p(450, 330), 210, s.t("sing"), CALM, 24, z=2.0, hold=0.7)
    mag(13, (440, 170), p(440, 170), s.t("thinking"), NERVE, half=90, hold=1.6)
    g.label("THINKING brain OVERRIDES", p(440, 170), 290, st["free"] - 0.3, NERVE, 24)
    g.say("brainstem has the FINAL say", LX, 380, 26, STEM, s.t("final") - 0.3)
    close(s, mk(14)(620, 230))

    # ================= SLEEP APNEA  (p14)
    s = sc["apnea"]; p = mk(14)
    new(14, s.start)
    g.say("SLEEP APNEA", LX, 140, 42, WARN, s.t("apnea") - 0.2)
    mag(14, (620, 230), p(620, 230), s.t("stops"), WARN, half=110, hold=1.6)
    g.label("breathing STOPS + STARTS", p(620, 230), 220, st["free"] - 0.3, WARN, 24)
    g.say("most often: airway BLOCKED", LX, 300, 24, MAROON, s.t("blocked") - 0.2)
    part("CENTRAL: no signal sent", p(280, 200), 380, s.t("central"), STEM, 22, z=2.2, hold=0.8)
    close(s, mk(15)(500, 330))

    # ================= OPIOIDS  (p15)
    s = sc["opioid"]; p = mk(15)
    new(15, s.start)
    g.say("drugs that SLOW the brainstem", LX, 140, 26, WARN, s.t("slow") - 0.2)
    part("OPIOID pain medicines", p(230, 480), 210, s.t("opioid"), MAROON, 24, z=2.0, hold=0.7)
    g.say("+ alcohol or sleeping pills", LX, 280, 24, MAROON, s.t("alcohol") - 0.2)
    mag(15, (500, 330), p(500, 330), s.t("dangerously"), WARN, half=110, hold=1.6)
    g.label("SLOW, shallow, or STOPS", p(500, 330), 350, st["free"] - 0.3, WARN, 24)
    g.say("use EXACTLY as prescribed", LX, 430, 26, GREEN_T, s.t("exactly") - 0.2)
    close(s, mk(16)(350, 180))

    # ================= HYPERVENTILATION  (p16)
    s = sc["panic"]; p = mk(16)
    new(16, s.start)
    g.say("the OPPOSITE: too FAST", LX, 140, 32, CALM, s.t("opposite") - 0.2)
    part("PANIC or stress", p(350, 180), 210, s.t("panic"), MAROON, 26, z=2.0, hold=0.7)
    mag(16, (660, 170), p(660, 170), s.t("drops"), CO2C, half=80, hold=1.4)
    g.label("CO2 DROPS", p(660, 170), 290, st["free"] - 0.3, CO2C, 28)
    g.say("DIZZY, TINGLY fingers", LX, 370, 28, WARN, s.t("dizzy") - 0.2)
    part("lungs are FINE", p(440, 460), 450, s.t("lungs"), GREEN_T, 24, z=2.0, hold=0.6)
    close(s, mk(17)(330, 280))

    # ================= SLEEP STUDY  (p17)
    s = sc["study"]; p = mk(17)
    new(17, s.start)
    g.say("a SLEEP STUDY", LX, 140, 40, CALM, s.t("study") - 0.2)
    part("sensors watch your breathing", p(400, 440), 210, s.t("test"), NERVE, 22, z=2.0, hold=0.7)
    mag(17, (330, 280), p(330, 280), s.t("mask"), CALM, half=90, hold=1.6)
    g.label("breathing MACHINE + MASK", p(330, 280), 290, st["free"] - 0.3, CALM, 24)
    part("keeps the airway OPEN", p(650, 320), 370, s.t("open"), GREEN_T, 24, z=2.0, hold=0.7)
    close(s, mk(18)(590, 310))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("loud SNORING + sleepy by day", LX, 175, 22, BLUE_T, s.t("snore") - 0.2)
    g.say("seen to STOP breathing asleep", LX, 215, 22, BLUE_T, s.t("sees") - 0.2)
    g.say("often BREATHLESS for no reason", LX, 255, 22, BLUE_T, s.t("breathless") - 0.2)
    mag(18, (590, 310), p(590, 310), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 320, 38, WARN, s.t("emergency") - 0.2)
    g.say("very HARD TO WAKE", LX, 375, 24, WARN, s.t("wake") - 0.2)
    g.say("SLOW or very SHALLOW breathing", LX, 415, 22, WARN, s.t("shallow") - 0.2)
    g.say("BLUE or GREY lips", LX, 455, 24, WARN, s.t("blue") - 0.2)
    g.say("STOPS breathing", LX, 495, 26, WARN, s.t("stops") - 0.2)
    g.say("call your local emergency number", LX, 560, 24, WARN, s.t("local") - 0.2)
    part("check breathing + call", p(530, 225), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(2)(430, 260))

    # ================= RECAP  (p02)
    s = sc["recap"]; p = mk(2)
    new(2, s.start)
    g.say("BRAINSTEM: medulla + pons = RHYTHM", LX, 150, 22, STEM, s.t("rhythm") - 0.2)
    part("PHRENIC nerves to the DIAPHRAGM", p(460, 480), 210, s.t("phrenic"), NERVE, 22, z=2.0, hold=0.8)
    g.say("sensors: medulla + CAROTID BODY", LX, 270, 22, CALM, s.t("sensors") - 0.2)
    g.say("rising CO2 = main TRIGGER", LX, 320, 26, CO2C, s.t("trigger") - 0.3)
    mag(2, (430, 260), p(430, 260), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: the SKELETON", LX, 560, 30, PURPLE, s.t("skeleton") - 0.3)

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
        p = mk(11)
        s = sc["case"]
        g.picture(shot(11), 0.0, 0.3)
        g.say("WHY NOT FOREVER?", LX, 200, 48, BLUE_T, 0.2)
        zoom(p(520, 300), 0.6, s.start + s.dur + 0.3, 2.0)
        s = sc["answer"]
        zoom(p(470, 250), s.t("brainstem") - 0.4, s.start + s.dur + 0.3, 2.6)
        cv.glow(s.t("brainstem"), p(470, 250), 2.0, 60, (210, 160, 40))
        g.label("BRAINSTEM watches your blood", p(470, 250), 420, s.t("watching") - 0.3, (210, 160, 40), 26)
        s = sc["why"]
        g.picture(shot(10), s.t("carbon") - 0.4, 0.3)
        p = mk(10)
        zoom(p(380, 520), s.t("carbon") - 0.2, s.t("sensors") - 0.2, 2.3)
        zoom(p(510, 480), s.t("sensors") - 0.2, s.start + s.dur + 0.3, 2.5)
        g.label("CO2 BUILDS UP", p(380, 520), 560, s.t("builds") - 0.2, (120, 120, 130), 30)
        g.say("FORCED to breathe", LX, 720, 44, WARN, s.t("forces") - 0.2)
        s = sc["loop"]
        g.say("NOT low oxygen?", LX, 820, 40, PURPLE, s.t("oxygen") - 0.3)
    else:
        p = mk(12)
        s = sc["case"]
        g.picture(shot(12), 0.0, 0.3)
        g.say("WHY FASTER?", LX, 200, 52, WARMC, 0.2)
        zoom(p(560, 180), 0.6, s.start + s.dur + 0.3, 2.0)
        s = sc["answer"]
        zoom(p(370, 240), s.t("muscles") - 0.3, s.start + s.dur + 0.3, 2.3)
        g.label("MORE carbon dioxide", p(370, 240), 420, s.t("carbon") - 0.3, (120, 120, 130), 30)
        s = sc["why"]
        g.picture(shot(10), s.t("sensors") - 0.4, 0.3)
        p = mk(10)
        zoom(p(510, 480), s.t("sensors") - 0.2, s.t("orders") - 0.3, 2.4)
        cv.glow(s.t("notice"), p(510, 480), 2.0, 60, (235, 140, 60))
        zoom(p(520, 150), s.t("orders") - 0.3, s.start + s.dur + 0.3, 2.2)
        g.label("FASTER + DEEPER", p(520, 150), 560, s.t("faster") - 0.3, BLUE_T, 32)
        g.say("within SECONDS", LX, 720, 44, GREEN_T, s.t("seconds") - 0.3)
        s = sc["loop"]
        g.say("a sensor SMALLER than rice?", LX, 820, 34, PURPLE, s.t("rice") - 0.3)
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
