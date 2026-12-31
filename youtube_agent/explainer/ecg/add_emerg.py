"""Add BLS (Tue 15 Dec 2026) or ACLS (Wed 16 Dec 2026), 2025 AHA Guidelines: full video 3:30 PM + 2 story Shorts (12 PM + 9 PM IST).

    python3 add_emerg.py bls|acls OUTDIR      (OUTDIR holds final_<id>.mp4, <id>_short1.mp4, <id>_short2.mp4 + <id>_thumb.jpg)
"""
import datetime as dt, json, shutil, sys, wave
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2] / "explainer_queue"
EID, OUT = sys.argv[1], Path(sys.argv[2])
FOOT_TAIL = """⚠️ Educational content only, not medical advice, and not a substitute for a hands-on certified course. In an emergency, call 911 or your local emergency number."""
CFG = {
 "bls": dict(
    day=dt.date(2026, 12, 15),
    title="How to Do CPR Right: BLS Step by Step (AHA 2025)",
    key="How to do CPR • BLS step by step 2025 AHA • Infant CPR and choking",
    about=("How to do CPR and Basic Life Support (BLS), step by step, following the 2025 American Heart Association Guidelines. Why CPR works (your hands pump blood "
           "from the heart to the brain), the chain of survival, checking the scene and responsiveness, calling 911 and getting the AED, checking breathing and the carotid pulse "
           "(5 to 10 seconds; gasping is not normal breathing), hand position on the lower half of the breastbone, compression rate 100 to 120 per minute and depth at least "
           "2 inches (5 cm) but not more than 2.4 inches (6 cm), full recoil, pauses under 10 seconds, 30:2 breaths, hands-only CPR, rescue breathing (1 breath every 6 seconds) "
           "and naloxone for opioid overdose, AED pad placement and special cases, safe shocks, switching rescuers every 2 minutes and the 5 most common CPR mistakes. "
           "Then child CPR (about 2 inches, 30:2 or 15:2 with two rescuers), infant CPR (about 1.5 inches; 2025 update: heel of one hand or two-thumb technique, the two-finger "
           "technique is no longer recommended), adult choking (2025: 5 back blows then 5 abdominal thrusts) and infant choking (5 back blows, 5 chest thrusts)."),
    chapters=[("hook", "Why CPR works + chain of survival"), ("check", "Steps 1-3: check, call 911, pulse"), ("hands", "Hands, compressions + breaths"),
              ("aed", "AED, shock + teamwork"), ("child", "Child + infant CPR (2025 update)"), ("choke", "Choking: adult + infant, recap")],
    nxt="Next: ACLS, what the hospital code team does when the heart stops.",
    sources="Sources: American Heart Association 2025 Guidelines for CPR and Emergency Cardiovascular Care (Adult Basic Life Support, Pediatric Basic Life Support), AHA 2025 CPR updates, Mayo Clinic (CPR: first aid), MedlinePlus (CPR).",
    hashtags="#cpr #bls #firstaid #aha2025 #nursing #medicalstudent",
    shorts=[("Is Two-Finger Infant CPR Still Right?", "If you learned infant CPR with two fingers, the 2025 guidelines just changed it. Two fingers often cannot push deep enough. So what should your hands do instead? 👶"),
            ("How Deep Should CPR Compressions Be?", "Most people doing CPR push far too gently. The chest has to go down at least two inches, then come all the way back up. But that is only one of five mistakes. 🫀")]),
 "acls": dict(
    day=dt.date(2026, 12, 16),
    title="When the Heart Stops in Hospital: ACLS Explained",
    key="ACLS explained • Cardiac arrest algorithm 2025 AHA • Code blue in hospital",
    about=("Advanced Cardiovascular Life Support (ACLS) explained, following the 2025 American Heart Association Guidelines. What the hospital code team does when the heart stops: "
           "high-quality CPR first, the 6 team roles and closed-loop communication, pads and the monitor, shockable rhythms (ventricular fibrillation and pulseless VT) vs non-shockable "
           "(asystole and PEA), why a shock works, safe defibrillation and biphasic energy (120 to 200 J per manufacturer, or the maximum if unknown), IV and intraosseous access, "
           "epinephrine 1 mg every 3 to 5 minutes and why it helps, amiodarone (300 mg, then 150 mg) or lidocaine, the airway, 1 breath every 6 seconds with an advanced airway, "
           "waveform capnography, the H's and T's (reversible causes), ROSC and post-cardiac arrest care (SpO2 90 to 98%, MAP at least 65, 12-lead ECG and cath lab, temperature "
           "control 32 to 37.5 °C for at least 36 hours), neuro-prognosis and recovery. Plus symptomatic bradycardia (atropine 1 mg, up to 3 mg; pacing; epinephrine or dopamine) "
           "and tachycardia (synchronized cardioversion if unstable; vagal maneuvers such as the modified Valsalva, then adenosine 6 mg and 12 mg for stable SVT)."),
    chapters=[("hook", "The code team, roles + communication"), ("monitor", "Rhythms, shocks + energy"), ("access", "IV/IO, drugs + airway"),
              ("nonshock", "Non-shockable rhythms + H's and T's"), ("rosc", "ROSC + post-arrest care"), ("brady", "Too slow, too fast + recap")],
    nxt="Next: a map of the main arteries and veins, and the pulse points you can feel.",
    sources="Sources: American Heart Association 2025 Guidelines for CPR and ECC (Part 9 Adult Advanced Life Support, Part 11 Post-Cardiac Arrest Care) and the 2025 AHA ACLS algorithms (cardiac arrest, bradycardia, tachycardia, post-cardiac arrest care).",
    hashtags="#acls #cardiacarrest #codeblue #aha2025 #nursing #medicalstudent",
    shorts=[("Why Don't Doctors Shock a Flat Line?", "On TV, doctors shock a flat line. In real life, that does not work. A flat line has no electrical activity left to reset. So what does the team do instead? 📉"),
            ("How Can Blowing Into a Syringe Slow Your Heart?", "To stop a racing heart, doctors sometimes start with a syringe, and no needle. The patient blows into it, then the legs go up. But how does blowing slow your heart down? 🫀")]),
 "heart8": dict(
    day=dt.date(2026, 12, 17),
    title="Arteries and Veins Explained: Body Map, Pulse Points & Edema",
    key="Main arteries and veins of the body • Pulse points • Fetal circulation • Why ankles swell",
    about=("The main arteries and veins of the human body, mapped head to toe. The rule (arteries carry blood away from the heart, veins carry it back; the pulmonary arteries "
           "carry oxygen-poor blood), the aorta and aortic arch (brachiocephalic trunk, left common carotid, left subclavian), the descending and abdominal aorta (celiac trunk, "
           "mesenteric and renal arteries, common iliac split), the carotid, vertebral and jugular vessels of the head and neck, the arm (subclavian, axillary, brachial, radial, "
           "ulnar; cephalic, basilic and median cubital veins), the leg (femoral, popliteal, tibial arteries; great saphenous vein) and deep vein thrombosis (DVT). Then the "
           "superior and inferior vena cava, the hepatic portal vein, vein valves and the calf muscle pump, the 8 pulse points and how to check a pulse (normal adult resting heart "
           "rate 60 to 100 per minute), fetal circulation (placenta, umbilical vein and arteries, ductus venosus, foramen ovale, ductus arteriosus) and what changes at birth "
           "(patent foramen ovale in about 1 in 4 adults), blood pressure hormones (renin, angiotensin II, aldosterone, ADH, ANP), capillary fluid exchange and lymph, and edema: "
           "causes and warning signs."),
    chapters=[("hook", "Arteries vs veins: the rule"), ("aorta", "Aorta, head, arm + leg vessels"), ("return", "Venae cavae, portal vein + calf pump"),
              ("pulse", "8 pulse points + how to check"), ("fetal", "Fetal circulation: 3 shortcuts"), ("renin", "Blood pressure hormones, edema + warning signs")],
    nxt="Next: the most common blood vessel diseases: stroke, poor leg circulation, rheumatic heart disease and fainting.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (ch. 20: circulatory pathways, capillary exchange, homeostatic regulation, fetal circulation), MedlinePlus (Pulse; Foot, leg and ankle swelling), Mayo Clinic (Edema; Deep vein thrombosis), Cleveland Clinic (Patent foramen ovale), American Heart Association (resting heart rate).",
    hashtags="#anatomy #arteries #veins #circulatorysystem #medicalstudent #nursing",
    shorts=[("Why Not Check a Pulse With Your Thumb?", "Never check a pulse with your thumb. It has its own pulse, so you might count your own heartbeat. So where are the 8 places you can feel a pulse? ❤️"),
            ("Why Does Every Baby's Heart Have a Hole?", "Before birth, every baby's heart has a hole between its two upper chambers, on purpose. In about 1 in 4 adults it never fully closes. So what shuts it at birth? 👶")]),
 "heart9": dict(
    day=dt.date(2026, 12, 18),
    title="Stroke Warning Signs (FAST), PAD, Rheumatic Heart & Fainting",
    key="Stroke symptoms and FAST • Peripheral artery disease (PAD) • Rheumatic heart disease • Why people faint",
    about=("The most common diseases of the blood vessels. Stroke: ischemic stroke (a clot or plaque blocks a brain artery, about 87% of strokes) and hemorrhagic stroke "
           "(a brain artery bursts, most often from high blood pressure or an aneurysm), the FAST warning signs (face drooping, arm weakness, speech difficulty, time to call 911), "
           "why the start time matters, clot-busting treatment and TIA (mini stroke). Where clots come from: carotid artery disease and atrial fibrillation (about 5 times the "
           "stroke risk). Peripheral artery disease (PAD): plaque in the leg arteries, calf pain when walking (claudication), foot signs and risk factors. Rheumatic heart disease: "
           "untreated strep throat, rheumatic fever and scarred heart valves (mostly the mitral valve). Fainting (vasovagal syncope), first aid for fainting, orthostatic "
           "hypotension, blood pressure numbers and how to measure them, prevention, and when to call your doctor vs 911."),
    chapters=[("hook", "Stroke: clot vs bleed"), ("fast", "FAST warning signs + TIA"), ("carotid", "Where clots come from: neck + A-fib"),
              ("pad", "PAD: calf pain when walking"), ("strep", "Strep throat to rheumatic heart disease"), ("faint", "Fainting, low blood pressure + when to call 911")],
    nxt="Next: a new system, the breathing system.",
    sources="Sources: American Heart Association (stroke warning signs; atrial fibrillation; PAD; blood pressure readings; how to measure blood pressure), CDC (stroke facts; strep throat; rheumatic fever; high blood pressure facts), NIH NHLBI (carotid artery disease; peripheral artery disease; low blood pressure), Mayo Clinic (fainting first aid; vasovagal syncope; orthostatic hypotension), WHO (rheumatic heart disease fact sheet), MedlinePlus (fainting).",
    hashtags="#stroke #strokeawareness #heartdisease #anatomy #medicalstudent #nursing",
    shorts=[("Is This a Stroke? Face, Arm, Speech", "One side of the face droops, one arm drifts down, the words come out slurred. Nearly 2 million brain cells can die every minute. So what does FAST tell you to do? 🧠"),
            ("Can a Sore Throat Damage Your Heart?", "Untreated strep throat can lead to rheumatic fever, which can scar the heart valves. It affects about 40 million people worldwide. So how does a sore throat reach the heart? ❤️")]),
 "resp1": dict(
    day=dt.date(2026, 12, 19),
    title="Respiratory System Anatomy: Where Does Each Breath Go?",
    key="Respiratory system anatomy • Parts of the respiratory system • Nose to lungs: trachea, bronchi and alveoli",
    about=("The anatomy of the respiratory (breathing) system, following one breath from the nose to the air sacs. Upper airway: nose and nasal cavity (septum, "
           "turbinates/conchae, warming, moistening and filtering air, smell), the four pairs of paranasal sinuses (frontal, maxillary, ethmoid, sphenoid) and sinusitis, "
           "the pharynx (nasopharynx, oropharynx, laryngopharynx; air and food share it), the epiglottis and swallowing (food down the wrong pipe vs choking), the larynx "
           "(thyroid cartilage / Adam's apple, cricoid cartilage, hyoid bone) and the vocal folds (how voice and pitch are made). Lower airway: the trachea (16 to 20 C-shaped "
           "cartilage rings; why inhaled objects usually go to the right main bronchus), cilia, goblet cells and the mucus escalator (and what smoke does to it), the bronchial "
           "tree (main, lobar, segmental bronchi, bronchioles with smooth muscle, asthma), the alveoli (one-cell-thick walls, capillaries, surfactant). The lungs: right lung 3 "
           "lobes, left lung 2 lobes and the cardiac notch, hilum, apex and base, rib cage and mediastinum, the pleura (visceral, parietal, pleural fluid, pleurisy) and the "
           "diaphragm (phrenic nerve, intercostal muscles). Plus how to protect your lungs and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "The breathing system: big map"), ("nose", "Nose, sinuses + throat"), ("epiglottis", "Epiglottis, voice box + vocal cords"),
              ("trachea", "Windpipe, cilia + bronchial tree"), ("alveoli", "Air sacs, lungs, pleura + diaphragm"), ("journey", "One breath, protection + when to get help")],
    nxt="Next: respiratory physiology, how a breath works and how oxygen enters the blood.",
    system="Respiratory system on The Anatomy Unfolded: anatomy → physiology → diseases → emergencies.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (The Respiratory System: organs and structures, the lungs), NIH NHLBI (how the lungs work; respiratory system), MedlinePlus (sinusitis; hoarseness; choking; cough), CDC (sinus infection; smoking and the lungs; when to get help for a cough), Mayo Clinic (pleurisy), Cleveland Clinic (pharynx; larynx; trachea).",
    hashtags="#respiratorysystem #anatomy #lungs #medicalstudent #nursing #physiology",
    shorts=[("Why Does Food Go Down the Wrong Pipe?", "You take a sip of water and suddenly you are coughing hard. Air and food share the same tube in your throat. So what stops food from falling into your lungs every time you swallow? 🫁"),
            ("Why Is Your Left Lung Smaller?", "Your right lung has three lobes, your left lung only two, and the left one even has a curved notch cut into it. So what is taking up that space in your chest? 🫁")]),
 "rs1": dict(
    day=dt.date(2026, 12, 19),
    title="What Does Your Nose Really Do to Every Breath?",
    key="Nose anatomy and function • Nasal cavity, conchae and paranasal sinuses • How the nose warms, filters and smells air",
    about=("Respiratory system, part 1: the nose, anatomy first, then physiology. Anatomy: nasal bones and cartilage, nostrils (nares) and alae, the nasal cavity, "
           "vestibule, the superior, middle and inferior nasal conchae (turbinates) and meatuses, the palate and choanae, the nasal septum (bone and cartilage), the rich "
           "blood supply on the front of the septum (why most nosebleeds start there), the olfactory nerve through the bone plate to the olfactory bulb, the four pairs of "
           "paranasal sinuses (frontal, ethmoid, sphenoid, maxillary) and their drainage openings, and the lining: ciliated cells, goblet cells and mucus. Physiology: "
           "filtering, warming and humidifying air, why the conchae make air swirl, how smell works, mucociliary clearance (you swallow nasal mucus all day), nose vs mouth "
           "breathing. Problems: sinusitis and nosebleed first aid, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Your hidden heater and air filter"), ("external", "Anatomy: bone, cartilage + nasal cavity"), ("blood", "Blood vessels, nerves + sinuses"),
              ("lining", "Cilia, goblet cells + mucus"), ("filter", "Physiology: filter, warm, smell, clean"), ("sinusitis", "Sinusitis, nosebleeds + when to get help")],
    nxt="Next: the pharynx, where air and food share the same tube.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System), MedlinePlus (nosebleed; sinusitis; smell), CDC (sinus infection: when to see a doctor), Mayo Clinic (nosebleeds: first aid; sinusitis), Cleveland Clinic (nasal cavity; turbinates; paranasal sinuses).",
    hashtags="#nose #respiratorysystem #anatomy #physiology #medicalstudent #nursing",
    shorts=[("Why Do Most Nosebleeds Start at the Front?", "Most nosebleeds start at the very front of your nose. Branches from several arteries meet in a dense network right there, close to the surface. 🩸"),
            ("Where Does Your Nose Mucus Go?", "You swallow the mucus from your nose all day and never notice. Tiny cilia sweep it to your throat, and stomach acid destroys most of the trapped germs. 👃")]),
 "rs2": dict(
    day=dt.date(2026, 12, 20),
    title="How Does Your Throat Keep Food Out of Your Lungs?",
    key="Pharynx anatomy and function • Nasopharynx, oropharynx and laryngopharynx • How swallowing protects your airway",
    about=("Respiratory system, part 2: the pharynx (throat), anatomy first, then physiology. Anatomy: where the pharynx sits, its length (about 5 inches / 13 cm), "
           "its three parts: the nasopharynx with the adenoid (pharyngeal tonsil), the auditory (eustachian) tube openings and the soft palate and uvula; the oropharynx "
           "with the palatine and lingual tonsils; the laryngopharynx where the larynx and esophagus split, with the epiglottis between them. The muscles: superior, middle "
           "and inferior constrictors and the stylopharyngeus, palatopharyngeus and salpingopharyngeus. The lining (ciliated above, stratified squamous below) and the ring "
           "of tonsils. Physiology: breathing, ear pressure (why ears pop), and the swallowing reflex: soft palate seals the nose, larynx lifts, epiglottis folds down, "
           "constrictors squeeze food into the esophagus. Problems: sore throat and strep throat, obstructive sleep apnea, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Air and food share one tube"), ("tube", "Anatomy: the three parts"), ("constrict", "Muscles, lining + tonsils"),
              ("breathing", "Physiology: breathing + swallowing"), ("sore", "Sore throat + sleep apnea"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the epiglottis, the guard at the crossroads.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System; 23.3 The Mouth, Pharynx, and Esophagus), Cleveland Clinic (pharynx), CDC (strep throat; sore throat), Mayo Clinic (sore throat; obstructive sleep apnea), MedlinePlus (eustachian tube; choking).",
    hashtags="#pharynx #respiratorysystem #anatomy #physiology #medicalstudent #nursing",
    shorts=[("Why Doesn't Food Go Into Your Lungs?", "Air and food share one tube in your throat. So why doesn't food fall into your lungs? A leaf of cartilage called the epiglottis folds down every time you swallow. 🫁"),
            ("Why Do Some People Stop Breathing in Sleep?", "In obstructive sleep apnea, relaxed throat muscles let the airway narrow or close during sleep, again and again. Loud snoring and daytime tiredness are common signs. 😴")]),
 "rs3": dict(
    day=dt.date(2026, 12, 21), intro=0, sting=("hook", 2.0),
    title="What Stops Food From Going Down the Wrong Pipe?",
    key="Epiglottis anatomy and function • What the epiglottis does when you swallow • Epiglottitis warning signs",
    about=("Respiratory system, part 3: the epiglottis, anatomy first, then physiology. Anatomy: where it sits (behind the base of the tongue, at the top of the larynx), "
           "its leaf shape with a free upper edge and a narrow stalk attached to the inside of the thyroid cartilage, the cricoid cartilage and hyoid bone nearby, "
           "why it is made of elastic cartilage (the same kind as the outer ear), the valleculae, the aryepiglottic folds around the laryngeal inlet, and its lining "
           "(stratified squamous on the front, ciliated respiratory lining lower on the back). Physiology: upright for breathing; during swallowing the larynx lifts, "
           "the epiglottis folds down over the airway, the vocal cords close and breathing pauses; the cough reflex as the backup. Problems: epiglottitis (now rare in "
           "children since the Hib vaccine), its warning signs and the tripod position, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "A tiny flap with one job"), ("shape", "Anatomy: shape + attachments"), ("cartilage", "Elastic cartilage, folds + lining"),
              ("breathing", "Physiology: breathing + swallowing"), ("epiglottitis", "Epiglottitis warning signs"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the larynx, your voice box.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System; 4.3 Connective Tissue: elastic cartilage; 23.3 The Mouth, Pharynx, and Esophagus), Cleveland Clinic (epiglottis), MedlinePlus (epiglottitis; choking), Mayo Clinic (epiglottitis; dysphagia), CDC (Hib vaccine).",
    hashtags="#epiglottis #respiratorysystem #anatomy #physiology #medicalstudent #nursing",
    shorts=[("Why Do You Cough When Food Goes the Wrong Way?", "A crumb slips past the epiglottis and touches the very sensitive lining of the larynx. The cough reflex fires: vocal cords close, pressure builds, and a burst of air blasts it out. 🫁"),
            ("Why Would Someone Lean Forward to Breathe?", "In epiglottitis the epiglottis swells and can block the airway. Leaning forward can make breathing easier. Drooling, a muffled voice and noisy breathing mean call your local emergency number. 🚨")]),
    "rs4": dict(
    day=dt.date(2026, 12, 22), intro=0, sting=("hook", 2.0),
    title="How Does Your Throat Make Your Voice?",
    key="Larynx anatomy and function • How the vocal cords make your voice • Laryngitis and hoarse voice warning signs",
    about=("Respiratory system, part 4: the larynx, your voice box, anatomy first, then physiology. Anatomy: where it sits (below the tongue and hyoid bone, "
           "joining the throat to the trachea, in front of the esophagus), its cartilage frame (thyroid cartilage and the Adam's apple, the cricoid ring, the arytenoid "
           "cartilages, the epiglottis), the inside view (false vocal cords, the ventricle, the true vocal cords and the rima glottidis), the layers of a vocal cord, "
           "the small muscles that open, close and stretch the cords, and the recurrent laryngeal nerve's detour into the chest. Physiology: breathing, making sound "
           "(vibration of the cords), pitch and loudness, how the throat, mouth, nose, tongue, teeth and lips shape words, and protecting the airway when you swallow. "
           "Problems: laryngitis and vocal cord nodules, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Two tiny folds that make your voice"), ("frame", "Anatomy: the cartilage frame"), ("inside", "Inside: vocal cords, muscles + nerve"),
              ("breathing", "Physiology: breathing, voice + pitch"), ("laryngitis", "Laryngitis + vocal cord nodules"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the trachea, your windpipe.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System: the larynx), Cleveland Clinic (larynx; vocal cord nodules), Mayo Clinic (laryngitis), MedlinePlus (hoarseness; laryngitis).",
    hashtags="#larynx #vocalcords #respiratorysystem #anatomy #physiology #medicalstudent",
    shorts=[("Why Does Your Voice Nerve Go Into Your Chest?", "The recurrent laryngeal nerve runs down into the chest, loops under the aorta on the left, then climbs back up to move your vocal cords. Damage can make the voice weak and hoarse. 🫁"),
            ("Why Does Your Voice Go Hoarse With a Cold?", "Laryngitis: the vocal cords swell and turn red, so they cannot vibrate smoothly. It usually gets better in a week or two with rest. Hoarse more than two weeks? See your doctor. Trouble breathing is an emergency. 🚨")]),
    "rs5": dict(
    day=dt.date(2026, 12, 23), intro=0, sting=("hook", 2.0),
    title="Why Doesn't Your Windpipe Ever Collapse?",
    key="Trachea anatomy and function • How the windpipe cleans the air you breathe • Croup and windpipe warning signs",
    about=("Respiratory system, part 5: the trachea, your windpipe, anatomy first, then physiology. Anatomy: where it sits (below the larynx, in front of the "
           "esophagus, down into the chest), its size (about 10-12 cm long and 2 cm wide), the 16-20 C-shaped hyaline cartilage rings and the connective tissue "
           "between them, the open back closed by the trachealis muscle, the layers of its wall, the ciliated lining with goblet cells, the carina and the two main "
           "bronchi (the right one wider, shorter and more vertical). Physiology: a clear path for air, trapping dust and germs in mucus, the mucociliary escalator, "
           "the cough, and how the soft back wall lets the esophagus expand when you swallow. Problems: croup in young children, how smoking damages the cilia, "
           "inhaled objects in the right bronchus, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "One tube for every breath"), ("rings", "Anatomy: C-shaped cartilage rings"), ("wall", "Wall, lining, carina + bronchi"),
              ("airflow", "Physiology: airflow, cleaning + cough"), ("croup", "Croup, smoking + inhaled objects"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the bronchial tree.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System: the trachea), Cleveland Clinic (trachea), Mayo Clinic (croup), CDC (health effects of smoking), MedlinePlus (foreign object inhaled; cough).",
    hashtags="#trachea #windpipe #respiratorysystem #anatomy #physiology #medicalstudent",
    shorts=[("Why Do Inhaled Peanuts End Up in the Right Lung?", "The windpipe splits into two main bronchi. The right one is wider, shorter and more vertical, so inhaled objects often fall down that side. Coughing, wheezing or trouble breathing need help fast. 🫁"),
            ("Why Does Croup Make a Barking Cough?", "Croup is usually a virus that swells the airway just below the vocal cords in young children. Noisy breathing at rest, drooling or blue lips mean call your local emergency number. 🚨")]),
    "rs6": dict(
    day=dt.date(2026, 12, 24), intro=0, sting=("hook", 2.0),
    title="Why Do Your Lungs Hide an Upside-Down Tree?",
    key="Bronchial tree anatomy and function • Bronchi vs bronchioles explained • What happens to your airways in asthma",
    about=("Respiratory system, part 6: the bronchial tree, anatomy first, then physiology. Anatomy: the trachea splitting into the right and left main bronchi, "
           "lobar bronchi (three on the right, two on the left), segmental bronchi and bronchopulmonary segments, about 23 generations of branching, cartilage rings "
           "turning into plates, the changing lining (cilia, goblet cells, club cells), bronchioles about 1 mm wide with no cartilage, terminal and respiratory "
           "bronchioles, alveolar ducts and alveoli, and the conducting vs respiratory zone with about 150 mL of dead space. Physiology: smooth muscle controlling "
           "airway width (bronchodilation and bronchoconstriction), air slowing down as the tree widens, and pulmonary arteries following the airways. Problems: "
           "asthma, how quick-relief and daily inhalers work, acute and chronic bronchitis, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "An upside-down tree in your chest"), ("lobar", "Anatomy: main, lobar + segmental bronchi"), ("cartilage", "Walls, lining + bronchioles"),
              ("muscle", "Physiology: airway muscle, airflow + blood"), ("asthma", "Asthma, inhalers + bronchitis"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the alveoli.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System: bronchial tree; 22.3 The Process of Breathing), NIH NHLBI (asthma), NIH StatPearls (physiology, lung), CDC (chest cold / acute bronchitis), Mayo Clinic (bronchitis).",
    hashtags="#bronchi #lungs #respiratorysystem #anatomy #physiology #medicalstudent",
    shorts=[("What Happens Inside Your Airways in Asthma?", "In an asthma flare the airway lining swells, the muscle around it tightens and extra mucus fills the space. Trouble speaking or blue lips mean call your local emergency number. 🫁"),
            ("How Many Times Does Your Windpipe Split?", "About 23 times: one tube becomes two, then four, then eight, ending in more than a thousand tiny branches in each lung that lead to air sacs. 🌳")]),
    "rs7": dict(
    day=dt.date(2026, 12, 25), intro=0, sting=("hook", 2.0),
    title="How Does Oxygen Get Into Your Blood?",
    key="Alveoli anatomy and function • How gas exchange works in the lungs • What surfactant does",
    about=("Respiratory system, part 7: the alveoli, anatomy first, then physiology. Anatomy: terminal and respiratory bronchioles, alveolar ducts and alveolar sacs, "
           "alveoli about 200 micrometers wide with alveolar pores, the capillary network, type I alveolar cells (about 97% of the surface), type II cells making "
           "surfactant, alveolar macrophages, the respiratory membrane about 0.5 micrometers thick, and a surface of about 70 square meters. Physiology: gas exchange, "
           "partial pressure gradients (oxygen about 104 mmHg in the alveoli vs about 40 mmHg in arriving blood), red blood cells loading oxygen, surfactant keeping "
           "alveoli open, and matching air and blood flow. Problems: pneumonia, emphysema (COPD), respiratory distress syndrome in premature babies, and when to call "
           "your doctor vs your local emergency number."),
    chapters=[("hook", "Hundreds of millions of air sacs"), ("sac", "Anatomy: sacs, capillaries + cells"), ("membrane", "The respiratory membrane"),
              ("exchange", "Physiology: gas exchange + surfactant"), ("pneumonia", "Pneumonia, emphysema + premature babies"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the lungs, their lobes and how much air they hold.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.1 Organs and Structures of the Respiratory System: alveoli; 22.4 Gas Exchange), NIH NHLBI (pneumonia, COPD, respiratory distress syndrome), NIH StatPearls (physiology, pulmonary), Mayo Clinic (emphysema), MedlinePlus (neonatal respiratory distress syndrome).",
    hashtags="#alveoli #lungs #respiratorysystem #anatomy #physiology #medicalstudent",
    shorts=[("How Thin Is the Wall Between Air and Blood?", "About half a micrometer: one flat lung cell, a shared membrane and one capillary cell. That is why oxygen can reach your blood in under a second. 🫁"),
            ("Why Do Premature Babies Struggle to Breathe?", "Their lungs may not have made enough surfactant yet, so the tiny air sacs collapse after every breath. Doctors can give surfactant and breathing support. 👶")]),
    "rs8": dict(
    day=dt.date(2026, 12, 26), intro=0, sting=("hook", 2.0),
    title="Why Is Your Left Lung Smaller Than Your Right?",
    key="Lung anatomy: lobes, fissures and the cardiac notch • How much air your lungs hold • What a spirometry test shows",
    about=("Respiratory system, part 8: the lungs, anatomy first, then physiology. Anatomy: two cone-shaped lungs with the heart between them, the apex above the "
           "collarbone and the base on the diaphragm, three lobes on the right and two on the left, the oblique and horizontal fissures, the cardiac notch and lingula, "
           "the hilum (bronchus, pulmonary artery and veins, nerves, lymph vessels), about ten bronchopulmonary segments in each lung, and the light, spongy tissue. "
           "Physiology: lung compliance, elastic recoil, spirometry, lung volumes (about 0.5 L tidal volume, about 3 L inspiratory reserve, about 1 L expiratory reserve, "
           "about 1.2 L residual volume, total lung capacity about 6 L). Problems: obstructive disease (COPD, asthma) vs restrictive disease (pulmonary fibrosis), "
           "smoking, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Your lungs are not twins"), ("lobes", "Anatomy: lobes, fissures + cardiac notch"), ("hilum", "Hilum, segments + lung shape"),
              ("compliance", "Physiology: stretch, recoil + lung volumes"), ("obstructive", "Spirometry: obstructive vs restrictive"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the rib cage and breathing muscles.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.2 The Lungs; 22.3 The Process of Breathing: lung volumes and capacities), NIH NHLBI (COPD, idiopathic pulmonary fibrosis, pulmonary function tests), CDC (smoking and lung health), Mayo Clinic (spirometry), MedlinePlus (pulmonary function tests).",
    hashtags="#lungs #lunganatomy #respiratorysystem #anatomy #physiology #medicalstudent",
    shorts=[("How Much Air Can Your Lungs Really Hold?", "About 6 liters in an average adult, yet a normal quiet breath moves only about half a liter. The rest is your reserve. 🫁"),
            ("Do Your Lungs Ever Completely Empty?", "No. About 1.2 liters always stays inside, even after the hardest breath out. It keeps your tiny air sacs from collapsing. 🫁")]),
    "rs9": dict(
    day=dt.date(2026, 12, 27), intro=0, sting=("hook", 2.0),
    title="Why Do Your Ribs Move When You Breathe?",
    key="Rib cage anatomy: true, false and floating ribs • Intercostal muscles • Pump handle and bucket handle breathing",
    about=("Respiratory system, part 9: the thoracic cage and breathing muscles, anatomy first, then physiology. Anatomy: 12 pairs of ribs, the sternum "
           "(manubrium, body, xiphoid process, sternal angle at the second rib), 12 thoracic vertebrae, costal cartilages, true ribs (1-7), false ribs (8-10) and "
           "floating ribs (11-12), the parts of a typical rib (head, neck, tubercle, shaft, costal groove with vein, artery and nerve), the rib joints with the spine, "
           "and the external, internal and innermost intercostal muscles. Physiology: pump-handle and bucket-handle rib movement, the diaphragm, passive quiet "
           "exhalation, forced exhalation with the internal intercostals and abdominal muscles, accessory muscles (sternocleidomastoid, scalenes), the tripod "
           "position, broken ribs, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Your ribs move with every breath"), ("types", "Anatomy: true, false + floating ribs"), ("external", "The intercostal muscles"),
              ("pump", "Physiology: pump handle + bucket handle"), ("accessory", "Hard breathing + the tripod position"), ("warning", "Broken ribs: doctor vs emergency")],
    nxt="Next: the pleura, the thin layers that let your lungs glide.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (7.5 The Thoracic Cage; 11.4 Axial Muscles: muscles of breathing; 22.3 The Process of Breathing), MedlinePlus (broken ribs; chest pain), Mayo Clinic (broken ribs), Cleveland Clinic (accessory muscles of respiration).",
    hashtags="#ribcage #anatomy #respiratorysystem #physiology #medicalstudent",
    shorts=[("Why Does Your Chest Get Bigger When You Breathe In?", "Your upper ribs lift the breastbone up and forward like a pump handle, and your lower ribs swing out like a bucket handle. Deeper and wider. 🫁"),
            ("Why Do People Lean on Their Knees When Out of Breath?", "The tripod position braces the shoulders, so neck and chest muscles can pull harder on the ribs for a bigger breath. 🫁")]),
    "rs10": dict(
    day=dt.date(2026, 12, 28), intro=0, sting=("hook", 2.0),
    title="What Keeps Your Lungs Stuck to Your Ribs?",
    key="Pleura anatomy: visceral and parietal pleura • How pleural fluid and negative pressure keep your lungs open • Pleurisy, pleural effusion and collapsed lung",
    about=("Respiratory system, part 10: the pleura, anatomy first, then physiology. Anatomy: the visceral pleura on the lung and the parietal pleura lining the chest "
           "wall, the pleural cavity and pleural fluid, the four parts of the parietal pleura (costal, diaphragmatic, mediastinal, cervical), the costodiaphragmatic "
           "recess, the pleural sleeve and pulmonary ligament at the lung root, and why only the parietal pleura feels pain. Physiology: surface tension holding the "
           "lung to the chest wall, the tug of war between lung recoil and the chest wall, negative intrapleural pressure, and how the lungs follow the ribs and "
           "diaphragm. Problems: pleurisy, pleural effusion and pneumothorax (collapsed lung), how doctors find them, and when to call your doctor vs your local "
           "emergency number."),
    chapters=[("hook", "Your lungs are not glued to your ribs"), ("layers", "Anatomy: visceral + parietal pleura"), ("nerves", "Pain nerves + pleural fluid"),
              ("slides", "Physiology: surface tension + negative pressure"), ("pleurisy", "Pleurisy, effusion + collapsed lung"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the diaphragm, your most important breathing muscle.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.2 The Lungs: pleura of the lungs; 22.3 The Process of Breathing: intrapleural pressure), MedlinePlus (pleurisy; pleural effusion; collapsed lung), Mayo Clinic (pneumothorax; pleurisy), Cleveland Clinic (pleura; pleural effusion), NIH NHLBI (pleural disorders).",
    hashtags="#pleura #lungs #respiratorysystem #anatomy #physiology",
    shorts=[("Why Can a Lung Suddenly Collapse?", "Your lung is held open by negative pressure in the thin space between the two layers of the pleura. If air leaks in, the lung springs inward: a pneumothorax. 🫁"),
            ("Why Does Pleurisy Hurt So Much When You Breathe?", "Inflamed pleural layers rub like sandpaper, and the outer layer is full of pain nerves, so every breath stabs. 🫁")]),
    "rs11": dict(
    day=dt.date(2026, 12, 29), intro=0, sting=("hook", 2.0),
    title="Why Does Your Belly Move When You Breathe?",
    key="Diaphragm anatomy and function • How the diaphragm makes you breathe • Hiccups, hiatal hernia and shoulder tip pain explained",
    about=("Respiratory system, part 11: the diaphragm, anatomy first, then physiology. Anatomy: the dome shape, the central tendon, its attachments to the breastbone, "
           "lower ribs and spine (the crura), its three openings for the inferior vena cava, the esophagus and the aorta, the phrenic nerves from C3 to C5, and why the "
           "right dome sits higher. Physiology: how contraction flattens the dome so air flows in, why quiet breathing out is passive, why your belly moves, and how the "
           "diaphragm helps you cough, sneeze and strain. Problems: hiccups, hiatal hernia, diaphragm paralysis and referred shoulder tip pain, and when to call your "
           "doctor vs your local emergency number."),
    chapters=[("hook", "One hidden breathing muscle"), ("tendon", "Anatomy: dome, tendon + attachments"), ("openings", "Three openings + the phrenic nerve"),
              ("contract", "Physiology: how it pulls air in"), ("hiccup", "Hiccups, hiatal hernia + shoulder pain"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: hemoglobin, the molecule that carries your oxygen.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (11.4 Axial muscles: the diaphragm; 22.3 The Process of Breathing), Cleveland Clinic (diaphragm; diaphragm paralysis; referred pain), Mayo Clinic (hiccups; hiatal hernia), MedlinePlus (hiccups; hiatal hernia).",
    hashtags="#diaphragm #breathing #respiratorysystem #anatomy #physiology",
    shorts=[("Why Do You Get Hiccups?", "A hiccup is a sudden spasm of the diaphragm. Air rushes in and the vocal cords snap shut: that snap is the hic. 🫁"),
            ("Why Can Your Shoulder Hurt from Your Diaphragm?", "The phrenic nerve that runs the diaphragm starts in the neck, near the nerves of the shoulder, so the brain can feel diaphragm irritation at the shoulder tip. 🫁")]),
    "rs12": dict(
    day=dt.date(2026, 12, 30), intro=0, sting=("hook", 2.0),
    title="How Does Oxygen Get from Your Lungs to Your Toes?",
    key="How red blood cells carry oxygen • Hemoglobin structure and function explained • Anemia, carbon monoxide and pulse oximeter explained",
    about=("Respiratory system, part 12: blood and hemoglobin, anatomy first, then physiology. Anatomy: the red blood cell, a flat disc with no nucleus, made in the red "
           "bone marrow and living about 120 days; hemoglobin, with four protein chains, four heme groups and four iron atoms, carrying four oxygen molecules. Physiology: "
           "how oxygen loads in the lungs and unloads in the tissues, why busy muscles get more oxygen, how carbon dioxide returns mostly as bicarbonate, and what the "
           "finger clip pulse oximeter measures. Problems: anemia and iron, carbon monoxide poisoning, cyanosis (blue lips), and when to call your doctor vs your local "
           "emergency number."),
    chapters=[("hook", "Trillions of oxygen carriers"), ("cell", "Anatomy: the red blood cell"), ("hemoglobin", "Hemoglobin, heme + iron"),
              ("loading", "Physiology: loading + unloading oxygen"), ("anemia", "Anemia, carbon monoxide + blue lips"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the brainstem, the control center that tells you to breathe.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (18.3 Erythrocytes; 22.5 Transport of Gases), NIH NHLBI (anemia; iron-deficiency anemia), CDC (carbon monoxide poisoning), MedlinePlus (cyanosis; pulse oximetry), Mayo Clinic (iron deficiency anemia).",
    hashtags="#hemoglobin #redbloodcells #oxygen #anatomy #physiology",
    shorts=[("Why Is Carbon Monoxide So Dangerous?", "Carbon monoxide grabs hemoglobin about 200 times more tightly than oxygen, so oxygen cannot get on board. You cannot see or smell it. 🩸"),
            ("What Does the Finger Clip at the Hospital Measure?", "A pulse oximeter shines red light through your fingertip to estimate how much of your hemoglobin is carrying oxygen. Normal is usually about 95% or higher. 🩸")]),
    "rs13": dict(
    day=dt.date(2026, 12, 31), intro=0, sting=("hook", 2.0),
    title="Who Tells You to Breathe When You're Asleep?",
    key="How the brain controls breathing • Brainstem, medulla and pons explained • Why you can't hold your breath forever, sleep apnea and opioids",
    about=("Respiratory system, part 13: the brainstem control of breathing, anatomy first, then physiology. Anatomy: the brainstem (midbrain, pons and medulla), "
           "the breathing centers in the medulla, the pons that fine tunes the rhythm, the signal path down the spinal cord and phrenic nerves to the diaphragm, the "
           "central chemoreceptors and the carotid body. Physiology: the automatic breathing rhythm, why rising carbon dioxide is the main trigger, why you cannot hold "
           "your breath forever, breathing during exercise, and voluntary control. Problems: sleep apnea, opioids slowing breathing, hyperventilation, the sleep study, "
           "and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Who breathes for you at night"), ("stem", "Anatomy: brainstem, medulla + pons"), ("central", "The sensors: medulla + carotid body"),
              ("rhythm", "Physiology: rhythm + the CO2 trigger"), ("apnea", "Sleep apnea, opioids + fast breathing"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: a new system, the skeleton, the frame that holds you up.",
    system="Respiratory system on The Anatomy Unfolded: one part per video, anatomy first, then physiology.",
    playlist="Respiratory System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (22.3 The Process of Breathing: respiratory rate and depth; 13.2 the brainstem), NIH NHLBI (sleep apnea), CDC (opioid overdose), MedlinePlus (hyperventilation; sleep apnea), Cleveland Clinic (brainstem; carotid body).",
    hashtags="#brainstem #breathing #respiratorysystem #anatomy #physiology",
    shorts=[("Why Can't You Hold Your Breath Forever?", "Rising carbon dioxide makes your brainstem's sensors fire harder and harder until it forces a breath. Never hold your breath in water. 🧠"),
            ("Why Does Your Breathing Speed Up When You Exercise?", "Working muscles make more carbon dioxide. Sensors in your brainstem and neck notice, and the brainstem orders faster, deeper breaths. 🧠")]),
"rs14": dict(
    day=dt.date(2027, 1, 1), intro=0, sting=("hook", 2.0),
    title="What Is Your Skeleton Actually Doing All Day?",
    key="The 206 bones of the human body • Skeletal system explained • Why babies have more bones than adults, bone marrow and osteoporosis",
    about=("Musculoskeletal system, part 1: a tour of the whole skeleton, anatomy first, then physiology. Anatomy: the 206 bones by region (skull 22, ear bones 6, "
           "hyoid 1, spine 26, ribs and breastbone 25, shoulders and arms 64, hips and legs 62), the axial and appendicular skeleton, the five bone shapes, inside a "
           "long bone (compact bone, spongy bone, red and yellow marrow, growth plate), the newborn skull and soft spots, and how bones fuse as you grow. Physiology: "
           "the five jobs of the skeleton (support, protection, movement, making blood, storing calcium) and bone remodeling by osteoclasts and osteoblasts. "
           "Problems: fractures, osteoporosis, keeping bones strong, and when to call your doctor vs your local emergency number."),
    chapters=[("hook", "Where did your extra bones go?"), ("map", "Anatomy: all 206 bones by region"), ("shapes", "Bone shapes + inside a long bone"),
              ("support", "Physiology: the 5 jobs of bone"), ("remodel", "Living bone, fractures + osteoporosis"), ("warning", "When to call a doctor vs emergency")],
    nxt="Next: the skull, all 22 bones, one by one.",
    system="Musculoskeletal system on The Anatomy Unfolded: bones first (every region), then muscles, then joints and cartilage.",
    playlist="Skeletal System",
    tail="⚠️ Educational content only, not medical advice. If you have symptoms, see your doctor. In an emergency, call 911 or your local emergency number.",
    sources="Sources: OpenStax Anatomy & Physiology 2e (6.1 functions of the skeletal system; 6.2 bone classification; 6.3 bone structure; 6.4 bone formation and development; 6.5 fractures; 7.1 divisions of the skeletal system), NIH NIAMS (osteoporosis), NIH Office of Dietary Supplements (calcium), MedlinePlus (fontanelles; fractures), Cleveland Clinic (skeletal system).",
    hashtags="#skeleton #bones #anatomy #physiology #skeletalsystem",
    shorts=[("Why Do Babies Have More Bones Than Adults?", "A newborn has nearly 300 bone pieces. Many, like the skull plates and the hip bone, fuse as you grow, leaving about 206. 🦴"),
            ("Is Your Skeleton Really Alive?", "Yes. Osteoclasts clear away old bone, osteoblasts build new bone, and red marrow makes millions of blood cells every second. 🦴")]),
}
c = CFG[EID]
SCR = json.load(open(HERE.parent / EID / "script.json"))
INTRO = c.get("intro", 3.6)
start, t = {}, INTRO
for s in SCR:
    start[s["id"]] = t
    with wave.open(str(HERE.parent / EID / "audio" / f"{s['id']}.wav")) as w:
        t += w.getnframes() / w.getframerate()
    if c.get("sting") and s["id"] == c["sting"][0]:
        t += c["sting"][1]          # cold-open logo after the hook
stamp = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
chap = "\n".join(f"{stamp(0 if n == 0 else start[i])} {name}" for n, (i, name) in enumerate(c["chapters"]))
FOOT = f"""{c.get('system', 'Cardiovascular system on The Anatomy Unfolded: anatomy → physiology → diseases → emergencies.')}
{c['nxt']}

{c.get('tail', FOOT_TAIL)}
{c['sources']}

{c['hashtags']}"""
q = json.load(open(REPO / "queue.json"))
q = [x for x in q if not x["id"].startswith(EID)]
shutil.copy(OUT / f"final_{EID}.mp4", REPO / f"{EID}.mp4")
shutil.copy(OUT / f"{EID}_thumb.jpg", REPO / f"{EID}_thumb.jpg")
iso = lambda hh: dt.datetime.combine(c["day"], dt.time(*hh), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
q.append({"id": EID, "kind": "video", "file": f"{EID}.mp4", "thumbnail": f"{EID}_thumb.jpg", "title": c["title"],
          "description": f"{c['key']}\n\n{c['about']}\n\nCHAPTERS\n{chap}\n\n{FOOT}", "tags": [EID, "the anatomy unfolded"],
          "playlist": c.get("playlist", "Cardiovascular System"), "publish_at": iso((10, 0)), "youtube_id": None})
for k, (title, cap) in enumerate(c["shorts"]):
    f = f"{EID}_short{k + 1}.mp4"
    shutil.copy(OUT / f, REPO / f)
    q.append({"id": f"{EID}_short{k + 1}", "kind": "short", "file": f, "thumbnail": None, "title": f"{title} #Shorts",
              "description": f"{c['about']}\n\nFull video: \"{c['title']}\" on The Anatomy Unfolded.\n{FOOT} #shorts", "tags": [EID, "shorts"], "playlist": None,
              "publish_at": iso((6, 30) if k == 0 else (15, 30)), "youtube_id": None, "_cap": cap})
json.dump(q, open(REPO / "queue.json", "w"), indent=1, ensure_ascii=False)
print(chap)
