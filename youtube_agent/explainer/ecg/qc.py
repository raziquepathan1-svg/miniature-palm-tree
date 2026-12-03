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
    m = lambda a, b: float(np.abs(d[a] - d[b]).mean())
    bad = []
    for i in range(1, len(d) - 3):
        t = i / fps
        if t < skip:
            continue
        # flash of 1 or 2 frames: those frames differ from both neighbours far more than the neighbours differ from each other
        for k in (1, 2):
            if i + k >= len(d):
                continue
            out = min(m(i - 1, i), m(i + k - 1, i + k))
            if out - m(i - 1, i + k) > 3.0:
                bad.append(round(t, 2)); break
    return bad


if __name__ == "__main__":
    b = glitches(sys.argv[1])
    print("QC glitches:", b if b else "none")
    sys.exit(1 if b else 0)
