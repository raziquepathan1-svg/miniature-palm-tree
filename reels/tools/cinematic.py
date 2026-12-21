#!/usr/bin/env python3
"""Silent cinematic Reel: slow motion + virtual camera (push-in / punch-in crops) + hard angle cuts.
Usage: cinematic.py OUT.mp4  (segments are listed in SEGS below)"""
import subprocess, sys, os, tempfile
H = os.path.dirname(os.path.abspath(__file__)) + "/../hero/"
# (file, start, end, speed, zoom_start, zoom_end, (cx_start, cx_end), (cy_start, cy_end))  centre = 0..1 of the frame
# Full-screen intercut edit (user, Dec 21): no bars, gentle zoom only (never crop the head), ~3s shots,
# road and balcony alternate, slow motion, ends on a serious look (no smile).
SEGS = [
    ("kashmir_road.mp4",    0.0, 2.4, 0.80, 1.00, 1.05, (0.50, 0.50), (0.52, 0.52)),  # road, back to camera
    ("kashmir_balcony.mp4", 0.0, 2.0, 0.70, 1.00, 1.06, (0.48, 0.52), (0.52, 0.52)),  # balcony wide, slow drift
    ("kashmir_road.mp4",    5.2, 6.8, 0.60, 1.08, 1.14, (0.49, 0.51), (0.55, 0.55)),  # road, side profile
    ("kashmir_balcony.mp4", 3.4, 5.0, 0.65, 1.00, 1.05, (0.52, 0.52), (0.52, 0.52)),  # balcony, leaning on railing
    ("kashmir_balcony.mp4", 5.0, 6.9, 0.65, 1.00, 1.06, (0.50, 0.50), (0.50, 0.50)),  # balcony, serious profile
    ("kashmir_road.mp4",    7.4, 10.0, 0.55, 1.00, 1.40, (0.50, 0.50), (0.50, 0.44)), # ENDING: turns to camera, slow push-in to his face (head stays in frame), fade to black
]
BARS = 0     # no letterbox: full screen
XD = 0.4     # transition length (s)
TRANS = ["fade", "fade", "fade", "zoomin", "fade"]   # one per cut
GRADE = "eq=contrast=1.06:saturation=0.85:gamma=1.0,colorbalance=bs=0.06:bm=0.04:rs=-0.02,vignette=PI/6,noise=alls=4:allf=t"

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
        vf = f"trim={a}:{b},setpts=PTS-STARTPTS,{slow}scale=2160:3840:flags=lanczos,{zp},unsharp=5:5:0.6,{GRADE}" + (f",drawbox=y=0:w=iw:h={BARS}:c=black:t=fill,drawbox=y=ih-{BARS}:w=iw:h={BARS}:c=black:t=fill" if BARS else "") + ",setsar=1"
        if i == 0:
            vf += ",fade=in:st=0:d=0.5"
        if i == len(SEGS) - 1:
            vf += f",fade=out:st={n/24 - 1.0:.2f}:d=1.0"   # cinematic fade to black ending
        p = f"{W}/p{i}.mp4"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", H + f, "-vf", vf, "-frames:v", str(n), "-an",
             "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", p])
        parts.append(p)
    # join with smooth cinematic transitions (soft dissolves; a quick zoom-through between the two balcony shots)
    durs = [float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                 capture_output=True, text=True).stdout) for p in parts]
    trans = TRANS + ["fade"] * len(parts)
    fc, prev, off = "", "0:v", 0.0
    for i in range(1, len(parts)):
        off += durs[i - 1] - XD
        fc += f"[{prev}][{i}:v]xfade=transition={trans[i-1]}:duration={XD}:offset={off:.3f}[x{i}];"
        prev = f"x{i}"
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"] + sum((["-i", p] for p in parts), [])
    run(cmd + ["-filter_complex", fc.rstrip(";"), "-map", f"[{prev}]", "-an", "-c:v", "libx264", "-preset", "slow",
               "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    subprocess.run(["rm", "-rf", W])

if __name__ == "__main__":
    main(sys.argv[1])
