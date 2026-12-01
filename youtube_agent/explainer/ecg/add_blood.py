"""Add 'Blood' (Cardiovascular C6) - Sun 13 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_blood.mp4, blood_short1.mp4, blood_short2.mp4 + blood_thumb.jpg
SCR = json.load(open(HERE.parent / "blood" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "blood" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "5 liters, 2 million new cells a second"), ("parts", "Plasma, red cells, white cells, platelets"), ("marrow", "Where blood is made: bone marrow"), ("clot", "How blood clots"),
      ("types", "Blood types A, B, AB, O"), ("anemia", "Anemia, donating blood + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Blood Explained: Plasma, Red Cells, Platelets & Blood Types"
ABOUT = ("What is blood made of? An adult has about 5 liters of blood. Spin it and it separates into plasma (about 55%, mostly water with nutrients, hormones, salts and proteins), "
         "red blood cells (about 45%) and a thin layer of white blood cells and platelets. See red blood cells (no nucleus, hemoglobin, about 120 days), white blood cells (neutrophils, lymphocytes) "
         "and platelets under the microscope, where they are made in the red bone marrow, how a clot forms (vessel tightens, platelet plug, fibrin mesh), the blood types A, B, AB and O with Rh factor, "
         "anemia and its most common cause, and what happens when you donate blood. Every part is named and pointed out on the diagram. Cardiovascular system, part 6: blood.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: a new system, the respiratory system, starting with the airways.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Anatomy & Physiology 2e (Ch. 18 The Cardiovascular System: Blood), NIH NHLBI (anemia), American Red Cross (blood types, donation), Sender & Milo 2021 (cell turnover).

#blood #hematology #bloodtypes #anatomy #medicalstudent #nursing"""
KEY = "What is blood made of • Red blood cells, white blood cells and platelets • Blood types explained"
day = dt.date(2026, 12, 13)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("blood")]
shutil.copy(OUT / "final_blood.mp4", REPO / "blood.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "blood", "kind": "video", "file": "blood.mp4", "thumbnail": "blood_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["what is blood made of", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("How Many Blood Cells Do You Make Every Second?", "Your bone marrow makes about two million new red blood cells every second. And each one lives only about four months. So what happens to the old ones? 🩸"),
      ("What Is The Yellow Part Of Your Blood?", "Spin a tube of your blood, and it splits into layers. More than half of it is not red at all. So what is that yellow liquid? 🧪")]
for k, (title, cap) in enumerate(SH):
    f = f"blood_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"blood_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["what is blood made of", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
