"""Add 'Cardiac Cycle + ECG' (Cardiovascular C7) - Mon 14 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_heart7.mp4, heart7_short1.mp4, heart7_short2.mp4 + heart7_thumb.jpg
SCR = json.load(open(HERE.parent / "heart7" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "heart7" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "Asleep vs running"), ("cycle", "The cardiac cycle: 3 steps"), ("phases", "Systole, diastole + cardiac output"), ("nerves", "How nerves set the heart rate"),
      ("record", "Recording an ECG"), ("waves", "The normal ECG: P, QRS, T + recap")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Cardiac Cycle & ECG Explained: Systole, Diastole, P QRS T"
ABOUT = ("The cardiac cycle and the ECG explained. Follow one heartbeat: the heart relaxes and fills, the atria squeeze, then the ventricles squeeze while the tricuspid and mitral valves shut "
         "and the pulmonary and aortic valves open. Learn systole and diastole (one cycle is about 0.8 seconds at 75 beats a minute), stroke volume (about 70 mL) and cardiac output "
         "(heart rate x stroke volume, about 5 liters a minute at rest), and how the vagus nerve slows the heart while sympathetic nerves and adrenaline speed it up. Then the normal ECG: "
         "how it is recorded, what the P wave, QRS complex and T wave mean, the PR interval (0.12 to 0.20 s) and how each wave matches the SA node, AV node, bundle and Purkinje fibers. "
         "Every part is named and pointed out on the diagram. Cardiovascular system, part 7.")
FOOT = """Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → prevention.
Next: a map of the main arteries and veins of the body.

⚠️ Educational content only, not medical advice. In an emergency, call your local emergency number.
Sources: OpenStax Anatomy & Physiology 2e (19.2 Cardiac Muscle and Electrical Activity, 19.3 Cardiac Cycle, 19.4 Cardiac Physiology), American Heart Association, NIH NHLBI (electrocardiogram).

#cardiaccycle #ecg #cardiology #physiology #medicalstudent #nursing"""
KEY = "Cardiac cycle explained • Normal ECG waves P QRS T • Cardiac output and stroke volume"
day = dt.date(2026, 12, 14)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("heart7")]
shutil.copy(OUT / "final_heart7.mp4", REPO / "heart7.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "heart7", "kind": "video", "file": "heart7.mp4", "thumbnail": "heart7_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["cardiac cycle", "the anatomy unfolded"],
          "playlist": "Cardiovascular System", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("How Long Is One Heartbeat?", "In every heartbeat, your heart spends more time relaxing than squeezing. And that rest is exactly when it fills with blood. So how long is one heartbeat? ❤️"),
      ("What Does Each Wave On An ECG Mean?", "Every bump on an ECG has a meaning. One small wave, one tall spike, one rounded hill. So what is your heart doing in each one? 📈")]
for k, (title, cap) in enumerate(SH):
    f = f"heart7_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"heart7_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["cardiac cycle", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
