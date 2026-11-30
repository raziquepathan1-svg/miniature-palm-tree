"""Add 'Blood Vessels' (Cardiovascular C4) - Fri 11 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_vessels.mp4, vessels_short1.mp4, vessels_short2.mp4 + vessels_thumb.jpg
SCR = json.load(open(HERE.parent / "vessels" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "vessels" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "The network: thousands of kilometers"), ("types", "Arteries, veins and capillaries"), ("wall", "3 layers of the artery wall"), ("capillaries", "Capillary exchange"),
      ("veins", "How blood climbs back up"), ("varicose", "Varicose veins, DVT + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Arteries, Veins & Capillaries Explained: Blood Vessels"
ABOUT = ("Arteries, veins and capillaries explained. Arteries carry blood away from the heart with thick, muscular, elastic walls; veins bring it back with thinner walls and valves; "
         "capillaries are only one cell thick, so red blood cells pass in single file. See the three layers of an artery wall (tunica intima, tunica media, tunica externa), how oxygen, nutrients, "
         "carbon dioxide and wastes are exchanged in the capillary bed, and how leg muscles and vein valves push blood back up to the heart. Then varicose veins and deep vein thrombosis (DVT): "
         "the warning signs, when it is an emergency, and simple ways to lower the risk. Every part is named and pointed out on the diagram. Cardiovascular system, part 4: blood vessels.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: blood pressure, and why high blood pressure is called the silent killer.

⚠️ Educational content only, not medical advice. In an emergency, call your local emergency number.
Sources: OpenStax Anatomy & Physiology 2e (Ch. 20.1 Structure and Function of Blood Vessels), NIH NHLBI (venous thromboembolism), Mayo Clinic (varicose veins), CDC (blood clots and travel).

#bloodvessels #arteries #veins #anatomy #medicalstudent #nursing"""
KEY = "Arteries, veins and capillaries explained • Blood vessels anatomy and function • Varicose veins and DVT"
day = dt.date(2026, 12, 11)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("vessels")]
shutil.copy(OUT / "final_vessels.mp4", REPO / "vessels.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "vessels", "kind": "video", "file": "vessels.mp4", "thumbnail": "vessels_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["blood vessels", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("How Does Blood Get Back Up From Your Feet?", "Right now, about two thirds of your blood is in your veins. And the pressure there is very low. So how does blood climb all the way back up from your feet? 🦵"),
      ("Why Is A Blood Clot In Your Leg Dangerous?", "A blood clot in your leg can be dangerous, even when your leg barely hurts. Because it can break off. So where does it go? 🩸")]
for k, (title, cap) in enumerate(SH):
    f = f"vessels_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"vessels_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["blood vessels", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
