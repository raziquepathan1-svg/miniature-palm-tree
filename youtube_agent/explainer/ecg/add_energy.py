"""Add 'How Do Your Cells Make Energy?' (Foundation F3) - Fri 4 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_energy.mp4, energy_short1.mp4, energy_short2.mp4 + energy_thumb.jpg
SCR = json.load(open(HERE.parent / "energy" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "energy" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "Your body weight in ATP every day"), ("glycolysis", "Step 1: glycolysis"), ("krebs", "Step 2: the Krebs cycle"), ("etc", "Step 3: electron transport chain"),
      ("synthase", "ATP synthase, the turbine"), ("atp", "ATP, the energy coin + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "How Do Your Cells Make Energy? Mitochondria & ATP Explained"
ABOUT = ("How do your cells make energy? Every day your body makes and recycles roughly its own weight in ATP. Follow one glucose molecule from your blood into a cell, "
         "through glycolysis in the cytoplasm (2 pyruvate, a net of 2 ATP, no oxygen needed), into the mitochondrial matrix for the Krebs cycle (electrons stripped, carbon dioxide released), "
         "along the electron transport chain on the inner membrane (hydrogen ions pumped, oxygen forms water) and through ATP synthase, the spinning turbine that makes most of your ATP, "
         "about 30 per glucose. Every part is named and pointed out on the diagram. Foundation course, video 3. Perfect for MBBS, nursing, pharmacy and biology students.")
FOOT = """Foundation course (F3) on The Anatomy Unfolded: cell → tissue → organ → system.
Next: how one cell divides into two (mitosis).

⚠️ Educational content only, not medical advice.
Sources: OpenStax Biology / Anatomy & Physiology, Harvard BioNumbers, NIH.

#cellularrespiration #mitochondria #anatomy #physiology #medicalstudent #nursing"""
KEY = "How cells make energy • Cellular respiration and ATP • Mitochondria explained"
day = dt.date(2026, 12, 4)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("energy")]
shutil.copy(OUT / "final_energy.mp4", REPO / "energy.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "energy", "kind": "video", "file": "energy.mp4", "thumbnail": "energy_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["cellular respiration", "the anatomy unfolded"],
          "playlist": "Foundation: Cells & Tissues", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("Your Body Weight In ATP Every Day", "Every day your body makes and recycles roughly its own weight in one tiny molecule. It powers every heartbeat and every thought. What is it? ⚡"),
      ("What Oxygen Does In Your Cells", "The oxygen you breathe goes all the way into tiny machines inside your cells. Without it they cannot make most of your energy. So what does oxygen do in there? 🫁")]
for k, (title, cap) in enumerate(SH):
    f = f"energy_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"energy_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["cellular respiration", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
