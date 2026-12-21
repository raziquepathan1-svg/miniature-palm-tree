#!/usr/bin/env python3
"""Silent cinematic Reel: slow motion + virtual camera (push-in / punch-in crops) + hard angle cuts.
Usage: cinematic.py OUT.mp4  (segments are listed in SEGS below)"""
import subprocess, sys, os, tempfile
H = os.path.dirname(os.path.abspath(__file__)) + "/../hero/"
# (file, start, end, speed, zoom_start, zoom_end, centre_x, centre_y)  centre = 0..1 of the frame
SEGS = [
    ("kashmir_road.mp4",    0.0, 4.2, 1.00, 1.00, 1.10, 0.50, 0.52),   # wide, back to camera, slow push-in
    ("kashmir_road.mp4",    5.2, 7.4, 0.60, 1.55, 1.65, 0.50, 0.53),   # medium, side profile (cut hides hood change)
    ("kashmir_road.mp4",    7.6, 10.0, 0.70, 2.10, 2.30, 0.50, 0.44),  # close-up, turns to camera
    ("kashmir_balcony.mp4", 0.0, 3.2, 0.80, 1.00, 1.08, 0.50, 0.50),   # wide balcony
    ("kashmir_balcony.mp4", 3.4, 6.3, 0.70, 1.45, 1.55, 0.60, 0.52),   # medium, leaning on railing
    ("kashmir_balcony.mp4", 6.5, 10.0, 0.75, 1.05, 1.18, 0.55, 0.45),  # close-up, smile, slow push-in
]
GRADE = "eq=contrast=1.08:saturation=0.92:gamma=0.98,colorbalance=bs=0.04:bm=0.02:rh=0.02,vignette=PI/5,noise=alls=5:allf=t"

def run(c): subprocess.run(c, check=True)

def main(out):
    W = tempfile.mkdtemp(); parts = []
    for i, (f, a, b, sp, z0, z1, cx, cy) in enumerate(SEGS):
        n = round((b - a) / sp * 24)                       # output frames
        slow = f"minterpolate=fps={24/sp}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=PTS/{sp}," if sp < 1 else ""
        z = f"({z0}+({z1}-{z0})*on/{max(n-1,1)})"
        zp = (f"zoompan=z='{z}':d=1:s=1080x1920:fps=24:"
              f"x='max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))'")
        vf = f"trim={a}:{b},setpts=PTS-STARTPTS,{slow}scale=2160:3840:flags=lanczos,{zp},unsharp=5:5:0.6,{GRADE},setsar=1"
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
