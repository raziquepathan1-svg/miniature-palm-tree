"""Add 'What Are the 4 Types of Tissue?' (Foundation F5) - Sun 6 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_tissue.mp4, tissue_short1.mp4, tissue_short2.mp4 + tissue_thumb.jpg
SCR = json.load(open(HERE.parent / "tissue" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "tissue" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "30 trillion cells, 4 tissues: the stomach wall"), ("epithelial", "1 Epithelial tissue"), ("connective", "2 Connective tissue"), ("muscle", "3 Muscle tissue: skeletal, cardiac, smooth"),
      ("nervous", "4 Nervous tissue"), ("repair", "How tissues repair a cut + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "What Are the 4 Types of Tissue? Histology Basics Explained"
ABOUT = ("What are the 4 types of tissue? Your body has about 30 trillion cells, yet every one belongs to just four basic tissues. Zoom from the whole body into the stomach wall, "
         "then into each tissue: epithelial tissue (covers and lines; cilia, microvilli, basement membrane), connective tissue (collagen fibers, fibroblasts, fat, bone and blood), "
         "muscle tissue (skeletal, cardiac with intercalated discs, and smooth) and nervous tissue (neurons, dendrites, axon, myelin, glial cells). See how the four build one organ, "
         "how a cut heals (scab, new epithelium, new connective tissue, scar), and when a wound needs medical help. Every part is named and pointed out on the diagram. "
         "Foundation course, video 5. Perfect for MBBS, nursing, pharmacy and biology students.")
FOOT = """Foundation course (F5) on The Anatomy Unfolded: cell → tissue → organ → system.
Next: the levels of organization, from cells to whole body systems.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Anatomy & Physiology 2e (Ch. 4, The Tissue Level of Organization), Sender et al. 2016 (PLOS Biology, cell count), Mayo Clinic (cuts and scrapes first aid).

#histology #typesoftissue #anatomy #physiology #medicalstudent #nursing"""
KEY = "4 types of tissue • Epithelial, connective, muscle and nervous tissue • Histology basics"
day = dt.date(2026, 12, 6)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("tissue")]
shutil.copy(OUT / "final_tissue.mp4", REPO / "tissue.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "tissue", "kind": "video", "file": "tissue.mp4", "thumbnail": "tissue_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["types of tissue", "the anatomy unfolded"],
          "playlist": "Foundation: Cells & Tissues", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("How Many Types Of Tissue Are In Your Body?", "Your body is made of about thirty trillion cells. Yet every single one belongs to just four kinds of tissue. Can you name all four? 🧫"),
      ("Why Does Heart Muscle Beat As One?", "Your heart beats about a hundred thousand times a day. Its cells branch and lock together with special junctions, so they contract as one. So how is it different from the muscle in your arm? ❤️")]
for k, (title, cap) in enumerate(SH):
    f = f"tissue_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"tissue_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["types of tissue", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
