"""Add 'How the Heart Works' (Cardiovascular C2) - Wed 9 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_heart2.mp4, heart2_short1.mp4, heart2_short2.mp4 + heart2_thumb.jpg
SCR = json.load(open(HERE.parent / "heart2" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "heart2" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "5 liters every minute"), ("circuits", "Two pumps: lungs and body"), ("rightside", "Path of blood: right side and lungs"), ("leftside", "Path of blood: left side to the body"),
      ("spark", "The electrical system: SA node to Purkinje fibers"), ("valves", "Valves, heart sounds + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "How Does the Heart Work? Blood Flow & Heartbeat Explained"
ABOUT = ("How does the heart work? Follow one drop of blood through the heart: the double circulation (right side to the lungs, left side to the body), the path through the vena cava, "
         "right atrium, tricuspid valve, right ventricle, pulmonary valve and pulmonary artery, gas exchange in the alveoli, then the pulmonary veins, left atrium, mitral valve, left ventricle, "
         "aortic valve and aorta. Then see what makes the heart beat: the electrical conduction system (SA node pacemaker, AV node, bundle, bundle branches, Purkinje fibers), how the valves "
         "keep blood one way, what makes the lub-dub heart sounds, and the normal resting heart rate. Every part is named and pointed out on the diagram. Cardiovascular system, part 2: physiology.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: the most common heart diseases, and how to prevent them.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Anatomy & Physiology 2e (Ch. 19.2-19.3 Cardiac Muscle and Electrical Activity, Cardiac Cycle), American Heart Association, NIH NHLBI.

#howtheheartworks #cardiology #physiology #anatomy #medicalstudent #nursing"""
KEY = "How does the heart work • Blood flow through the heart • Heart conduction system and heart sounds"
day = dt.date(2026, 12, 9)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("heart2")]
shutil.copy(OUT / "final_heart2.mp4", REPO / "heart2.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "heart2", "kind": "video", "file": "heart2.mp4", "thumbnail": "heart2_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["how the heart works", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("What Makes Your Heart Beat On Its Own?", "Your heart beats about a hundred thousand times a day, without you ever telling it to. Every single beat starts from one tiny spot. So where does the spark come from? ⚡"),
      ("What Makes The Lub Dub Sound?", "Put your ear to someone's chest and you hear two sounds. Lub, dub. Neither one is the muscle squeezing. So what actually makes those sounds? 🩺")]
for k, (title, cap) in enumerate(SH):
    f = f"heart2_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"heart2_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["how the heart works", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
