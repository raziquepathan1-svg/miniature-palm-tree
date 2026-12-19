"""Word-by-word captions (owner style, 2 Dec 2026): 4-word groups, bottom centre, white with black outline,
the word being spoken in gold. Timing: make_audio writes one wav per scene (0.25 s lead, 0.22 s gaps between
sentences, 0.55 s tail); sentence boundaries are found from the silences, words share a sentence by length.
    burn(video_in, video_out, ep_dir, intro=3.6)
"""
import json, re, subprocess, wave
from pathlib import Path
import numpy as np


def _speech_spans(wav, n_sent):
    with wave.open(str(wav)) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    hop = int(sr * 0.01); env = np.array([np.abs(a[i:i + hop]).max() for i in range(0, len(a) - hop, hop)])
    on = env > 0.02
    idx = np.where(on)[0]
    if len(idx) == 0:
        return [(0.25, len(a) / sr - 0.55)] * n_sent
    start, end = idx[0], idx[-1]
    gaps, run = [], None                                   # silent runs inside speech
    for i in range(start, end + 1):
        if not on[i]:
            run = i if run is None else run
        elif run is not None:
            gaps.append((i - run, run, i)); run = None
    cuts = sorted(sorted(gaps, reverse=True)[:n_sent - 1], key=lambda g: g[1])
    spans, s = [], start
    for _, g0, g1 in cuts:
        spans.append((s / 100, g0 / 100)); s = g1
    spans.append((s / 100, (end + 1) / 100))
    while len(spans) < n_sent:
        spans.append(spans[-1])
    return spans


def _ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(ep_dir, intro=3.6, W=1920, H=1080, size=58, margin=70, gap=None):
    ep = Path(ep_dir); scr = json.load(open(ep / "script.json"))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Inter Display,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,1,2,40,40,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, t0 = [], intro
    for s in scr:
        wav = ep / "audio" / f"{s['id']}.wav"
        with wave.open(str(wav)) as w:
            dur = w.getnframes() / w.getframerate()
        sents = [x for x in re.split(r"(?<=[.?!])\s+", s["text"].strip()) if x]
        for sent, (a, b) in zip(sents, _speech_spans(wav, len(sents))):
            words = sent.split(); tot = sum(len(x) + 1 for x in words); t = a
            times = []
            for w_ in words:
                d = (b - a) * (len(w_) + 1) / tot; times.append((t, t + d)); t += d
            for g in range(0, len(words), 4):
                grp = words[g:g + 4]
                for j in range(len(grp)):
                    st, en = times[g + j]
                    if j == len(grp) - 1:
                        en = times[g + j][1] + (0.15 if g + 4 >= len(words) else 0)
                    txt = " ".join(("{\\c&H46D2FF&}" + x + "{\\c&HFFFFFF&}") if k == j else x for k, x in enumerate(grp))
                    ev.append(f"Dialogue: 0,{_ts(t0 + st)},{_ts(t0 + en)},C,,0,0,0,,{txt}")
        t0 += dur
        if gap and s["id"] == gap[0]:
            t0 += gap[1]          # cold-open logo sting after this scene
    return head + "\n".join(ev) + "\n"


def burn(video_in, video_out, ep_dir, intro=3.6, gap=None):
    ass = Path(video_out).with_suffix(".ass")
    ass.write_text(build_ass(ep_dir, intro, gap=gap))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video_in), "-vf", f"ass={ass}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "copy", "-movflags", "+faststart", str(video_out)], check=True)
    import qc                                    # never deliver a video with a flash/glitch (owner, 3 Dec 2026)
    bad = qc.glitches(video_out)
    if bad:
        raise RuntimeError(f"QC failed: glitch at {bad} s in {video_out}")
    print("QC passed: no glitches")
    return video_out
