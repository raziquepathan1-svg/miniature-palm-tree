"""Sample: reference-style cinematic (dark 3D glass body, continuous push-in, glowing particle flow,
neon pointer labels, magnifier inset, word-by-word captions, zoom-through)."""
import math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = Path(__file__).resolve().parent
ROOT = Path("/tmp/claude-0/-home-user-miniature-palm-tree/fd2a766b-3b0e-565b-bca7-71c7c642aa3a/scratchpad/main")
ART = ROOT / "youtube_agent/explainer/art"
sys.path.insert(0, str(ROOT))
W, H, FPS = 1920, 1080, 30
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F = lambda s: ImageFont.truetype(FB, s)
SRC = {k: Image.open(ART / p).convert("RGB") for k, p in
       {"loops": "heart2/thumbB.jpg", "spark": "heart2/thumbA.jpg", "cells": "blood/thumbA.jpg"}.items()}

LINES = ["Every minute, your heart sends blood around two loops, one to your lungs, and one to your whole body.",
         "And every beat starts from one tiny spark, the sinoatrial node.",
         "Each beat pushes red blood cells, carrying oxygen to every part of you."]

def voice():
    from youtube_agent import voice as V
    segs, durs = [], []
    for s in LINES:
        a, sr = V.synthesize(s, "am_michael", 1.1)
        a = np.concatenate([np.zeros(int(.2 * sr)), a, np.zeros(int(.35 * sr))]); segs.append(a); durs.append(len(a) / sr)
    a = np.concatenate(segs); pcm = (np.clip(a, -1, 1) * 32767).astype("<i2")
    with wave.open(str(D / "vo.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    return durs

def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def view(img, cx, cy, z):
    """crop image around (cx,cy) at zoom z (1 = whole width) -> W x H"""
    iw, ih = img.size; vw = iw / z; vh = vw * H / W
    cx = min(max(cx, vw / 2), iw - vw / 2); cy = min(max(cy, vh / 2), ih - vh / 2)
    box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    return img.transform((W, H), Image.EXTENT, box, Image.BICUBIC), box

def to_screen(box, p):
    return ((p[0] - box[0]) / (box[2] - box[0]) * W, (p[1] - box[1]) / (box[3] - box[1]) * H)

def path_pts(name, n):
    if name == "red":
        return [(435 + 175 * math.cos(a), 520 + 160 * math.sin(a)) for a in np.linspace(-1.9, -1.9 + 2 * math.pi, n)]
    P = [(330, 260), (300, 200), (305, 120), (380, 80), (470, 75), (545, 100), (590, 180), (600, 260), (570, 320), (480, 335), (420, 322)]
    out = []
    for i in range(n):
        u = i / (n - 1) * (len(P) - 1); k = min(int(u), len(P) - 2); f = u - k
        out.append((P[k][0] * (1 - f) + P[k + 1][0] * f, P[k][1] * (1 - f) + P[k + 1][1] * f))
    return out

PATH = {"red": path_pts("red", 400), "blue": path_pts("blue", 400)}

def particles(draw, box, t, name, col, n=14, speed=0.09):
    pts = PATH[name]
    for i in range(n):
        u = (i / n + t * speed) % 1
        x, y = to_screen(box, pts[int(u * (len(pts) - 1))])
        r = 7
        draw.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))

def glow_layer(layer, rad=14):
    g = layer.filter(ImageFilter.GaussianBlur(rad))
    return Image.alpha_composite(g, layer)

