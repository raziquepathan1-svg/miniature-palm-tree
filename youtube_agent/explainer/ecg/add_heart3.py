"""Add 'Heart Disease + Prevention' (Cardiovascular C3) - Thu 10 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_heart3.mp4, heart3_short1.mp4, heart3_short2.mp4 + heart3_thumb.jpg
SCR = json.load(open(HERE.parent / "heart3" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "heart3" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "The No. 1 cause of death"), ("plaque", "How plaque blocks an artery"), ("signs", "Heart attack warning signs"), ("failure", "Heart failure and arrhythmia"),
      ("valve", "Valve disease"), ("prevent", "How to prevent heart disease + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Heart Disease Explained: Heart Attack Signs & Prevention"
ABOUT = ("Heart disease is the leading cause of death in the world, yet most of it can be prevented. See how plaque builds up in an artery (atherosclerosis), how a cracked plaque and a blood clot "
         "cause a heart attack, and learn the warning signs: chest pain or pressure, pain in one or both arms, back, neck, jaw or stomach, shortness of breath, cold sweat, nausea, lightheadedness. "
         "If you notice them, call your local emergency number right away. Then heart failure, arrhythmia (atrial fibrillation), aortic stenosis, and how to prevent heart disease: healthy food, "
         "150 minutes of activity a week, no smoking, and checking blood pressure, cholesterol and blood sugar. Every part is pointed out on the diagram. Cardiovascular system, part 3: diseases and prevention.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: the blood vessels.

⚠️ Educational content only, not medical advice. In an emergency, call your local emergency number.
Sources: American Heart Association (heart attack warning signs, Life's Essential 8), NIH NHLBI, World Health Organization (cardiovascular diseases).

#heartdisease #heartattack #cardiology #prevention #medicalstudent #nursing"""
KEY = "Heart disease explained • Heart attack warning signs • How to prevent heart disease"
day = dt.date(2026, 12, 10)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("heart3")]
shutil.copy(OUT / "final_heart3.mp4", REPO / "heart3.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "heart3", "kind": "video", "file": "heart3.mp4", "thumbnail": "heart3_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["heart disease", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("Can A Heart Attack Start Without Chest Pain?", "A heart attack does not always start with crushing chest pain. Sometimes the first sign is in your jaw, your back, or your arm. So what are the other warning signs? ⚠️"),
      ("What Happens When Plaque In Your Artery Cracks?", "Plaque can grow inside your arteries for years, without a single symptom. Then one day, it can crack. So what happens next? 🫀")]
for k, (title, cap) in enumerate(SH):
    f = f"heart3_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"heart3_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["heart disease", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
