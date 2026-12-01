"""Add 'Blood Pressure' (Cardiovascular C5) - Sat 12 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_bpress.mp4, bpress_short1.mp4, bpress_short2.mp4 + bpress_thumb.jpg
SCR = json.load(open(HERE.parent / "bpress" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "bpress" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "1.3 billion people, half don't know"), ("pressure", "What blood pressure is"), ("numbers", "Systolic and diastolic: the 2 numbers"), ("measure", "How to measure it + normal levels"),
      ("control", "How your body controls it"), ("damage", "Damage, emergency signs, prevention + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "High Blood Pressure Explained: What the Numbers Mean"
ABOUT = ("High blood pressure explained. About 1.3 billion adults have it and nearly half do not know, because it usually causes no symptoms. Learn what blood pressure is, what the two numbers mean "
         "(systolic: the heart squeezing; diastolic: the heart relaxing), how to measure it correctly, and the adult levels used by the American Heart Association: normal below 120/80, elevated 120-129 "
         "and below 80, stage 1 from 130/80, stage 2 from 140/90. See how pressure sensors, the brain, the kidneys and the adrenal glands control it, what years of high pressure do to the brain, heart, "
         "kidneys and eyes, when a reading is an emergency, and how to lower your risk. Every part is pointed out on the diagram. Cardiovascular system, part 5: blood pressure.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: the blood itself.

⚠️ Educational content only, not medical advice. In an emergency, call your local emergency number.
Sources: American Heart Association (blood pressure levels, how to measure), World Health Organization (hypertension fact sheet), CDC, OpenStax Anatomy & Physiology 2e (20.2 Blood Flow, Blood Pressure).

#bloodpressure #hypertension #cardiology #physiology #medicalstudent #nursing"""
KEY = "High blood pressure explained • What do blood pressure numbers mean • Systolic and diastolic"
day = dt.date(2026, 12, 12)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("bpress")]
shutil.copy(OUT / "final_bpress.mp4", REPO / "bpress.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "bpress", "kind": "video", "file": "bpress.mp4", "thumbnail": "bpress_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["blood pressure", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("Can You Have High Blood Pressure And Not Know?", "Nearly half of adults with high blood pressure do not know they have it. It usually causes no pain and no warning at all. So how can you find out? 🩺"),
      ("What Do Blood Pressure Numbers Mean?", "Blood pressure is written as two numbers, like 120 over 80. Most people never learn what they mean. So what does each number tell you? ❤️")]
for k, (title, cap) in enumerate(SH):
    f = f"bpress_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"bpress_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["blood pressure", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
