"""RS9: the rib cage + breathing muscles: anatomy first, then physiology (one part per video, owner 18 Dec 2026).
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
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "rs9")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "rs9"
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
FILES = {1: "p01_hook", 2: "p02_overview", 3: "p03_rib_types", 4: "p04_sternum", 5: "p05_rib_anatomy", 6: "p06_joints", 7: "p07_external_intercostals", 8: "p08_internal_intercostals", 9: "p09_protection", 10: "p10_pump_handle", 11: "p11_bucket_handle", 12: "p12_three_directions", 13: "p13_quiet_exhale", 14: "p14_forced_exhale", 15: "p15_accessory_muscles", 16: "p16_tripod", 17: "p17_rib_fracture", 18: "p18_warning"}
EID = "rs9"
SHORT_TITLES = {1: "Why Does Your Chest Get Bigger When You Breathe In?", 2: "Why Do People Lean on Their Knees When Out of Breath?"}
SHORT_Q = {1: "Can you feel your ribs move right now?", 2: "Do you lean on your knees after running?"}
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
    MUSC = (200, 80, 90)

    # ================= HOOK + PREVIEW  (cold open: hook, quick preview, THEN the 2 s logo)
    s = sc["hook"]; p = mk(1)
    new(1, 0.0, 0.4)
    part("your RIBS move", p(530, 470), 170, s.t("ribs"), GOLD_T, 30, z=1.9, hold=0.8)
    mag(1, (545, 420), p(545, 420), s.t("pump"), BLUE_T, half=90, hold=1.2)
    g.say("PUMP HANDLE + BUCKET HANDLE", LX, 260, 30, BLUE_T, s.t("bucket") - 0.2)
    g.say("YOUR RIB CAGE", LX, 340, 46, PURPLE, s.t("explore") - 0.2)
    for n, cue, nxt, label, col in ((2, "first", mk(2)(460, 300), "1  built BONE by BONE", GOLD_T),
                                    (7, "hidden", mk(7)(420, 330), "2  the HIDDEN muscles", MUSC),
                                    (16, "knees", mk(16)(440, 280), "3  why we LEAN on our knees", OXY),
                                    (18, "warning", mk(18)(600, 480), "4  the WARNING signs", WARN)):
        new(n, s.t(cue) - 0.4)
        g.say(label, LX, 200, 38, col, s.t(cue) + 0.3)
        g.last_part = nxt
    drift(s)
    g.clear(s.start + s.dur - 0.7)

    # ================= MAP  (p02)
    s = sc["map"]; p = mk(2)
    g.auto_zoom, _az = False, g.auto_zoom
    new(2, s.start)
    g.auto_zoom = _az
    part("12 pairs of RIBS", p(240, 450), 170, s.t("twelve"), GOLD_T, 26, z=2.0, hold=0.8)
    mag(2, (460, 300), p(460, 300), s.t("sternum"), MAROON, half=90, hold=1.4)
    g.label("STERNUM (breastbone)", p(460, 300), 240, st["free"] - 0.3, MAROON, 26)
    part("THORACIC VERTEBRAE", p(460, 610), 310, s.t("vertebrae"), PURPLE, 24, z=2.2, hold=0.7)
    part("COSTAL CARTILAGE", p(370, 380), 380, s.t("cartilage"), BLUE_T, 24, z=2.4, hold=0.7)
    close(s, mk(3)(250, 300))

    # ================= RIB TYPES  (p03)
    s = sc["types"]; p = mk(3)
    new(3, s.start)
    g.say("3 kinds of RIBS", LX, 140, 34, MAROON, s.t("same") - 0.2)
    mag(3, (250, 300), p(250, 300), s.t("true"), BLUE_T, half=90, hold=1.4)
    g.label("ribs 1-7: TRUE", p(250, 300), 230, st["free"] - 0.3, BLUE_T, 26)
    part("ribs 8-10: FALSE", p(210, 540), 300, s.t("false"), GOLD_T, 26, z=2.2, hold=0.8)
    part("ribs 11-12: FLOATING", p(300, 620), 370, s.t("float"), PURPLE, 26, z=2.4, hold=0.9)
    close(s, mk(4)(420, 260))

    # ================= STERNUM  (p04)
    s = sc["sternum"]; p = mk(4)
    new(4, s.start)
    g.say("the STERNUM: 3 parts", LX, 140, 32, MAROON, s.t("sternum") - 0.2)
    part("MANUBRIUM", p(420, 170), 210, s.t("manubrium"), GOLD_T, 26, z=2.0, hold=0.6)
    part("BODY", p(420, 420), 270, s.t("long"), BLUE_T, 26, z=2.0, hold=0.6)
    part("XIPHOID process", p(420, 640), 330, s.t("xiphoid"), PURPLE, 26, z=2.3, hold=0.7)
    mag(4, (420, 262), p(420, 262), s.t("ridge"), OXY, half=80, hold=1.4)
    g.label("STERNAL ANGLE = rib 2", p(420, 262), 400, st["free"] - 0.3, OXY, 24)
    close(s, mk(5)(250, 180))

    # ================= ONE RIB  (p05)
    s = sc["rib"]; p = mk(5)
    new(5, s.start)
    g.say("ONE RIB", LX, 140, 36, MAROON, s.t("one") - 0.2)
    part("HEAD", p(140, 330), 210, s.t("head"), GOLD_T, 26, z=2.2, hold=0.6)
    part("NECK", p(200, 290), 260, s.t("neck"), BLUE_T, 24, z=2.4, hold=0.6)
    mag(5, (255, 175), p(255, 175), s.t("tubercle"), OXY, half=70, hold=1.2)
    g.label("TUBERCLE", p(255, 175), 310, st["free"] - 0.3, OXY, 26)
    part("SHAFT", p(760, 350), 370, s.t("shaft"), PURPLE, 26, z=1.9, hold=0.7)
    g.say("groove: VEIN, ARTERY, NERVE", LX, 450, 24, MUSC, s.t("groove") - 0.2)
    close(s, mk(6)(480, 370))

    # ================= JOINTS  (p06)
    s = sc["joints"]; p = mk(6)
    new(6, s.start)
    g.say("each rib meets the spine TWICE", LX, 140, 28, MAROON, s.t("twice") - 0.2)
    mag(6, (480, 370), p(480, 370), s.t("head"), BLUE_T, half=90, hold=1.4)
    g.label("HEAD + vertebral BODY", p(480, 370), 230, st["free"] - 0.3, BLUE_T, 24)
    part("TUBERCLE + side process", p(320, 370), 300, s.t("tubercle"), GOLD_T, 24, z=2.2, hold=0.8)
    g.say("gliding joints: rib SWINGS", LX, 390, 26, GREEN_T, s.t("swing") - 0.2)
    close(s, mk(7)(420, 330))

    # ================= EXTERNAL INTERCOSTALS  (p07)
    s = sc["external"]; p = mk(7)
    new(7, s.start)
    g.say("INTERCOSTAL MUSCLES", LX, 140, 34, MUSC, s.t("intercostal") - 0.2)
    mag(7, (420, 330), p(420, 330), s.t("external"), MUSC, half=100, hold=1.6)
    g.label("EXTERNAL: down + forward", p(420, 330), 230, st["free"] - 0.3, MUSC, 24)
    g.say("like hands in your POCKETS", LX, 320, 26, GOLD_T, s.t("pockets") - 0.2)
    part("they LIFT the ribs", p(450, 200), 390, s.t("lift"), GREEN_T, 26, z=2.0, hold=0.9)
    close(s, mk(8)(270, 370))

    # ================= INTERNAL INTERCOSTALS  (p08)
    s = sc["internal"]; p = mk(8)
    new(8, s.start)
    part("INTERNAL + INNERMOST", p(580, 330), 160, s.t("internal"), MUSC, 26, z=2.0, hold=0.8)
    g.say("pull ribs DOWN (forced breath out)", LX, 240, 24, PURPLE, s.t("pull") - 0.2)
    mag(8, (270, 370), p(270, 370), s.t("groove"), OXY, half=80, hold=1.6)
    g.label("VEIN, ARTERY, NERVE", p(270, 370), 320, st["free"] - 0.3, OXY, 26)
    close(s, mk(9)(520, 400))

    # ================= PROTECTION  (p09)
    s = sc["protect"]; p = mk(9)
    new(9, s.start)
    part("protects the HEART", p(520, 400), 160, s.t("heart"), OXY, 26, z=2.0, hold=0.7)
    mag(9, (300, 350), p(300, 350), s.t("lungs"), BLUE_T, half=100, hold=1.4)
    g.label("+ the LUNGS", p(300, 350), 230, st["free"] - 0.3, BLUE_T, 26)
    g.say("NOT rigid", LX, 320, 34, GOLD_T, s.t("rigid") - 0.2)
    g.say("ANATOMY done", LX, 420, 30, GREEN_T, s.t("anatomy") - 0.2)
    g.say("now: PHYSIOLOGY", LX, 480, 36, PURPLE, s.t("physiology") - 0.2)
    close(s, mk(10)(720, 250))

    # ================= PUMP HANDLE  (p10)
    s = sc["pump"]; p = mk(10)
    new(10, s.start)
    g.say("JOB 1: DEEPER", LX, 140, 36, BLUE_T, s.t("job") - 0.2)
    part("upper ribs LIFT", p(500, 210), 220, s.t("upper"), GOLD_T, 26, z=2.0, hold=0.7)
    mag(10, (720, 250), p(720, 250), s.t("sternum"), BLUE_T, half=90, hold=1.4)
    g.label("sternum UP + FORWARD", p(720, 250), 290, st["free"] - 0.3, BLUE_T, 26)
    g.say("PUMP HANDLE", LX, 380, 40, PURPLE, s.t("pump") - 0.2)
    g.say("front-to-back DEPTH", LX, 450, 28, GREEN_T, s.t("depth") - 0.2)
    close(s, mk(11)(180, 450))

    # ================= BUCKET HANDLE  (p11)
    s = sc["bucket"]; p = mk(11)
    new(11, s.start)
    g.say("JOB 2: WIDER", LX, 140, 36, GOLD_T, s.t("job") - 0.2)
    mag(11, (180, 450), p(180, 450), s.t("lower"), GOLD_T, half=100, hold=1.6)
    g.label("lower ribs swing OUT", p(180, 450), 230, st["free"] - 0.3, GOLD_T, 26)
    g.say("BUCKET HANDLE", LX, 320, 40, PURPLE, s.t("bucket") - 0.2)
    part("side-to-side WIDTH", p(750, 430), 400, s.t("width"), GREEN_T, 26, z=2.0, hold=0.8)
    close(s, mk(12)(560, 630))

    # ================= THREE DIRECTIONS  (p12)
    s = sc["three"]; p = mk(12)
    new(12, s.start)
    mag(12, (560, 630), p(560, 630), s.t("diaphragm"), BLUE_T, half=90, hold=1.4)
    g.label("DIAPHRAGM down: TALLER", p(560, 630), 160, st["free"] - 0.3, BLUE_T, 24)
    g.say("DEEPER + WIDER + TALLER", LX, 250, 32, PURPLE, s.t("deeper") - 0.2)
    part("chest gets BIGGER", p(700, 410), 320, s.t("bigger"), GOLD_T, 26, z=2.0, hold=0.7)
    g.say("pressure DROPS -> air flows IN", LX, 400, 24, GREEN_T, s.t("pressure") - 0.2)
    close(s, mk(13)(680, 180))

    # ================= QUIET EXHALE  (p13)
    s = sc["quiet"]; p = mk(13)
    new(13, s.start)
    g.say("breathing OUT at rest", LX, 140, 32, BLUE_T, s.t("breathing") - 0.2)
    part("muscles RELAX", p(520, 470), 220, s.t("relax"), GOLD_T, 26, z=1.9, hold=0.7)
    part("diaphragm rises", p(560, 600), 290, s.t("sink"), PURPLE, 24, z=2.2, hold=0.7)
    mag(13, (680, 180), p(680, 180), s.t("recoil"), BLUE_T, half=90, hold=1.4)
    g.label("lungs RECOIL: air OUT", p(680, 180), 360, st["free"] - 0.3, BLUE_T, 24)
    g.say("PASSIVE: no effort", LX, 450, 32, GREEN_T, s.t("passive") - 0.2)
    close(s, mk(14)(460, 420))

    # ================= FORCED EXHALE  (p14)
    s = sc["forced"]; p = mk(14)
    new(14, s.start)
    g.say("blowing out HARD", LX, 140, 34, WARN, s.t("hard") - 0.2)
    part("internal intercostals: ribs DOWN", p(300, 220), 230, s.t("internal"), MUSC, 22, z=2.2, hold=0.7)
    mag(14, (460, 420), p(460, 420), s.t("belly"), MUSC, half=100, hold=1.6)
    g.label("BELLY muscles tighten", p(460, 420), 300, st["free"] - 0.3, MUSC, 26)
    part("diaphragm pushed UP", p(450, 260), 380, s.t("pushing"), BLUE_T, 24, z=2.3, hold=0.8)
    close(s, mk(15)(480, 250))

    # ================= ACCESSORY  (p15)
    s = sc["accessory"]; p = mk(15)
    new(15, s.start)
    g.say("ACCESSORY MUSCLES", LX, 140, 34, MUSC, s.t("accessory") - 0.2)
    mag(15, (480, 250), p(480, 250), s.t("sternocleidomastoid"), MUSC, half=90, hold=1.4)
    g.label("STERNOCLEIDOMASTOID", p(480, 250), 230, st["free"] - 0.3, MUSC, 24)
    part("SCALENES", p(560, 320), 300, s.t("scalenes"), OXY, 26, z=2.3, hold=0.7)
    part("lift sternum + top ribs", p(470, 520), 370, s.t("top"), GOLD_T, 24, z=2.1, hold=0.8)
    close(s, mk(16)(440, 280))

    # ================= TRIPOD  (p16)
    s = sc["tripod"]; p = mk(16)
    new(16, s.start)
    g.say("why lean FORWARD?", LX, 140, 34, OXY, s.t("lean") - 0.2)
    part("hands on KNEES", p(520, 560), 220, s.t("hands"), GOLD_T, 26, z=2.0, hold=0.7)
    mag(16, (440, 280), p(440, 280), s.t("bracing"), MUSC, half=100, hold=1.6)
    g.label("shoulders STEADY", p(440, 280), 290, st["free"] - 0.3, MUSC, 26)
    g.say("neck muscles pull HARDER", LX, 370, 26, MUSC, s.t("harder") - 0.2)
    g.say("TRIPOD POSITION", LX, 440, 38, PURPLE, s.t("tripod") - 0.2)
    close(s, mk(17)(510, 420))

    # ================= FRACTURE  (p17)
    s = sc["fracture"]; p = mk(17)
    new(17, s.start)
    g.say("a BROKEN RIB", LX, 140, 36, WARN, s.t("broken") - 0.2)
    mag(17, (510, 420), p(510, 420), s.t("fall"), WARN, half=90, hold=1.6)
    g.label("fall, crash, hard blow", p(510, 420), 230, st["free"] - 0.3, WARN, 24)
    g.say("SHALLOW breaths -> lung INFECTION", LX, 320, 22, MAROON, s.t("shallow") - 0.2)
    part("heals in ~6 WEEKS", p(680, 250), 400, s.t("heal"), GREEN_T, 26, z=2.0, hold=0.9)
    close(s, mk(18)(600, 480))

    # ================= WARNING  (p18)
    s = sc["warning"]; p = mk(18)
    new(18, s.start)
    g.say("CALL YOUR DOCTOR", LX, 120, 36, BLUE_T, s.t("call") - 0.2)
    g.say("tender rib after an INJURY", LX, 175, 24, BLUE_T, s.t("tender") - 0.2)
    g.say("chest pain that keeps COMING BACK", LX, 215, 22, BLUE_T, s.t("keeps") - 0.2)
    mag(18, (600, 480), p(600, 480), s.t("emergency") - 0.4, WARN, half=80, hold=1.8)
    g.say("EMERGENCY", LX, 300, 38, WARN, s.t("emergency") - 0.2)
    g.say("TROUBLE BREATHING", LX, 355, 24, WARN, s.t("trouble") - 0.2)
    g.say("chest PAIN or PRESSURE to arm/jaw", LX, 395, 22, WARN, s.t("pressure") - 0.2)
    g.say("coughing up BLOOD", LX, 435, 24, WARN, s.t("coughing") - 0.2)
    g.say("pain after a serious ACCIDENT", LX, 475, 24, WARN, s.t("accident") - 0.2)
    g.say("call your local emergency number", LX, 550, 24, WARN, s.t("local") - 0.2)
    part("rib pain", p(490, 190), 680, s.t("doctor"), PURPLE, 24, z=2.0, hold=1.2)
    close(s, mk(2)(240, 450))

    # ================= RECAP  (p02)
    s = sc["recap"]; p = mk(2)
    new(2, s.start)
    g.say("12 pairs: 7 TRUE, 3 FALSE, 2 FLOATING", LX, 150, 24, PURPLE, s.t("twelve") - 0.2)
    g.say("INTERCOSTALS lift + lower", LX, 200, 26, MUSC, s.t("intercostal") - 0.2)
    part("PUMP + BUCKET handle", p(240, 450), 260, s.t("pump"), BLUE_T, 24, z=2.0, hold=0.8)
    g.say("hard breathing: NECK + BELLY help", LX, 330, 24, GOLD_T, s.t("neck") - 0.2)
    mag(2, (460, 300), p(460, 300), s.t("next"), PURPLE, half=110, hold=1.4)
    g.say("NEXT: THE PLEURA", LX, 560, 32, PURPLE, s.t("pleura") - 0.3)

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
        p = mk(10)
        s = sc["case"]
        g.picture(shot(10), 0.0, 0.3)
        g.say("WHY BIGGER?", LX, 200, 52, BLUE_T, 0.2)
        s = sc["answer"]
        g.say("ribs move 2 WAYS", LX, 300, 40, MAROON, s.t("two") - 0.3)
        zoom(p(500, 210), s.t("upper") - 0.3, s.t("pump") - 0.3, 2.0)
        zoom(p(720, 250), s.t("pump") - 0.3, s.start + s.dur + 0.3, 2.6)
        g.label("PUMP HANDLE", p(720, 250), 420, s.t("pump") - 0.1, BLUE_T, 32)
        s = sc["why"]
        g.picture(shot(11), s.start, 0.3)
        p = mk(11)
        zoom(p(180, 450), s.start + 0.2, s.t("deeper") - 0.2, 2.4)
        g.label("BUCKET HANDLE", p(180, 450), 620, s.t("bucket") - 0.1, GOLD_T, 32)
        g.say("DEEPER + WIDER", LX, 720, 36, GREEN_T, s.t("deeper") - 0.3)
        s = sc["loop"]
        g.say("your NECK joins in?", LX, 820, 36, WARN, s.t("neck") - 0.3)
    else:
        p = mk(16)
        s = sc["case"]
        g.picture(shot(16), 0.0, 0.3)
        g.say("WHY LEAN?", LX, 200, 52, OXY, 0.2)
        s = sc["answer"]
        g.say("TRIPOD POSITION", LX, 320, 40, PURPLE, s.t("tripod") - 0.3)
        zoom(p(520, 560), s.t("bracing") - 0.4, s.start + s.dur + 0.3, 2.2)
        g.label("arms BRACED", p(520, 560), 420, s.t("arms") - 0.2, GOLD_T, 30)
        s = sc["why"]
        zoom(p(440, 280), s.start, s.start + s.dur, 2.4)
        cv.glow(s.t("neck"), p(440, 280), 2.0, 60, (220, 110, 110))
        g.label("neck muscles pull HARDER", p(440, 280), 620, s.t("neck") - 0.3, (200, 80, 90), 28)
        s = sc["loop"]
        g.say("2 ribs NOT attached?", LX, 820, 34, WARN, s.t("ribs") - 0.3)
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
