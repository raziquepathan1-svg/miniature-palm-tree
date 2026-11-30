"""Add 'Heart Anatomy' (Cardiovascular C1) - Tue 8 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_heart1.mp4, heart1_short1.mp4, heart1_short2.mp4 + heart1_thumb.jpg
SCR = json.load(open(HERE.parent / "heart1" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "heart1" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "The size of your fist"), ("location", "Where the heart sits + the pericardium"), ("outside", "The great vessels"), ("coronary", "Coronary arteries: the heart's own supply"),
      ("wall", "3 layers of the heart wall"), ("chambers", "4 chambers, 4 valves + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Heart Anatomy Explained: Chambers, Valves & Layers"
ABOUT = ("Heart anatomy explained, step by step. Find the heart in the chest (behind the breastbone, between the lungs, two thirds to the left, apex pointing down and left, resting on the diaphragm), "
         "open the pericardium, name the great vessels (aorta, pulmonary trunk, superior vena cava, pulmonary veins), follow the coronary arteries, cut into the wall (epicardium, myocardium, endocardium), "
         "and look inside at the four chambers (right and left atria and ventricles, septum, the thick left ventricle) and the four valves (tricuspid, mitral, pulmonary, aortic) with chordae tendineae "
         "and papillary muscles. Every part is named and pointed out on the diagram. Cardiovascular system, part 1: anatomy. Perfect for MBBS, nursing, pharmacy and biology students.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: follow one drop of blood through the heart, and what makes it beat.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Anatomy & Physiology 2e (Ch. 19 The Cardiovascular System: The Heart), Cleveland Clinic, NIH NHLBI.

#heartanatomy #cardiology #anatomy #physiology #medicalstudent #nursing"""
KEY = "Heart anatomy explained • Chambers and valves of the heart • Layers of the heart wall"
day = dt.date(2026, 12, 8)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("heart1")]
shutil.copy(OUT / "final_heart1.mp4", REPO / "heart1.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "heart1", "kind": "video", "file": "heart1.mp4", "thumbnail": "heart1_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["heart anatomy", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("Why Is The Left Side Of Your Heart Thicker?", "Your heart is only about the size of your fist. Yet one side has a much thicker wall than the other. So why is the left side so strong? ❤️"),
      ("Does Your Heart Have Its Own Blood Supply?", "Your heart pumps blood to your whole body, yet it needs its own private blood supply. Two small arteries wrap around it like a crown. So what happens if one gets blocked? 🫀")]
for k, (title, cap) in enumerate(SH):
    f = f"heart1_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"heart1_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["heart anatomy", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
