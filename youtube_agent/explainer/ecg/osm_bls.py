"""BLS (2025 AHA Guidelines): adult, child + infant CPR, AED, choking. House style (2 Dec 2026): owner whiteboard art
(art/bls/b01-b16) + continuous camera, glows, flowing particles, magnifier insets, word-by-word captions.

    python3 osm_bls.py [stills] | short 1|2 [stills]
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
EP = Path(os.environ.get("EP_DIR", str(HERE.parent / "bls")))
OUT = Path(os.environ.get("OUT_DIR", str(HERE)))
ART = HERE.parent / "art" / "bls"
sys.path.insert(0, str(HERE.parent / "heart"))
import board as B  # noqa: E402

B.FONT[0] = B.SC
import osm_hanat as HA  # noqa: E402
import osm_brain as OB  # noqa: E402
import osm_neuron as NU  # noqa: E402
from osm_ear2 import Cine, P as P0  # noqa: E402
from osm_cell import Stage, LX  # noqa: E402

MAROON, PURPLE, BLUE_T, GOLD_T, GREEN_T = OB.MAROON, OB.PURPLE, OB.BLUE_T, OB.GOLD_T, OB.GREEN_T
LILAC = OB.LILAC
OXY, DEOXY, ELEC, WARN, AIR = (205, 40, 45), (55, 95, 200), (215, 160, 0), (200, 40, 40), (90, 160, 220)
PINK = (250, 220, 220)
FILES = {1: "b01", 2: "b02", 3: "b03", 4: "b04", 5: "b05", 6: "b06", 7: "b07", 8: "b08", 9: "b09", 10: "b10",
         11: "b11", 12: "b12", 13: "b13", 14: "b14_shock_team", 15: "b15_shock_lay", 16: "b16_infant_heel"}
CROP = {1: 46, 2: 46}            # b01/b02 carry a drawn whiteboard frame: crop it away
SHORT_TITLES = {1: "Infant CPR Just Changed", 2: "You're Pushing Too Gently"}
SHORT_Q = {1: "So what should your hands do instead?", 2: "So what are the other four mistakes?"}


def cr(n):
    return CROP.get(n, 26)


def shot(n):
    c = cr(n)
    im = Image.open(ART.parent / "acls" / "a05.jpg" if n == 17 else ART / f"{FILES[n]}.jpg").convert("RGBA")
    return im.crop((c, c, 1376 - c, 768 - c)).resize((1376, 768), Image.LANCZOS)


def mk(n):
    """point mapper for picture n: original-pixel (x, y) -> board point."""
    c = cr(n)
    return lambda x, y: P0(0, 0, (x - c) * 1376 / (1376 - 2 * c), (y - c) * 768 / (768 - 2 * c))


def push(bd, t, z, dur, cy=540):
    bd.camera(t, 1920 - 960 / z, min(max(cy, 540 / z), 1080 - 540 / z), z, dur)


def inset(g, kit, n, focus, r_px, centre, link, t, col):
    """magnifier circle: round close-up of picture n next to the part."""
    from PIL import ImageDraw as D
    im = Image.open(ART / f"{FILES[n]}.jpg").convert("RGBA")
    fx, fy, half = focus
    crop = im.crop((fx - half, fy - half, fx + half, fy + half)).resize((600, 600), Image.LANCZOS)
    m = Image.new("L", (600, 600), 0); D.Draw(m).ellipse((6, 6, 594, 594), fill=255)
    out = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); out.paste(crop, (0, 0), m)
    D.Draw(out).ellipse((6, 6, 594, 594), outline=col + (255,), width=14)
    ln = kit[2]([link, centre], t - 0.2, col, 4, 0.4, arrow=False)
    it = kit[3](out, centre[0], centre[1], w=2 * r_px, t=t, dur=0.6)
    g.labels += [ln, it]


def beat(cv, t0, t1, p, period=0.55, r=90, col=(240, 110, 110)):
    """compression rhythm: a pulse every ~0.55 s (about 110 / min)."""
    k = 0
    while t0 + period * k < t1:
        cv.glow(t0 + period * k, p, 0.3, r, col)
        k += 1


def build():
    sc, t0 = NU.load(EP)
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)

    def end(s, pt=None, z=2.2, cy=540, zz=1.06):
        push(bd, s.start + 0.5, zz, s.dur - 2.2, cy)
        g.clear(s.start + s.dur - 1.6)
        if pt is not None:
            g.focus(s.start + s.dur, pt, z, 1.6)

    def panel(y0, y1, t, col=LILAC):
        g.labels.append(g.panel(LX - 30, y0, 1900, y1, col, t - 0.3))

    # ---------------- HOOK: collapse on the street
    s = sc["hook"]; p = mk(1)
    g.picture(shot(1), 0.0, 0.4)
    g.label("HEART STOPPED", p(600, 360), 230, s.t("stopped") - 0.3, WARN, 42)
    g.say("every minute without CPR:", LX, 380, 30, MAROON, s.t("every") - 0.3)
    g.say("survival -7 to 10%", LX, 450, 44, WARN, s.t("seven") - 0.3)
    panel(560, 760, s.t("basic") - 0.3)
    g.say("BASIC LIFE SUPPORT", LX, 620, 40, PURPLE, s.t("basic") - 0.3)
    g.say("AHA 2025 Guidelines", LX, 700, 34, PURPLE, s.t("american") - 0.3)
    for k in range(6):
        cv.glow(s.start + 0.6 + 1.6 * k, p(640, 350), 0.6, 70, (240, 120, 120))
    end(s, p(560, 450), 2.4)

    # ---------------- WHY CPR WORKS (cutaway)
    s = sc["why"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("no pulse = no blood flow", LX, 110, 34, WARN, s.t("blood") - 0.3)
    g.say("brain damage: ~4-6 min", LX, 200, 36, MAROON, s.t("four") - 0.3)
    g.label("YOUR HANDS = THE PUMP", p(480, 360), 330, s.t("hands") - 0.3, OXY, 34)
    g.label("HEART squeezed", p(450, 520), 450, s.t("squeezes") - 0.3, OXY, 38)
    g.label("BREASTBONE", p(470, 420), 560, s.t("breastbone") - 0.3, PURPLE, 38)
    g.label("SPINE", p(560, 610), 660, s.t("spine") - 0.3, PURPLE, 38)
    g.say("release = heart REFILLS", LX, 780, 32, DEOXY, s.t("release") - 0.3)
    beat(cv, s.t("squeezes") - 0.2, s.start + s.dur - 1.7, p(450, 520))
    cv.flow([p(x, y) for x, y in ((470, 500), (520, 420), (580, 330), (640, 250))], s.t("pushes") - 0.2, s.start + s.dur - 1.7, 1.0, OXY, 9, 3)
    end(s, p(450, 520), 2.2, 520)

    # ---------------- CHAIN OF SURVIVAL
    s = sc["chain"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("the CHAIN OF SURVIVAL", LX, 110, 38, MAROON, s.t("chain") - 0.3)
    g.say("1 CALL early", LX, 210, 38, BLUE_T, s.t("call") - 0.3)
    g.say("2 high-quality CPR", LX, 280, 38, OXY, s.t("start") - 0.3)
    g.say("3 DEFIBRILLATOR fast", LX, 350, 38, GOLD_T, s.t("defibrillator") - 0.3)
    g.say("4 advanced care", LX, 420, 32, PURPLE, s.t("advanced") - 0.3)
    g.say("5 after-arrest care", LX, 480, 32, PURPLE, s.t("after") - 0.3)
    g.say("6 recovery", LX, 540, 32, PURPLE, s.t("recovery") - 0.3)
    panel(640, 820, s.t("first") - 0.3, PINK)
    g.say("links 1-3 = YOU", LX, 700, 44, WARN, s.t("first") - 0.3)
    g.say("before the ambulance", LX, 770, 30, WARN, s.t("ambulance") - 0.3)
    end(s, p(465, 375), 2.4)

    # ---------------- CHECK: safe + responsive
    s = sc["check"]; p = mk(2)
    g.picture(shot(2), s.start - 0.6)
    g.say("STEP 1", LX, 110, 50, MAROON, s.start + 0.3)
    g.say("scene SAFE?", LX, 200, 40, GREEN_T, s.t("safe") - 0.3)
    g.say("traffic - fire - electricity", LX, 270, 28, GREEN_T, s.t("traffic") - 0.3)
    g.label("TAP both shoulders", p(560, 460), 390, s.t("tap") - 0.3, BLUE_T, 36)
    g.label("SHOUT: are you OK?", p(505, 190), 500, s.t("shout") - 0.3, PURPLE, 36)
    panel(620, 780, s.t("unresponsive") - 0.3, PINK)
    g.say("no answer =", LX, 670, 32, WARN, s.t("unresponsive") - 0.3)
    g.say("UNRESPONSIVE", LX, 740, 44, WARN, s.t("unresponsive"))
    cv.glow(s.t("tap") - 0.2, p(560, 460), 2.0, 80, (120, 160, 240))
    end(s, p(560, 460), 2.2)

    # ---------------- CALL 911 + AED
    s = sc["call"]; p = mk(3)
    g.picture(shot(3), s.start - 0.6)
    g.say("STEP 2", LX, 110, 50, MAROON, s.start + 0.3)
    g.label("YOU: call 911", p(225, 230), 230, s.t("call") - 0.3, BLUE_T, 40)
    g.label("YOU: get the AED", p(465, 375), 350, s.t("get") - 0.3, GREEN_T, 40)
    g.say("alone? phone on SPEAKER", LX, 500, 32, PURPLE, s.t("speaker") - 0.4)
    g.say("dispatcher coaches you", LX, 570, 32, PURPLE, s.t("dispatcher") - 0.3)
    cv.glow(s.t("call") - 0.2, p(215, 225), 2.0, 70, (120, 160, 240))
    cv.glow(s.t("get") - 0.2, p(465, 375), 2.4, 110, (120, 220, 140))
    end(s, None, zz=1.05)

    # ---------------- PULSE + BREATHING
    s = sc["pulse"]; p = mk(4)
    g.picture(shot(4), s.start - 0.6)
    g.say("STEP 3", LX, 110, 50, MAROON, s.start + 0.3)
    g.label("CAROTID PULSE", p(605, 540), 230, s.t("carotid") - 0.3, OXY, 40)
    g.say("+ breathing, together", LX, 330, 32, BLUE_T, s.t("same") - 0.3)
    panel(400, 560, s.t("five") - 0.3)
    g.say("5 - 10 seconds", LX, 470, 46, PURPLE, s.t("five") - 0.3)
    g.say("GASPING = not breathing", LX, 640, 32, WARN, s.t("gasping") - 0.3)
    g.say("no breathing + no pulse", LX, 730, 32, WARN, s.t("start") - 0.6)
    g.say("= START CPR", LX, 800, 44, WARN, s.t("start") - 0.3)
    g.say("lay rescuer: no pulse check", LX, 900, 28, GREEN_T, s.t("trained") - 0.3)
    cv.glow(s.t("carotid") - 0.2, p(600, 540), 2.6, 60, (240, 120, 120))
    end(s, p(605, 540), 2.4)

    # ---------------- HAND POSITION
    s = sc["hands"]; p = mk(5)
    g.picture(shot(5), s.start - 0.6)
    g.say("where do the hands go?", LX, 110, 36, MAROON, s.start + 0.3)
    g.label("HEEL of one hand", p(480, 440), 230, s.t("heel") - 0.3, OXY, 38)
    g.label("lower half of BREASTBONE", p(470, 420), 350, s.t("lower") - 0.3, PURPLE, 30)
    g.say("other hand on top", LX, 480, 34, BLUE_T, s.t("other") - 0.3)
    g.say("lock the fingers", LX, 550, 34, BLUE_T, s.t("lock") - 0.3)
    panel(640, 820, s.t("straighten") - 0.3)
    g.say("ELBOWS straight", LX, 700, 38, PURPLE, s.t("straighten") - 0.3)
    g.say("shoulders over hands", LX, 770, 32, PURPLE, s.t("shoulders") - 0.3)
    inset(g, kit, 6, (580, 320, 140), 120, P0(0, 0, 820, 230), mk(5)(560, 330), s.t("straighten") + 0.3, OXY)
    cv.glow(s.t("heel") - 0.2, p(480, 430), 2.4, 80, (240, 120, 120))
    end(s, p(480, 420), 2.2)

    # ---------------- PUSH HARD, PUSH FAST
    s = sc["push"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("PUSH HARD + FAST", LX, 110, 44, WARN, s.start + 0.3)
    panel(170, 350, s.t("rate") - 0.3)
    g.say("RATE", LX, 220, 30, PURPLE, s.t("rate") - 0.3)
    g.say("100 - 120 / min", LX, 290, 46, PURPLE, s.t("hundred") - 0.3)
    g.label("DEPTH: 2 - 2.4 in", p(575, 470), 420, s.t("depth") - 0.3, OXY, 36)
    g.say("(5 - 6 cm)", LX, 480, 32, OXY, s.t("five") - 0.3)
    g.label("FULL RECOIL = refill", p(500, 560), 590, s.t("recoil") - 0.3, DEOXY, 34)
    panel(690, 850, s.t("pauses") - 0.3, PINK)
    g.say("pauses < 10 s", LX, 760, 44, WARN, s.t("pauses") - 0.3)
    beat(cv, s.start + 0.4, s.start + s.dur - 1.7, p(500, 560))
    cv.flow([p(x, y) for x, y in ((575, 380), (575, 450), (575, 520), (575, 580))], s.t("depth") - 0.2, s.start + s.dur - 1.7, 0.55, OXY, 9, 2)
    end(s, p(500, 560), 2.0, 520)

    # ---------------- MYTH: fear of hurting
    s = sc["myth"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("scared to hurt them?", LX, 110, 38, MAROON, s.start + 0.3)
    g.label("RIBS may crack", p(620, 560), 230, s.t("ribs") - 0.3, PURPLE, 38)
    g.say("cracked ribs HEAL", LX, 350, 40, GREEN_T, s.t("heal") - 0.3)
    g.say("a brain without blood", LX, 430, 32, WARN, s.t("brain") - 0.3)
    g.say("does NOT", LX, 490, 40, WARN, s.t("does") - 0.2)
    panel(590, 800, s.t("samaritan") - 0.3)
    g.say("GOOD SAMARITAN laws", LX, 650, 36, PURPLE, s.t("samaritan") - 0.3)
    g.say("protect helpers: all US states", LX, 720, 26, PURPLE, s.t("protect") - 0.3)
    g.say("something > nothing", LX, 880, 40, MAROON, s.t("something") - 0.3)
    end(s, None, zz=1.08, cy=480)

    # ---------------- BREATHS 30:2
    s = sc["breaths"]; p = mk(7)
    g.picture(shot(7), s.start - 0.6)
    panel(70, 250, s.start + 0.3)
    g.say("30 : 2", LX + 40, 160, 80, PURPLE, s.start + 0.3)
    g.label("HEAD TILT - CHIN LIFT", p(640, 400), 330, s.t("tilt") - 0.3, BLUE_T, 32)
    g.label("1 s breath, CHEST RISES", p(400, 540), 450, s.t("rise") - 0.3, AIR, 30)
    g.say("then back to compressions", LX, 570, 30, OXY, s.t("straight") - 0.3)
    panel(670, 850, s.t("hands") - 0.3, PINK)
    g.say("untrained? HANDS-ONLY", LX, 730, 36, WARN, s.t("hands") - 0.3)
    g.say("still saves lives", LX, 800, 32, WARN, s.t("saves") - 0.3)
    cv.flow([p(x, y) for x, y in ((690, 330), (620, 420), (540, 460), (460, 500), (400, 560))], s.t("give", 2) - 0.2, s.t("straight"), 1.4, AIR, 9, 3)
    end(s, p(400, 540), 2.2)

    # ---------------- RESCUE BREATHING (pulse, no breathing)
    s = sc["rescue"]; p = mk(7)
    g.say("PULSE but NOT breathing", LX, 110, 34, MAROON, s.t("pulse") - 0.3)
    g.say("no compressions", LX, 200, 36, WARN, s.t("compressions") - 0.3)
    panel(270, 450, s.t("six") - 0.5)
    g.say("1 breath", LX, 330, 40, AIR, s.t("one") - 0.3)
    g.say("every 6 seconds", LX, 400, 40, AIR, s.t("six") - 0.3)
    g.say("re-check pulse ~2 min", LX, 520, 32, PURPLE, s.t("check") - 0.3)
    g.say("pulse gone = CPR", LX, 600, 36, WARN, s.t("disappears") - 0.3)
    panel(690, 870, s.t("opioid") - 0.3)
    g.say("opioid overdose?", LX, 750, 34, GREEN_T, s.t("opioid") - 0.3)
    g.say("NALOXONE nose spray", LX, 820, 34, GREEN_T, s.t("naloxone") - 0.3)
    k = 0
    while s.start + 0.8 + 3.0 * k < s.start + s.dur - 2:
        t = s.start + 0.8 + 3.0 * k
        cv.flow([p(x, y) for x, y in ((690, 330), (560, 450), (460, 500), (400, 560))], t, t + 1.4, 1.4, AIR, 9, 2)
        k += 1
    end(s, p(560, 450), 2.0)

    # ---------------- AED PADS
    s = sc["aed"]; p = mk(8)
    g.picture(shot(8), s.start - 0.6)
    g.say("AED: turn it ON", LX, 110, 42, GREEN_T, s.t("turn") - 0.3)
    g.say("follow the VOICE", LX, 190, 36, GREEN_T, s.t("voice") - 0.3)
    g.say("bare chest + dry", LX, 270, 34, PURPLE, s.t("bare") - 0.3)
    g.label("PAD 1: below R collarbone", p(330, 270), 390, s.t("right") - 0.3, BLUE_T, 30)
    g.label("PAD 2: left side, below armpit", p(610, 490), 500, s.t("armpit") - 0.3, BLUE_T, 26)
    g.label("HEART in the path", p(490, 360), 620, s.t("heart") - 0.3, OXY, 34)
    cv.flow([p(x, y) for x, y in ((330, 290), (420, 340), (500, 400), (600, 470))], s.t("path") - 0.3, s.start + s.dur - 1.7, 0.7, ELEC, 10, 3)
    end(s, p(490, 380), 2.0)

    # ---------------- AED SPECIAL CASES
    s = sc["aedx"]; p = mk(8)
    g.say("AED: special cases", LX, 110, 40, GREEN_T, s.start + 0.3)
    g.say("WET: dry chest, out of water", LX, 210, 28, BLUE_T, s.t("wet") - 0.3)
    g.say("PATCH: peel off + wipe", LX, 290, 30, PURPLE, s.t("patch") - 0.3)
    g.label("PACEMAKER: pad beside it", p(360, 250), 380, s.t("pacemaker") - 0.3, WARN, 28)
    panel(480, 700, s.t("eight") - 0.3)
    g.say("child < 8: CHILD PADS", LX, 540, 32, OXY, s.t("eight") - 0.3)
    g.say("none? adult pads OK", LX, 610, 32, OXY, s.t("adult") - 0.3)
    g.say("pads must NOT touch", LX, 760, 32, WARN, s.t("touch") - 0.3)
    g.say("front + back works", LX, 830, 32, WARN, s.t("front") - 0.3)
    end(s, p(490, 380), 2.0)

    # ---------------- SHOCK
    s = sc["shock"]; p = mk(15)
    g.picture(shot(15), s.start - 0.6)
    g.say("AED ANALYZES", LX, 110, 40, GREEN_T, s.t("analyzes") - 0.3)
    g.label("EVERYONE CLEAR!", p(640, 260), 230, s.t("clear") - 0.3, WARN, 40)
    g.label("nobody touching", p(860, 230), 340, s.t("nobody") - 0.3, WARN, 34)
    g.say("press SHOCK", LX, 450, 42, ELEC, s.t("press") - 0.3)
    panel(560, 760, s.t("immediately") - 0.4)
    g.say("NO pulse check", LX, 620, 34, PURPLE, s.t("pulse") - 0.3)
    g.say("CPR again: 2 min", LX, 700, 40, PURPLE, s.t("immediately") - 0.3)
    cv.glow(s.t("press"), p(450, 520), 0.8, 160, (255, 230, 90))
    cv.flow([p(x, y) for x, y in ((270, 620), (360, 600), (440, 540))], s.t("press") - 0.2, s.t("press") + 1.2, 0.5, ELEC, 10, 3)
    end(s, p(450, 530), 2.2)

    # ---------------- IN HOSPITAL
    s = sc["ward"]; p = mk(17)
    g.picture(shot(17), s.start - 0.6)
    g.say("IN HOSPITAL: same rules", LX, 110, 34, MAROON, s.t("hospital") - 0.3)
    g.say("1 compressions", LX, 210, 34, OXY, s.t("compressions") - 0.3)
    g.say("2 call the CODE", LX, 280, 34, BLUE_T, s.t("code") - 0.3)
    g.label("3 DEFIBRILLATOR", p(250, 330), 350, s.t("defibrillator") - 0.3, GOLD_T, 34)
    g.label("I'M CLEAR - YOU'RE CLEAR", p(560, 300), 500, s.t("calls") - 0.2, WARN, 28)
    g.say("hands OFF patient + bed", LX, 620, 30, WARN, s.t("every", 2) - 0.3)
    cv.glow(s.t("defibrillator") - 0.2, p(250, 330), 2.4, 90, (255, 230, 90))
    end(s, p(560, 300), 2.0)

    # ---------------- TEAM SWITCH
    s = sc["team"]; p = mk(9)
    g.picture(shot(9), s.start - 0.6)
    g.say("CPR is EXHAUSTING", LX, 110, 40, WARN, s.t("exhausting") - 0.3)
    g.say("weaker within ~2 min", LX, 190, 34, WARN, s.t("weaker") - 0.3)
    g.label("RESCUER 1", p(380, 230), 300, s.t("rescuers") - 0.3, BLUE_T, 38)
    g.label("RESCUER 2", p(580, 230), 400, s.t("rescuers") + 0.4, PURPLE, 38)
    panel(500, 680, s.t("switch") - 0.3)
    g.say("SWITCH every 2 min", LX, 560, 38, PURPLE, s.t("switch") - 0.3)
    g.say("(~5 cycles of 30:2)", LX, 630, 30, PURPLE, s.t("cycles") - 0.3)
    g.say("switch in < 5 s", LX, 760, 40, WARN, s.t("under") - 0.3)
    beat(cv, s.start + 0.5, s.start + s.dur - 1.7, p(520, 520), r=80)
    end(s, p(520, 520), 2.2)

    # ---------------- 5 MISTAKES
    s = sc["mistakes"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("5 common MISTAKES", LX, 110, 42, WARN, s.start + 0.3)
    g.say("1 too slow / too fast", LX, 210, 32, MAROON, s.t("slowly") - 0.3)
    g.say("2 too shallow", LX, 280, 32, MAROON, s.t("shallow") - 0.3)
    g.label("3 LEANING", p(580, 330), 350, s.t("leaning") - 0.3, MAROON, 32)
    g.say("4 long pauses", LX, 420, 32, MAROON, s.t("long") - 0.3)
    g.say("5 breaths too big / fast", LX, 490, 32, MAROON, s.t("big") - 0.3)
    g.say("= air into the STOMACH", LX, 560, 30, WARN, s.t("stomach") - 0.3)
    panel(660, 820, s.t("fix") - 0.3)
    g.say("fix them = HIGH-QUALITY CPR", LX, 740, 28, GREEN_T, s.t("fix") - 0.3)
    end(s, p(580, 330), 2.2)

    # ---------------- CHILD
    s = sc["child"]; p = mk(10)
    g.picture(shot(10), s.start - 0.6)
    g.say("CHILD: 1 yr to puberty", LX, 110, 36, MAROON, s.t("children") - 0.3)
    g.label("~2 in (1/3 chest depth)", p(600, 520), 230, s.t("two") - 0.3, OXY, 30)
    g.say("1 or 2 hands", LX, 340, 36, BLUE_T, s.t("hand") - 0.3)
    panel(420, 620, s.t("thirty") - 0.3)
    g.say("1 rescuer  30 : 2", LX, 480, 36, PURPLE, s.t("thirty") - 0.3)
    g.say("2 rescuers  15 : 2", LX, 560, 36, PURPLE, s.t("fifteen") - 0.3)
    g.say("(breathing problem)", LX, 670, 30, AIR, s.t("breathing") - 0.3)
    g.say("alone, no phone:", LX, 770, 30, WARN, s.t("alone") - 0.3)
    g.say("2 min CPR, then call", LX, 830, 34, WARN, s.t("first") - 0.3)
    beat(cv, s.start + 0.5, s.start + s.dur - 1.7, p(600, 520), r=70)
    end(s, p(600, 520), 2.2)

    # ---------------- INFANT
    s = sc["infant"]; p = mk(16)
    g.picture(shot(16), s.start - 0.6)
    g.say("INFANT: under 1 year", LX, 110, 38, MAROON, s.start + 0.3)
    g.label("~1.5 in (4 cm)", p(510, 380), 230, s.t("one", 2) - 0.3, OXY, 36)
    panel(330, 530, s.t("update") - 0.3, PINK)
    g.say("2025 UPDATE", LX, 390, 40, WARN, s.t("update") - 0.3)
    g.say("2-finger: NO LONGER", LX, 460, 32, WARN, s.t("finger") - 0.3)
    g.label("HEEL of 1 hand", p(500, 360), 610, s.t("heel") - 0.3, GREEN_T, 36)
    g.say("or 2-THUMB encircling", LX, 700, 32, GREEN_T, s.t("thumb") - 0.3)
    g.say("pulse: BRACHIAL (upper arm)", LX, 820, 28, PURPLE, s.t("brachial") - 0.3)
    beat(cv, s.t("heel") - 0.2, s.start + s.dur - 1.7, p(500, 400), r=60)
    end(s, p(500, 380), 2.2)

    # ---------------- ADULT CHOKING
    s = sc["choke"]; p = mk(13)
    g.picture(shot(13), s.start - 0.6)
    g.say("CHOKING: can't speak,", LX, 110, 34, WARN, s.t("speak") - 0.3)
    g.say("cough or breathe", LX, 170, 34, WARN, s.t("cough") - 0.3)
    g.label("5 BACK BLOWS", p(330, 300), 290, s.t("back") - 0.3, BLUE_T, 40)
    g.label("5 ABDOMINAL THRUSTS", p(760, 470), 400, s.t("abdominal") - 0.3, OXY, 32)
    g.say("repeat 5 + 5", LX, 500, 40, PURPLE, s.t("repeating") - 0.3)
    panel(590, 800, s.t("unresponsive") - 0.3, PINK)
    g.say("unresponsive?", LX, 650, 34, WARN, s.t("unresponsive") - 0.3)
    g.say("911 + start CPR", LX, 720, 38, WARN, s.t("start") - 0.3)
    g.say("look in mouth before breaths", LX, 860, 26, MAROON, s.t("look") - 0.3)
    cv.glow(s.t("back") - 0.2, p(330, 320), 2.0, 70, (120, 160, 240))
    cv.glow(s.t("abdominal") - 0.2, p(760, 470), 2.0, 70, (240, 120, 120))
    end(s, p(760, 470), 2.0)

    # ---------------- INFANT CHOKING
    s = sc["baby"]; p = mk(12)
    g.picture(shot(12), s.start - 0.6)
    g.say("INFANT: NO abdominal thrusts", LX, 110, 28, WARN, s.start + 0.3)
    g.label("face down, head LOWER", p(600, 560), 230, s.t("face") - 0.3, PURPLE, 30)
    g.label("5 BACK BLOWS", p(520, 380), 350, s.t("back") - 0.3, BLUE_T, 40)
    g.say("turn face up:", LX, 470, 32, OXY, s.t("turn") - 0.3)
    g.say("5 CHEST THRUSTS", LX, 540, 40, OXY, s.t("chest") - 0.3)
    g.say("heel of 1 hand", LX, 610, 30, OXY, s.t("heel", 2) - 0.3)
    g.say("unresponsive = infant CPR", LX, 740, 30, WARN, s.t("unresponsive") - 0.3)
    cv.glow(s.t("back") - 0.2, p(520, 380), 2.0, 70, (120, 160, 240))
    end(s, None, zz=1.07)

    # ---------------- RECAP
    s = sc["recap"]; p = mk(6)
    g.picture(shot(6), s.start - 0.6)
    g.say("CHECK - CALL - COMPRESS", LX, 110, 34, MAROON, s.t("check") - 0.3)
    g.say("100-120 / min", LX, 190, 36, PURPLE, s.t("hundred") - 0.3)
    g.say("2+ in deep (adults)", LX, 250, 34, OXY, s.t("least") - 0.3)
    g.say("full recoil, short pauses", LX, 310, 30, DEOXY, s.t("recoil") - 0.3)
    g.say("30 : 2", LX, 380, 40, PURPLE, s.t("thirty") - 0.3)
    g.say("AED ASAP, CPR after shock", LX, 450, 30, GOLD_T, s.t("aed") - 0.3)
    panel(530, 700, s.t("collapses") - 0.3, PINK)
    g.say("collapse / not breathing:", LX, 580, 30, WARN, s.t("collapses") - 0.3)
    g.say("CALL 911 NOW", LX, 650, 42, WARN, s.t("nine") - 0.3)
    tn = s.t("next") - 0.6
    panel(760, 940, tn)
    g.say("next: ACLS - what the", LX, 820, 32, PURPLE, tn)
    g.say("HOSPITAL TEAM does", LX, 890, 36, PURPLE, s.t("hospital") - 0.4)
    beat(cv, s.start + 0.5, s.start + s.dur - 1.7, p(500, 560), r=70)
    g.drift(s, 0.8, 0.5)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def build_short(n):
    sc, t0 = NU.load(EP / f"short{n}")
    bd = B.Board(1, 1)
    pops = []
    kit = HA.kit(bd, pops)
    cv = Cine(bd)
    g = Stage(bd, kit, cv)
    bd.camera(0, 960, 540, 1.0, 0.1)
    if n == 1:
        p = mk(16)
        s = sc["case"]
        g.picture(shot(16), 0.0, 0.3)
        g.say("2-FINGER infant CPR?", LX, 260, 40, WARN, s.t("two") - 0.3)
        g.say("2025: CHANGED", LX, 360, 48, WARN, s.t("changed") - 0.4)
        s = sc["turn"]
        g.say("not deep enough", LX, 520, 40, MAROON, s.t("deep") - 0.4)
        g.say("hands = ?", LX, 660, 56, GOLD_T, s.t("hands") - 0.4)
        beat(cv, 0.4, t0, p(500, 400), r=60)
        push(bd, 0.5, 1.1, t0 - 1, 480)
    else:
        p = mk(6)
        s = sc["case"]
        g.picture(shot(6), 0.0, 0.3)
        g.say("too GENTLE", LX, 260, 54, WARN, s.t("gently") - 0.4)
        beat(cv, 0.4, t0, p(500, 560))
        s = sc["twist"]
        g.say("2+ inches deep", LX, 420, 46, OXY, s.t("two") - 0.3)
        g.say("then FULL recoil", LX, 500, 40, DEOXY, s.t("back") - 0.3)
        s = sc["clue"]
        g.say("4 more mistakes?", LX, 640, 46, GOLD_T, s.t("four") - 0.5)
        g.focus(s.start + s.dur, p(500, 560), 1.4, s.dur)

    bd.fx.append(cv.fx)
    bd.total = t0
    bd.pops = pops
    return bd, sc


def make_short(n):
    import package as Pk
    import bridge
    bd, sc = build_short(n)
    board = NU.render_board(bd, sc, f"bls_story{n}")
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
    ov = OUT / f"bls_story{n}_overlay.png"
    top.save(ov)
    sh = OUT / f"bls_short{n}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(board), "-i", str(ov), "-filter_complex",
                    "color=white:s=1080x1920:r=30[bg];[0:v]scale=1080:608[v];[bg][v]overlay=0:656:shortest=1[b];[b][1:v]overlay=0:0",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(sh)], check=True)
    bridge.QUESTIONS["bls"] = [SHORT_Q[1], SHORT_Q[2]]
    bridge.add_bridge(sh, "bls", n - 1)
    print("done ->", sh)


if __name__ == "__main__":
    a = sys.argv[1:] or ["video"]
    if a[0] == "stills":
        bd, sc = build()
        for v in sc.values():
            bd.frame(round(v.start + v.dur * 0.82, 1)).save(OUT / f"bls_{v.id}.png")
    elif a[0] == "short":
        if len(a) > 2 and a[2] == "stills":
            bd, sc = build_short(int(a[1]))
            for v in sc.values():
                bd.frame(round(v.start + v.dur * 0.85, 1)).save(OUT / f"bls_short{a[1]}_{v.id}.png")
        else:
            make_short(int(a[1]))
    else:
        bd, sc = build()
        f = NU.render_board(bd, sc, "bls", intro=True)
        import captions
        captions.burn(f, OUT / "final_bls.mp4", EP)
        print("done ->", OUT / "final_bls.mp4")
