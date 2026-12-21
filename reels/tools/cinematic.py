#!/usr/bin/env python3
"""Silent cinematic Reel: slow motion + virtual camera (push-in / punch-in crops) + hard angle cuts.
Usage: cinematic.py OUT.mp4  (segments are listed in SEGS below)"""
import subprocess, sys, os, tempfile
H = os.path.dirname(os.path.abspath(__file__)) + "/../hero/"
# (file, start, end, speed, zoom_start, zoom_end, (cx_start, cx_end), (cy_start, cy_end))  centre = 0..1 of the frame
# Intercut edit: road and balcony shots alternate, slow motion, slow push-ins and side pans, ends serious (no smile).
SEGS = [
    ("kashmir_road.mp4",    0.0, 2.4, 0.80, 1.00, 1.10, (0.50, 0.50), (0.52, 0.50)),  # road wide, back to camera
    ("kashmir_balcony.mp4", 0.0, 1.8, 0.70, 1.18, 1.18, (0.42, 0.58), (0.50, 0.50)),  # balcony wide, slow side pan
    ("kashmir_road.mp4",    5.2, 6.6, 0.60, 1.55, 1.65, (0.48, 0.52), (0.52, 0.52)),  # road medium, side profile
    ("kashmir_balcony.mp4", 3.4, 5.0, 0.65, 1.45, 1.58, (0.60, 0.60), (0.52, 0.50)),  # balcony medium, leaning
    ("kashmir_road.mp4",    1.0, 2.6, 0.70, 2.30, 2.45, (0.50, 0.50), (0.80, 0.78)),  # road detail: boots in snow
    ("kashmir_balcony.mp4", 5.0, 6.8, 0.60, 1.22, 1.32, (0.55, 0.55), (0.38, 0.36)),  # balcony close-up, serious profile
    ("kashmir_road.mp4",    8.4, 10.0, 0.60, 2.00, 2.30, (0.50, 0.50), (0.40, 0.38)), # road close-up, serious look to camera (end)
]
BARS = 170   # cinematic letterbox bars (px, top and bottom)
GRADE = "eq=contrast=1.08:saturation=0.92:gamma=0.98,colorbalance=bs=0.04:bm=0.02:rh=0.02,vignette=PI/5,noise=alls=5:allf=t"

def run(c): subprocess.run(c, check=True)

def main(out):
    W = tempfile.mkdtemp(); parts = []
    for i, (f, a, b, sp, z0, z1, (cx0, cx1), (cy0, cy1)) in enumerate(SEGS):
        n = round((b - a) / sp * 24)                       # output frames
        slow = f"minterpolate=fps={24/sp}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=PTS/{sp}," if sp < 1 else ""
        k = f"(on/{max(n-1,1)})"
        z = f"({z0}+({z1}-{z0})*{k})"
        cx, cy = f"({cx0}+({cx1}-{cx0})*{k})", f"({cy0}+({cy1}-{cy0})*{k})"
        zp = (f"zoompan=z='{z}':d=1:s=1080x1920:fps=24:"
              f"x='max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))'")
        vf = f"trim={a}:{b},setpts=PTS-STARTPTS,{slow}scale=2160:3840:flags=lanczos,{zp},unsharp=5:5:0.6,{GRADE},drawbox=y=0:w=iw:h={BARS}:c=black:t=fill,drawbox=y=ih-{BARS}:w=iw:h={BARS}:c=black:t=fill,setsar=1"
        if i == 0:
            vf += ",fade=in:st=0:d=0.5"
        p = f"{W}/p{i}.mp4"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", H + f, "-vf", vf, "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", p])
        parts.append(p)
    open(f"{W}/l.txt", "w").write("".join(f"file {p}\n" for p in parts))
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/l.txt",
         "-c", "copy", "-an", "-movflags", "+faststart", out])
    subprocess.run(["rm", "-rf", W])

if __name__ == "__main__":
    main(sys.argv[1])
