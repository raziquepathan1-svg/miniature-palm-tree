"""Add 'Levels of Organization' (Foundation F6) - Mon 7 Dec 2026 (full video 3:30 PM): video + 2 story Shorts (12 PM + 9 PM IST)."""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
OUT = Path(sys.argv[1])   # folder with final_levels.mp4, levels_short1.mp4, levels_short2.mp4 + levels_thumb.jpg
SCR = json.load(open(HERE.parent / "levels" / "script.json"))
INTRO = 3.6
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / "levels" / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
CH = [("story", "From atom to person: 6 levels"), ("organism", "Organism and the 11 organ systems"), ("system", "Organ system: cardiovascular"), ("organ", "Organ: the heart"),
      ("tissue", "Tissue and cell levels"), ("chemical", "Chemical level + build it back up")]
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(CH))
TITLE = "Levels of Organization in the Human Body Explained"
ABOUT = ("What are the levels of organization in the human body? Dive from the whole person (organism, 11 organ systems) into the cardiovascular system, "
         "into one organ (the heart: aorta, pulmonary artery, vena cava, heart wall), into cardiac muscle tissue (intercalated discs), into a single cell (membrane, nucleus, mitochondria) "
         "and down to the chemical level (atoms, water, proteins, DNA). Then build it back up: chemical, cell, tissue, organ, organ system, organism. Every part is named and pointed out "
         "on the diagram. Foundation course, video 6 (final). Perfect for MBBS, nursing, pharmacy and biology students.")
FOOT = """Foundation course (F6, final) on The Anatomy Unfolded: cell → tissue → organ → system.
Next: the cardiovascular system, organ by organ, starting with the heart.

⚠️ Educational content only, not medical advice.
Sources: OpenStax Anatomy & Physiology 2e (1.2 Structural Organization of the Human Body), NIH MedlinePlus.

#levelsoforganization #anatomy #physiology #biology #medicalstudent #nursing"""
KEY = "Levels of organization in the human body • Chemical, cell, tissue, organ, organ system, organism • Anatomy basics"
day = dt.date(2026, 12, 7)
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith("levels")]
shutil.copy(OUT / "final_levels.mp4", REPO / "levels.mp4")
iso = lambda hh: dt.datetime.combine(day, dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": "levels", "kind": "video", "file": "levels.mp4", "thumbnail": "levels_thumb.jpg", "title": TITLE,
          "description": f"{KEY}\n\n{ABOUT}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": ["levels of organization", "the anatomy unfolded"],
          "playlist": "Foundation: Cells & Tissues", "publish_at": iso((10, 0)), "youtube_id": None})
SH = [("What Are The 6 Levels Of Your Body?", "Your whole body is built in six levels, like building blocks. It starts with atoms joining into molecules. So what are the other five? 🧬"),
      ("How Many Organ Systems Do You Have?", "Right now, eleven organ systems are working together inside you. Your heart is just one organ, in just one of them. So which system does your heart belong to? ❤️")]
for k, (title, cap) in enumerate(SH):
    f = f"levels_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"levels_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{ABOUT}\n\nFull video: \"{TITLE}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": ["levels of organization", "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
