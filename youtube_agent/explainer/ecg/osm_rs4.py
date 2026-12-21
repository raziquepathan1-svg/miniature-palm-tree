"""RS4: the larynx: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs4")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs4"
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
FILES = {1: "p01_hook", 2: "p02_head", 3: "p03_frame", 4: "p04_thyroid", 5: "p05_cricoid", 6: "p06_arytenoid", 7: "p07_inside", 8: "p08_above", 9: "p09_layers", 10: "p10_muscles", 11: "p11_nerve", 12: "p12_breath", 13: "p13_sound", 14: "p14_pitch", 15: "p15_words", 16: "p16_protect", 17: "p17_laryngitis", 18: "p18_nodules"}
EID = "rs4"
SHORT_TITLES = {1: "Why Does Your Voice Nerve Go Into Your Chest?", 2: "Why Does Your Voice Go Hoarse With a Cold?"}
SHORT_Q = {1: "Did you know a nerve for your voice loops around your heart's main artery?", 2: "When did you last lose your voice, and what caused it?"}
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

    FOOD = (220, 150, 70)
    LEAF = (70, 150, 90)

    VOICE = (230, 170, 60)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    g.say("100s of times a SECOND", LX, 170, 40, WARN, s.t("hundreds") - 0.2)
    mag(1, (400, 480), p(400, 480), s.t("snapping"), VOICE, half=90, hold=1.4)
    g.say("THE LARYNX", LX, 300, 48, PURPLE, s.t("larynx") - 0.2)
    g.say("your VOICE BOX", LX, 370, 34, MAROON, s.t("voice") - 0.2)
    for k in range(6):
        cv.glow(0.6 + 0.9 * k, p(670, 380), 0.5, 70, (250, 200, 110))
    # preview: fast zoom-through cuts to the best moments of this video
    for n, cue, nxt, label, col in ((3, "first", mk(3)(400, 300), "1  the CARTILAGE box", BLUE_T),
                                    (11, "nerve", mk(11)(470, 620), "2  the nerve's DETOUR", GOLD_T),
                                    (13, "then", mk(13)(390, 340), "3  air -> VOICE", GREEN_T),
                                    (17, "warning", mk(17)(620, 350), "4  the WARNING sign", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 40, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)                      # clean frame before the logo

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    part("TONGUE", p(580, 370), 180, s.t("tongue"), MAROON, 30, z=1.9, hold=0.8)
    part("HYOID bone", p(480, 420), 260, s.t("hyoid"), GOLD_T, 30, z=2.2, hold=0.8)
    mag(2, (430, 500), p(430, 500), s.t("larynx"), BLUE_T, half=80, hold=1.6)
    g.say("THE LARYNX", LX, 340, 40, BLUE_T, s.t("larynx") + 0.8)
    part("TRACHEA below", p(420, 600), 430, s.t("trachea"), BLUE_T, 28, z=2.0, hold=0.8)
    g.say("food pipe: BEHIND", LX, 510, 30, FOOD, s.t("food") - 0.2)
    g.say("adults: ~2 inches", LX, 580, 30, PURPLE, s.t("inches") - 0.2)
    flow([p(x, y) for x, y in ((560, 380), (470, 420), (440, 480), (430, 540), (420, 640))], s.start + 0.5, s.start + s.dur - 1.0)
    close(s, p(400, 300))

    # ================= FRAME  (p03)
    s = sc["frame"]; p = mk(3)
    new(3, s.start)
    g.say("a box of CARTILAGE", LX, 140, 38, BLUE_T, s.t("box") - 0.2)
    part("HYOID bone", p(300, 150), 220, s.t("hyoid"), GOLD_T, 30, z=2.1, hold=0.9)
    part("THYROID cartilage", p(400, 300), 300, s.t("thyroid"), BLUE_T, 30, z=2.0, hold=1.0)
    part("EPIGLOTTIS", p(400, 120), 380, s.t("epiglottis"), GREEN_T, 28, z=2.2, hold=0.8)
    mag(3, (400, 460), p(400, 460), s.t("cricoid"), PURPLE, half=90, hold=1.4)
    g.label("CRICOID ring", p(400, 460), 460, st["free"] - 0.3, PURPLE, 30)
    g.say("+ TRACHEA rings", LX, 540, 28, MAROON, s.t("trachea") - 0.2)
    g.say("tied by MEMBRANES", LX, 610, 28, PURPLE, s.t("membranes") - 0.2)
    close(s, p(400, 300))

    # ================= THYROID  (p04)
    s = sc["thyroid"]; p = mk(4)
    new(4, s.start)
    g.say("THYROID CARTILAGE", LX, 140, 38, BLUE_T, s.t("biggest") - 0.2)
    part("two PLATES", p(450, 450), 220, s.t("plates"), BLUE_T, 30, z=2.0, hold=1.0)
    g.say("like a SHIELD", LX, 300, 32, MAROON, s.t("shield") - 0.2)
    mag(4, (330, 340), p(330, 340), s.t("ridge"), GOLD_T, half=90, hold=1.6)
    g.label("ADAM'S APPLE", p(330, 340), 380, s.t("adam") + 0.2, GOLD_T, 32)
    g.say("bigger after PUBERTY", LX, 470, 28, PURPLE, s.t("puberty") - 0.2)
    part("small HORNS", p(710, 140), 560, s.t("horns"), GREEN_T, 28, z=2.2, hold=1.0)
    close(s, p(400, 500))

    # ================= CRICOID  (p05)
    s = sc["cricoid"]; p = mk(5)
    new(5, s.start)
    g.say("CRICOID CARTILAGE", LX, 140, 38, PURPLE, s.t("cricoid") - 0.2)
    g.say("the only COMPLETE ring", LX, 220, 30, PURPLE, s.t("complete") - 0.2)
    g.say("like a SIGNET RING", LX, 290, 30, GOLD_T, s.t("signet") - 0.2)
    part("NARROW front", p(400, 520), 380, s.t("narrow"), MAROON, 28, z=2.1, hold=1.0)
    mag(5, (420, 200), p(420, 200), s.t("tall"), PURPLE, half=100, hold=1.6)
    g.label("TALL back plate", p(420, 200), 470, st["free"] - 0.3, PURPLE, 28)
    g.say("base of the VOICE BOX", LX, 580, 28, BLUE_T, s.t("base") - 0.2)
    close(s, p(400, 480))

    # ================= ARYTENOID  (p06)
    s = sc["arytenoid"]; p = mk(6)
    new(6, s.start)
    g.say("from the BACK", LX, 140, 34, MAROON, s.t("turn") - 0.2)
    part("CRICOID (back)", p(400, 480), 220, s.t("cricoid"), PURPLE, 28, z=2.0, hold=0.8)
    mag(6, (395, 340), p(395, 340), s.t("pyramid"), GOLD_T, half=110, hold=1.6)
    g.say("ARYTENOID cartilages", LX, 320, 32, GOLD_T, s.t("arytenoid") - 0.2)
    g.say("= STEERING WHEEL", LX, 390, 32, GREEN_T, s.t("steering") - 0.2)
    part("vocal cord ends attach", p(460, 340), 470, s.t("attached"), BLUE_T, 26, z=2.4, hold=1.0)
    g.say("PIVOT + SLIDE", LX, 560, 32, PURPLE, s.t("pivot") - 0.2)
    for k in range(4):
        cv.glow(s.t("pivot") + 0.9 * k, p(330, 340) if k % 2 == 0 else p(460, 340), 0.6, 60, (250, 210, 120))
    close(s, p(400, 300))

    # ================= INSIDE  (p07)
    s = sc["inside"]; p = mk(7)
    new(7, s.start)
    g.say("CUT through the middle", LX, 140, 32, MAROON, s.t("cut") - 0.2)
    part("FALSE vocal cords", p(300, 250), 220, s.t("vestibular"), MAROON, 28, z=2.1, hold=1.0)
    part("small POCKET", p(270, 300), 300, s.t("pocket"), PURPLE, 26, z=2.4, hold=0.8)
    mag(7, (405, 340), p(405, 340), s.t("true"), BLUE_T, half=90, hold=1.4)
    g.label("TRUE vocal cords", p(460, 330), 380, st["free"] - 0.3, BLUE_T, 28)
    part("RIMA GLOTTIDIS (gap)", p(400, 380), 460, s.t("rima"), WARN, 26, z=2.5, hold=1.0)
    g.say("NARROWEST part of airway", LX, 540, 26, WARN, s.t("narrowest") - 0.2)
    flow([p(400, y) for y in (580, 480, 380, 300, 200)], s.t("rima"), s.start + s.dur - 0.8)
    close(s, p(400, 380))

    # ================= ABOVE  (p08)
    s = sc["above"]; p = mk(8)
    new(8, s.start)
    g.say("doctor's CAMERA view", LX, 140, 32, PURPLE, s.t("camera") - 0.2)
    part("EPIGLOTTIS", p(400, 160), 220, s.t("epiglottis"), GREEN_T, 28, z=2.0, hold=0.8)
    mag(8, (405, 400), p(405, 400), s.t("pearly"), BLUE_T, half=110, hold=1.6)
    g.say("VOCAL CORDS: a V", LX, 300, 32, BLUE_T, s.t("pearly") + 0.6)
    part("dark opening: TRACHEA", p(400, 470), 400, s.t("dark"), MAROON, 26, z=2.4, hold=1.0)
    part("ARYTENOID bumps", p(270, 520), 490, s.t("bumps"), GOLD_T, 26, z=2.2, hold=1.0)
    close(s, p(400, 380))

    # ================= LAYERS  (p09)
    s = sc["layers"]; p = mk(9)
    new(9, s.start)
    g.say("ONE vocal cord, up close", LX, 140, 32, BLUE_T, s.start + 0.3)
    part("thin smooth SKIN", p(400, 140), 220, s.t("skin"), MAROON, 28, z=2.2, hold=0.9)
    mag(9, (400, 250), p(400, 250), s.t("jelly"), GREEN_T, half=100, hold=1.6)
    g.label("soft JELLY layer", p(400, 250), 310, st["free"] - 0.3, GREEN_T, 28)
    g.say("RIPPLES like a wave", LX, 390, 30, GREEN_T, s.t("ripples") - 0.2)
    part("elastic LIGAMENT", p(400, 370), 470, s.t("ligament"), PURPLE, 28, z=2.2, hold=0.9)
    part("MUSCLE: tighten / relax", p(400, 470), 550, s.t("muscle"), WARN, 26, z=2.1, hold=0.9)
    wave([p(x, 250) for x in range(200, 620, 40)], s.t("ripples"), s.start + s.dur - 1.0, (120, 200, 170))
    close(s, p(400, 300))

    # ================= MUSCLES  (p10)
    s = sc["muscles"]; p = mk(10)
    new(10, s.start)
    g.say("SMALL MUSCLES move the cords", LX, 140, 28, MAROON, s.start + 0.3)
    mag(10, (520, 450), p(520, 450), s.t("posterior"), GREEN_T, half=100, hold=1.8)
    g.label("OPENS: posterior cricoarytenoid", p(520, 450), 240, st["free"] - 0.3, GREEN_T, 24)
    part("CLOSE: interarytenoid", p(480, 350), 330, s.t("between"), WARN, 26, z=2.3, hold=1.0)
    part("STRETCH: cricothyroid", p(330, 460), 420, s.t("cricothyroid"), BLUE_T, 26, z=2.2, hold=1.2)
    close(s, p(360, 190))

    # ================= NERVE  (p11)
    s = sc["nerve"]; p = mk(11)
    new(11, s.start)
    g.say("RECURRENT LARYNGEAL NERVE", LX, 140, 28, GOLD_T, s.t("recurrent") - 0.2)
    g.say("branch of the VAGUS", LX, 200, 28, PURPLE, s.t("vagus") - 0.2)
    g.say("runs down into the CHEST", LX, 270, 28, WARN, s.t("chest") - 0.2)
    mag(11, (470, 620), p(470, 620), s.t("left"), WARN, half=100, hold=1.6)
    g.label("LEFT: under the AORTA", p(470, 620), 360, st["free"] - 0.3, WARN, 26)
    part("RIGHT: under subclavian", p(250, 480), 440, s.t("subclavian"), MAROON, 26, z=2.2, hold=1.0)
    part("climbs BACK UP", p(330, 320), 520, s.t("climbs"), GOLD_T, 26, z=2.0, hold=0.8)
    g.say("ANATOMY done", LX, 600, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 660, 36, PURPLE, s.t("physiology") - 0.2)
    flow([p(x, y) for x, y in ((360, 190), (380, 330), (420, 480), (470, 620), (440, 560), (360, 400), (360, 220))], s.t("strange"), s.t("anatomy"), GOLD_T)
    close(s, p(390, 350))

    # ================= BREATHING  (p12)
    s = sc["breathing"]; p = mk(12)
    new(12, s.start)
    g.say("JOB 1: BREATHING", LX, 140, 38, BLUE_T, s.t("job") - 0.2)
    mag(12, (390, 350), p(390, 350), s.t("wide"), BLUE_T, half=110, hold=1.6)
    g.label("cords WIDE APART: open V", p(460, 350), 260, st["free"] - 0.3, BLUE_T, 26)
    part("air -> TRACHEA -> lungs", p(400, 520), 350, s.t("trachea"), AIR, 26, z=2.1, hold=1.0)
    g.say("quiet breathing: still", LX, 440, 28, PURPLE, s.t("quiet") - 0.2)
    flow([p(400, y) for y in (150, 250, 350, 450, 560, 680)], s.start + 0.5, s.start + s.dur - 0.8)
    close(s, p(390, 340))

    # ================= SOUND  (p13)
    s = sc["sound"]; p = mk(13)
    new(13, s.start)
    g.say("JOB 2: MAKING SOUND", LX, 140, 36, GREEN_T, s.t("job") - 0.2)
    part("cords come TOGETHER", p(390, 340), 220, s.t("together"), BLUE_T, 28, z=2.4, hold=1.0)
    part("air PRESSURE below", p(390, 480), 300, s.t("pressure"), AIR, 28, z=2.1, hold=0.9)
    mag(13, (390, 340), p(390, 340), s.t("snap"), VOICE, half=80, hold=1.6)
    g.say("open, SNAP shut, again", LX, 380, 28, VOICE, s.t("snap") + 0.6)
    part("RIPPLES", p(390, 200), 460, s.t("ripples"), GREEN_T, 28, z=2.1, hold=0.8)
    g.say("each puff = BUZZ = VOICE", LX, 560, 30, PURPLE, s.t("buzz") - 0.2)
    for k in range(10):
        cv.glow(s.t("together") + 0.7 * k, p(390, 340), 0.35, 60, (250, 200, 110))
    flow([p(390, y) for y in (600, 480, 340, 200)], s.t("pressure"), s.start + s.dur - 0.8, AIR)
    close(s, p(400, 370))

    # ================= PITCH  (p14)
    s = sc["pitch"]; p = mk(14)
    new(14, s.start)
    g.say("HIGH or LOW?", LX, 140, 40, PURPLE, s.start + 0.3)
    g.say("= how FAST the cords vibrate", LX, 210, 26, PURPLE, s.t("depends") - 0.2)
    part("long, thick, loose: LOW", p(200, 370), 300, s.t("longer"), BLUE_T, 26, z=2.1, hold=1.0)
    mag(14, (600, 370), p(600, 370), s.t("stretched"), WARN, half=100, hold=1.6)
    g.label("stretched, thin: HIGH", p(600, 370), 390, st["free"] - 0.3, WARN, 26)
    g.say("many men ~100 / second", LX, 480, 28, BLUE_T, s.t("hundred") - 0.2)
    g.say("many women ~200 / second", LX, 540, 28, WARN, s.t("two") - 0.2)
    g.say("more air = LOUDER", LX, 620, 30, GREEN_T, s.t("louder") - 0.2)
    close(s, p(560, 470))

    # ================= WORDS  (p15)
    s = sc["words"]; p = mk(15)
    new(15, s.start)
    g.say("larynx = only a BUZZ", LX, 140, 32, VOICE, s.t("buzz") - 0.2)
    part("buzz starts here", p(370, 600), 220, s.t("buzz"), VOICE, 26, z=2.1, hold=0.8)
    g.say("throat, mouth, NOSE", LX, 300, 28, PURPLE, s.t("throat") - 0.2)
    part("TONGUE", p(480, 500), 360, s.t("tongue"), MAROON, 26, z=2.2, hold=0.7)
    mag(15, (555, 460), p(555, 460), s.t("teeth"), GREEN_T, half=80, hold=1.2)
    g.label("TEETH + LIPS", p(560, 470), 440, st["free"] - 0.3, GREEN_T, 26)
    g.say("+ SOFT PALATE", LX, 520, 28, BLUE_T, s.t("palate") - 0.2)
    g.say("= every WORD", LX, 590, 34, PURPLE, s.t("word") - 0.2)
    flow([p(x, y) for x, y in ((370, 600), (400, 520), (450, 440), (530, 440), (650, 430))], s.t("travels"), s.start + s.dur - 0.6, VOICE)
    close(s, p(430, 150))

    # ================= PROTECT  (p16)
    s = sc["protect"]; p = mk(16)
    new(16, s.start)
    g.say("JOB 3: PROTECT THE AIRWAY", LX, 140, 30, FOOD, s.t("job") - 0.2)
    part("true cords CLOSE", p(410, 360), 220, s.t("cords"), BLUE_T, 26, z=2.4, hold=0.9)
    part("false cords close", p(330, 280), 300, s.t("false"), MAROON, 26, z=2.2, hold=0.8)
    mag(16, (430, 150), p(430, 150), s.t("epiglottis"), GREEN_T, half=90, hold=1.4)
    g.label("EPIGLOTTIS lid", p(430, 150), 380, st["free"] - 0.3, GREEN_T, 26)
    g.say("3 LAYERS of protection", LX, 460, 28, GREEN_T, s.t("three", 2) - 0.2)
    g.say("something slips in: COUGH", LX, 530, 26, WARN, s.t("cough") - 0.2)
    g.say("lifting: cords TRAP AIR", LX, 600, 26, PURPLE, s.t("trap") - 0.2)
    for k in range(5):
        cv.glow(s.t("cough") + 0.8 * k, p(430, 100), 0.5, 60, (240, 90, 90))
    close(s, p(620, 350))

    # ================= LARYNGITIS  (p17)
    s = sc["laryngitis"]; p = mk(17)
    new(17, s.start)
    g.say("WHAT GOES WRONG?", LX, 140, 38, WARN, s.t("wrong") - 0.2)
    part("NORMAL cords", p(200, 350), 220, s.t("laryngitis"), BLUE_T, 28, z=2.0, hold=0.9)
    mag(17, (620, 350), p(620, 350), s.t("swollen"), WARN, half=110, hold=1.6)
    g.label("LARYNGITIS: swollen + red", p(620, 350), 310, st["free"] - 0.3, WARN, 26)
    g.say("voice HOARSE or gone", LX, 400, 28, MAROON, s.t("hoarse") - 0.2)
    g.say("cause: a cold / virus, overuse", LX, 470, 24, PURPLE, s.t("virus") - 0.2)
    g.say("often better in 1-2 weeks", LX, 540, 26, GREEN_T, s.t("rest") - 0.4)
    for k in range(5):
        cv.glow(s.t("swollen") + 1.1 * k, p(620, 350), 0.6, 80, (240, 100, 90))
    close(s, p(410, 345))

    # ================= NODULES  (p18)
    s = sc["nodules"]; p = mk(18)
    new(18, s.start)
    g.say("voice OVERUSED again + again", LX, 140, 28, MAROON, s.t("overused") - 0.2)
    g.say("shouting, singing hard", LX, 200, 26, MAROON, s.t("shouting") - 0.2)
    mag(18, (410, 345), p(410, 345), s.t("bumps"), WARN, half=90, hold=1.6)
    g.say("VOCAL CORD NODULES", LX, 290, 32, WARN, s.t("nodules") - 0.2)
    g.say("like CALLUSES", LX, 350, 28, PURPLE, s.t("calluses") - 0.2)
    part("gap: air LEAKS", p(410, 300), 430, s.t("leaks"), AIR, 26, z=2.4, hold=1.0)
    g.say("rough, breathy voice", LX, 510, 26, MAROON, s.t("rough") - 0.2)
    g.say("voice rest + THERAPY help", LX, 580, 26, GREEN_T, s.t("therapy") - 0.2)
    close(s, p(400, 480))

    # ================= WARNING  (back to p01)
    s = sc["warning"]; p = mk(1)
    new(1, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("hoarse > 2 weeks", LX, 180, 26, BLUE_T, s.t("hoarse") - 0.2)
    g.say("pain speaking / swallowing", LX, 225, 24, BLUE_T, s.t("hurts") - 0.2)
    g.say("coughing up BLOOD", LX, 270, 24, BLUE_T, s.t("blood") - 0.2)
    mag(1, (400, 480), p(400, 480), s.t("emergency") - 0.4, WARN, half=90, hold=1.8)
    g.say("EMERGENCY", LX, 360, 38, WARN, s.t("emergency") - 0.2)
    g.say("trouble BREATHING", LX, 420, 26, WARN, s.t("trouble") - 0.2)
    g.say("high-pitched noise breathing in", LX, 465, 24, WARN, s.t("noise") - 0.2)
    g.say("drooling, can't swallow (child!)", LX, 510, 24, WARN, s.t("drooling") - 0.2)
    g.say("call your local emergency number", LX, 600, 24, WARN, s.t("local") - 0.2)
    part("larynx", p(400, 480), 700, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, p(400, 300))

    # ================= RECAP  (p03)
    s = sc["recap"]; p = mk(3)
    new(3, s.start)
    part("THYROID shield", p(400, 300), 150, s.t("thyroid"), BLUE_T, 26, z=2.1, hold=0.8)
    part("CRICOID ring", p(400, 460), 220, s.t("cricoid"), PURPLE, 26, z=2.1, hold=0.8)
    g.say("ARYTENOIDS steer the cords", LX, 290, 24, GOLD_T, s.t("arytenoids") - 0.2)
    g.say("OPENS: breathing", LX, 350, 26, BLUE_T, s.t("opens") - 0.2)
    g.say("BUZZES: your voice", LX, 400, 26, VOICE, s.t("buzzes") - 0.2)
    g.say("CLOSES: protects lungs", LX, 450, 26, FOOD, s.t("closes") - 0.2)
    mag(3, (400, 580), p(400, 580), s.t("next"), BLUE_T, half=90, hold=1.4)
    g.say("NEXT: the TRACHEA", LX, 620, 38, PURPLE, s.t("trachea") - 0.3)
    g.say("your windpipe", LX, 690, 28, MAROON, s.t("windpipe") - 0.3)
    flow([p(400, y) for y in (120, 250, 400, 560, 680)], s.t("next"), s.start + s.dur, AIR)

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
        g.say("VOICE NERVE", LX, 200, 52, GOLD_T, 0.2)
        g.say("down in your CHEST?", LX, 300, 40, WARN, s.t("chest") - 0.3)
        s = sc["answer"]
        g.say("RECURRENT LARYNGEAL", LX, 420, 32, GOLD_T, s.t("recurrent") - 0.3)
        zoom(p(470, 620), s.t("left") - 0.6, s.t("climbs") - 0.2, 2.5)
        g.label("loops under the AORTA", p(470, 620), 520, s.t("aorta") - 0.2, WARN, 32)
        zoom(p(360, 190), s.t("climbs"), s.start + s.dur + 0.5, 2.2)
        cv.flow([p(x, y) for x, y in ((360, 190), (380, 330), (420, 480), (470, 620), (440, 560), (360, 400), (360, 220))],
                s.start, s.start + s.dur, 1.2, GOLD_T, 9, 3)
        s = sc["why"]
        g.say("moves your VOCAL CORDS", LX, 640, 34, BLUE_T, s.t("controls") - 0.3)
        g.say("damaged: HOARSE voice", LX, 720, 34, WARN, s.t("hoarse") - 0.3)
        zoom(p(360, 190), s.t("without") - 0.3, s.start + s.dur - 0.3, 2.4)
        s = sc["loop"]
        g.say("100s of times a SECOND?", LX, 820, 36, PURPLE, s.t("hundreds") - 0.3)
    else:
        p = mk(17)
        s = sc["case"]
        g.picture(shot(17), 0.0, 0.3)
        g.say("HOARSE VOICE", LX, 200, 52, WARN, 0.2)
        g.say("with a COLD?", LX, 290, 44, MAROON, s.t("cold") - 0.3)
        s = sc["answer"]
        g.say("LARYNGITIS", LX, 410, 44, WARN, s.t("laryngitis") - 0.3)
        zoom(p(200, 350), s.t("vocal") - 0.6, s.t("swollen") - 0.2, 2.1)
        zoom(p(620, 350), s.t("swollen"), s.start + s.dur + 1.0, 2.6)
        g.label("SWOLLEN + RED", p(620, 350), 500, s.t("swollen") + 0.6, WARN, 36)
        for k in range(8):
            cv.glow(s.t("swollen") + 1.0 * k, p(620, 350), 0.5, 60, (240, 90, 90))
        s = sc["why"]
        g.say("rest: 1-2 weeks", LX, 610, 32, GREEN_T, s.t("week") - 0.3)
        g.say("> 2 weeks: DOCTOR", LX, 680, 34, BLUE_T, s.t("doctor") - 0.3)
        g.say("can't breathe: EMERGENCY", LX, 750, 30, WARN, s.t("emergency") - 0.3)
        s = sc["loop"]
        zoom(p(200, 350), s.start, s.start + s.dur - 0.5, 2.0)
        g.say("a secret JELLY layer?", LX, 840, 34, PURPLE, s.t("jelly") - 0.3)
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