def label(img, t, t0, text, pt, ty, col):
    if t < t0: return
    k = ease((t - t0) / 0.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tx = 1340
    ex = tx - 20 + (pt[0] - (tx - 20)) * k; ey = ty + (pt[1] - ty) * k
    d.line([(tx - 20, ty), (ex, ey)], fill=col + (255,), width=4)
    if k > 0.95:
        d.ellipse((pt[0] - 10, pt[1] - 10, pt[0] + 10, pt[1] + 10), outline=col + (255,), width=4)
        d.ellipse((pt[0] - 4, pt[1] - 4, pt[0] + 4, pt[1] + 4), fill=(255, 255, 255, 255))
    a = int(255 * ease((t - t0 - 0.2) / 0.4))
    d.text((tx, ty), text, font=F(46), fill=(255, 255, 255, a), anchor="lm", stroke_width=2, stroke_fill=col + (a,))
    img.alpha_composite(glow_layer(lay, 10))

def caption(img, t, t0, dur, text):
    words = text.split(); n = len(words)
    if not (t0 + 0.2 <= t < t0 + dur): return
    sp = dur - 0.55; i = min(int((t - t0 - 0.2) / sp * n), n - 1)
    g0 = (i // 4) * 4; grp = words[g0:g0 + 4]
    d = ImageDraw.Draw(img); f = F(60)
    widths = [d.textlength(w + " ", font=f) for w in grp]; x = W / 2 - sum(widths) / 2
    for j, w in enumerate(grp):
        d.text((x, 960), w, font=f, fill=(255, 210, 70) if g0 + j == i else (255, 255, 255), anchor="ls", stroke_width=5, stroke_fill=(0, 0, 0))
        x += widths[j]


def inset(img, t, t0, src, centre, r, focus, z, link):
    if t < t0: return
    k = ease((t - t0) / 0.7); rr = int(r * k)
    if rr < 4: return
    sub, _ = view(src, focus[0], focus[1], z)
    sub = sub.crop(((W - H) // 2, 0, (W + H) // 2, H)).resize((2 * rr, 2 * rr), Image.LANCZOS)
    m = Image.new("L", (2 * rr, 2 * rr), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=255)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([link, centre], fill=(255, 140, 80, 220), width=3)
    lay.paste(sub, (int(centre[0] - rr), int(centre[1] - rr)), m)
    d.ellipse((centre[0] - rr, centre[1] - rr, centre[0] + rr, centre[1] + rr), outline=(255, 150, 90, 255), width=6)
    img.alpha_composite(glow_layer(lay, 8))

def main():
    d1, d2, d3 = voice()
    T1, T2 = d1, d1 + d2; TOT = d1 + d2 + d3 + 0.6
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-i", str(D / "vo.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-af", "apad", "-t", f"{TOT:.2f}", str(D / "sample_cinematic.mp4")], stdin=subprocess.PIPE)
    for fi in range(int(TOT * FPS)):
        t = fi / FPS
        if t < T1 - 1.4:                                    # loops: slow push-in + flowing blood
            u = t / (T1 - 1.4); z = 1.0 + 0.18 * ease(u)
            fr, box = view(SRC["loops"], 450 - 40 * ease(u), 384, z); fr = fr.convert("RGBA")
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            particles(d, box, t, "blue", (120, 200, 255)); particles(d, box, t, "red", (255, 90, 80))
            fr.alpha_composite(glow_layer(lay, 9))
            label(fr, t, 0.8, "HEART", to_screen(box, (360, 410)), 330, (255, 120, 90))
            label(fr, t, d1 * 0.55, "LUNGS", to_screen(box, (440, 200)), 450, (120, 200, 255))
            label(fr, t, d1 * 0.75, "WHOLE BODY", to_screen(box, (385, 520)), 570, (255, 90, 80))
        elif t < T1 + 0.4:                                  # zoom-through into the heart, dissolve to the spark
            u = (t - (T1 - 1.4)) / 1.8; z = 1.18 + 3.2 * ease(u) ** 1.6
            fr, box = view(SRC["loops"], 360 + 10 * u, 384 + 10 * u, z); fr = fr.convert("RGBA")
            b, _ = view(SRC["spark"], 330, 400, 1.6 - 0.35 * ease(u)); b = b.convert("RGBA")
            fr = Image.blend(fr, b, ease((u - 0.45) / 0.55))
        elif t < T2 + 0.3:                                  # spark: SA node pulses, push in
            u = (t - (T1 + 0.4)) / (T2 + 0.3 - T1 - 0.4); z = 1.25 + 0.25 * ease(u)
            fr, box = view(SRC["spark"], 330 - 60 * ease(u), 380, z); fr = fr.convert("RGBA")
            sa = to_screen(box, (232, 348)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            p = (math.sin(t * 7) + 1) / 2; r = 18 + 22 * p
            d.ellipse((sa[0] - r, sa[1] - r, sa[0] + r, sa[1] + r), fill=(255, 230, 120, int(120 + 100 * p)))
            fr.alpha_composite(glow_layer(lay, 25))
            label(fr, t, T1 + 1.2, "SA NODE", sa, 330, (255, 210, 70))
            label(fr, t, T1 + 1.9, "(natural pacemaker)", sa, 400, (255, 210, 70))
        else:                                               # magnifier inset, then dive into it
            u = (t - (T2 + 0.3)) / (TOT - T2 - 0.3)
            if u < 0.45:
                fr, box = view(SRC["spark"], 270, 380, 1.5 + 0.1 * u); fr = fr.convert("RGBA")
                inset(fr, t, T2 + 0.4, SRC["cells"], (1120, 330), 230, (360, 400), 1.6, to_screen(box, (330, 300)))
            else:
                v = ease((u - 0.45) / 0.55)
                fr, box = view(SRC["cells"], 365, 400, 1.6 + 0.8 * v); fr = fr.convert("RGBA")
                label(fr, t, T2 + 0.3 + 0.55 * (TOT - T2 - 0.3), "RED BLOOD CELL", to_screen(box, (370, 400)), 330, (255, 90, 80))
                label(fr, t, T2 + 0.3 + 0.7 * (TOT - T2 - 0.3), "carries OXYGEN", to_screen(box, (370, 400)), 400, (255, 90, 80))
        caption(fr, t, 0, d1, LINES[0]); caption(fr, t, T1, d2, LINES[1]); caption(fr, t, T2, d3, LINES[2])
        proc.stdin.write(fr.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait(); print("ok", TOT)

if __name__ == "__main__":
    main()
