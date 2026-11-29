"""Add 'How Do Cells Divide?' (Foundation F4) - Sat 5 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_mitosis.mp4, mitosis_short1.mp4, mitosis_short2.mp4 + mitosis_thumb.jpg
SCR = json.load(open(HERE.parent / "mitosis" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "mitosis" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "Millions of new cells every second"), ("interphase", "Interphase: getting ready"), ("prophase", "Prophase and metaphase"), ("anaphase", "Anaphase and telophase"),
      ("cytokinesis", "Cytokinesis: two daughter cells"), ("health", "Mitosis and cancer, prevention + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "How Do Cells Divide? Mitosis Explained Step by Step"
ABOUT = ("How do cells divide? Right now your body makes millions of new cells every second, and each one comes from a cell splitting in two. Zoom from the whole body into one cell and its nucleus, "
         "then watch every stage of mitosis: interphase (the DNA and centrosomes are copied), prophase (chromosomes coil up, the nuclear envelope breaks, spindle fibers grow), "
         "metaphase (chromosomes line up in one row, with a checkpoint), anaphase (sister chromatids pulled to opposite ends, 46 on each side in a human cell), telophase (two new nuclei) "
         "and cytokinesis (the membrane pinches into two identical daughter cells). Then why it matters: growth, healing, and what happens in cancer, plus simple ways to lower the risk. "
         "Every part is named and pointed out on the diagram. Foundation course, video 4. Perfect for MBBS, nursing, pharmacy and biology students.")
FOOT = """Foundation course (F4) on The Anatomy Unfolded: cell → tissue → organ → system.
Next: how cells team up to build tissues.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Biology 2e (The Cell Cycle), NIH National Cancer Institute, Sender & Milo 2021 (Nature Medicine, cell turnover).

#mitosis #celldivision #anatomy #biology #medicalstudent #nursing"""
KEY = "How do cells divide • Mitosis phases explained • Cell cycle and cell division"
day = dt.date(2026, 12, 5)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("mitosis")]
shutil.copy(OUT / "final_mitosis.mp4", REPO / "mitosis.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "mitosis", "kind": "video", "file": "mitosis.mp4", "thumbnail": "mitosis_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["mitosis", "the anatomy unfolded"],
          "playlist": "Foundation: Cells & Tissues", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("How Many New Cells Do You Make Every Second?", "Right now your body is making millions of new cells every second. Every one comes from one cell splitting into two perfect copies. So how does one cell become two? 🧬"),
      ("Why Do Cells Line Up Their Chromosomes?", "Before a cell splits, it lines up all of its chromosomes in one perfect row. If even one is not attached, the cell stops and waits. So what happens next? 🔬")]
for k, (title, cap) in enumerate(SH):
    f = f"mitosis_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"mitosis_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["mitosis", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
