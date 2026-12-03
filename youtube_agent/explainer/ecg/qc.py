"""Quality check before anything is sent or scheduled (owner, 3 Dec 2026: "glitch in between").
Finds 1-2 frame flashes (a picture popping in and out) by frame-difference spikes.
    python3 qc.py video.mp4      -> exit 1 and a list of times if a glitch is found
"""
import subprocess, sys
import numpy as np


def glitches(path, skip=4.0, fps=30):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale=192:108,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    d = np.frombuffer(raw, np.uint8).reshape(-1, 108, 192).astype(np.float32)
    df = np.abs(np.diff(d, axis=0)).mean((1, 2))
    bad = []
    for i in range(2, len(df) - 3):
        t = (i + 1) / fps
        if t < skip:
            continue
        # a flash = a big jump that is undone within 1-3 frames (smooth moves change steadily, cuts never come back)
        if df[i] > 8 and max(df[i + 1:i + 4]) > 8 and df[i - 2] < 3:
            a, b = d[i - 1], d[min(i + 4, len(d) - 1)]
            if np.abs(a - b).mean() < df[i] * 0.5:
                bad.append(round(t, 2))
    return bad


if __name__ == "__main__":
    b = glitches(sys.argv[1])
    print("QC glitches:", b if b else "none")
    sys.exit(1 if b else 0)
