"""Owner (2 Nov 2026): search keywords + tags on EVERY upload (videos AND Shorts), and on Instagram/Facebook.
YouTube: description line 1 = 3 exact search phrases, rich tags (<= 480 chars), 3 hashtags at the end.
Instagram/Facebook: keyword first line, keywords in the caption text, 8-12 hashtags."""
import json
from pathlib import Path

Q = Path(__file__).resolve().parents[2] / "explainer_queue" / "queue.json"
BASE = ["anatomy and physiology", "human anatomy", "medical animation", "mbbs", "nursing", "biology",
        "medical students", "cardiovascular system", "the anatomy unfolded"]
EP = {
 "heart_anatomy_v2": (["Heart anatomy", "Anatomy of the heart", "Heart chambers and valves"],
    ["heart anatomy", "anatomy of the heart", "heart chambers", "heart valves", "structure of the heart", "4 chambers of the heart",
     "left ventricle", "right ventricle", "atria", "chordae tendineae", "pericardium", "heart wall layers", "cardiac anatomy"],
    ["#heartanatomy", "#anatomy", "#heart"]),
 "heart_physiology": (["Heart physiology", "Cardiac cycle", "Lub dub heart sounds"],
    ["heart physiology", "cardiac cycle", "systole and diastole", "heart sounds", "lub dub", "how the heart works",
     "blood flow through the heart", "cardiac output", "pulmonary circulation", "systemic circulation", "heart valves closing"],
    ["#physiology", "#cardiaccycle", "#heart"]),
 "heart_electrical": (["Heart electrical system", "Cardiac conduction system", "SA node"],
    ["electrical conduction system of the heart", "cardiac conduction system", "sa node", "av node", "bundle of his",
     "purkinje fibers", "ecg explained", "p wave qrs t wave", "heart pacemaker", "how the heart beats", "heart rate"],
    ["#ecg", "#cardiology", "#heart"]),
 "heart_attack": (["Heart attack", "Heart attack symptoms", "What happens during a heart attack"],
    ["heart attack", "myocardial infarction", "heart attack symptoms", "heart attack warning signs", "coronary artery disease",
     "plaque and blood clot", "heart attack vs cardiac arrest", "cardiac arrest", "chest pain", "time is muscle", "heart attack treatment"],
    ["#heartattack", "#cardiology", "#health"]),
 "blood_vessels": (["Blood vessels", "Arteries vs veins", "Capillaries"],
    ["blood vessels", "arteries vs veins", "arteries veins capillaries", "capillary exchange", "vein valves",
     "artery wall layers", "tunica intima media externa", "pulmonary artery", "circulatory system", "blood circulation"],
    ["#bloodvessels", "#anatomy", "#circulation"]),
 "blood_pressure": (["Blood pressure", "Systolic and diastolic", "What does 120/80 mean"],
    ["blood pressure", "blood pressure explained", "systolic and diastolic", "what does 120/80 mean", "normal blood pressure",
     "how blood pressure is measured", "baroreceptors", "baroreceptor reflex", "raas", "renin angiotensin aldosterone system",
     "blood pressure physiology"],
    ["#bloodpressure", "#physiology", "#health"]),
 "high_blood_pressure": (["High blood pressure", "Hypertension explained", "Silent killer"],
    ["high blood pressure", "hypertension", "hypertension explained", "silent killer", "high blood pressure symptoms",
     "causes of high blood pressure", "primary and secondary hypertension", "left ventricular hypertrophy",
     "hypertensive crisis", "how to lower blood pressure", "blood pressure 130/80"],
    ["#hypertension", "#bloodpressure", "#health"]),
 "heart_failure": (["Heart failure", "Congestive heart failure", "Heart failure symptoms"],
    ["heart failure", "congestive heart failure", "heart failure symptoms", "what is heart failure", "ejection fraction",
     "left sided heart failure", "right sided heart failure", "pitting edema", "bnp test", "echocardiogram",
     "cardiomyopathy", "heart failure treatment"],
    ["#heartfailure", "#cardiology", "#heart"]),
 "arrhythmia": (["Arrhythmia", "Heart skipping beats", "Atrial fibrillation"],
    ["arrhythmia", "heart skipping beats", "atrial fibrillation", "afib", "tachycardia", "bradycardia", "ventricular fibrillation", "palpitations", "premature beats", "irregular heartbeat", "normal heart rate", "cardiac arrest"],
    ["#arrhythmia", "#afib", "#heart"]),
 "heart_valves": (["Heart valve disease", "Valve stenosis and regurgitation", "Heart murmur"],
    ["heart valve disease", "heart valves", "aortic stenosis", "mitral regurgitation", "valve stenosis", "valve regurgitation", "heart murmur", "rheumatic heart disease", "valve replacement", "echocardiogram", "tricuspid pulmonary mitral aortic"],
    ["#heartvalves", "#cardiology", "#heart"]),
 "lung_anatomy": (["Lung anatomy", "Respiratory system", "Alveoli"],
    ["lung anatomy", "respiratory system", "alveoli", "trachea", "bronchi", "bronchioles", "lobes of the lung", "cardiac notch", "pleura", "diaphragm", "right lung vs left lung", "gas exchange"],
    ["#lunganatomy", "#lungs", "#respiratorysystem"]),
 "how_breathing_works": (["How breathing works", "Diaphragm breathing", "Inhalation and exhalation"],
    ["how breathing works", "mechanism of breathing", "diaphragm", "inhalation and exhalation", "respiratory physiology", "intercostal muscles", "boyles law", "control of breathing", "respiratory rate", "tidal volume", "hemoglobin oxygen", "carbon dioxide breathing"],
    ["#breathing", "#respiratorysystem", "#lungs"]),
 "asthma": (["Asthma", "Asthma attack", "Asthma symptoms"],
    ["asthma", "asthma attack", "asthma symptoms", "asthma triggers", "what is asthma", "asthma inhaler", "reliever vs preventer inhaler", "wheezing", "spirometry", "bronchospasm", "peak flow", "asthma treatment"],
    ["#asthma", "#respiratorysystem", "#lungs"]),
 "pneumonia": (["Pneumonia", "Pneumonia symptoms", "Lung infection"],
    ["pneumonia", "pneumonia symptoms", "what is pneumonia", "lung infection", "bacterial pneumonia", "viral pneumonia", "alveoli", "chest x-ray", "pneumonia treatment", "pneumococcal vaccine", "streptococcus pneumoniae", "respiratory infection"],
    ["#pneumonia", "#lunginfection", "#lungs"]),
 "copd": (["COPD", "Emphysema", "Chronic bronchitis"],
    ["copd", "what is copd", "emphysema", "chronic bronchitis", "copd symptoms", "smoking and lungs", "chronic obstructive pulmonary disease", "spirometry", "copd treatment", "indoor air pollution", "quit smoking", "lung disease"],
    ["#copd", "#lungs", "#quitsmoking"]),
 "brain": (["Brain anatomy", "Parts of the brain", "Brain lobes explained"],
    ["brain anatomy", "parts of the brain", "brain lobes", "frontal lobe", "parietal lobe", "temporal lobe", "occipital lobe", "cerebellum", "brainstem", "hippocampus", "thalamus", "amygdala", "meninges", "cerebrospinal fluid", "nervous system", "phineas gage"],
    ["#brain", "#neuroscience", "#nervoussystem"]),
 "neuron": (["How neurons work", "Action potential explained", "Synapse and neurotransmitters"],
    ["how neurons work", "how brain cells talk", "neuron structure", "action potential", "synapse", "neurotransmitters", "dopamine", "serotonin", "acetylcholine", "myelin sheath", "dendrites and axon", "nerve signal", "reflex arc", "nervous system"],
    ["#neurons", "#neuroscience", "#nervoussystem"]),
 "spine": (["Spinal cord anatomy", "Spinal reflex explained", "Cauda equina"],
    ["spinal cord anatomy", "what does the spinal cord do", "spinal cord function", "spinal reflex", "knee jerk reflex", "reflex arc", "cauda equina", "gray matter and white matter", "dorsal and ventral roots", "meninges", "cerebrospinal fluid", "spinal cord injury", "spinal nerves", "nervous system"],
    ["#spinalcord", "#nervoussystem", "#reflex"]),
 "autonomic": (["Autonomic nervous system", "Sympathetic vs parasympathetic", "Vagus nerve"],
    ["autonomic nervous system", "sympathetic vs parasympathetic", "fight or flight", "rest and digest", "vagus nerve", "vagal tone", "parasympathetic nervous system", "sympathetic nervous system", "acetylcholine", "norepinephrine", "ganglion", "why do people faint", "how the heart rate is controlled", "nervous system"],
    ["#autonomicnervoussystem", "#vagusnerve", "#nervoussystem"]),
 "endocrine": (["Endocrine system explained", "Hormones and glands", "Pituitary, thyroid, adrenal, pancreas"],
    ["endocrine system", "what does the endocrine system do", "hormones explained", "endocrine glands", "pituitary gland", "thyroid gland", "adrenal gland", "cortisol and adrenaline", "insulin and glucagon", "hypothalamus", "feedback loop", "master gland", "metabolism", "anatomy and physiology"],
    ["#endocrinesystem", "#hormones", "#physiology"]),
 "digestive": (["Digestive system explained", "How digestion works", "Stomach and small intestine"],
    ["digestive system", "how does digestion work", "digestive system explained", "stomach acid", "why stomach doesn't digest itself", "small intestine", "villi", "bile and pancreatic enzymes", "peristalsis", "large intestine", "gut bacteria", "how long does digestion take", "anatomy and physiology"],
    ["#digestivesystem", "#digestion", "#stomach"]),
 "kidney": (["How kidneys work", "Nephron and urine formation", "Kidney anatomy"],
    ["how do kidneys work", "kidney anatomy", "kidney function", "nephron", "glomerulus", "urine formation", "tubular reabsorption", "renal artery and vein", "erythropoietin", "renin", "urinary system", "ureter bladder urethra", "anatomy and physiology"],
    ["#kidneys", "#urinarysystem", "#nephron"]),
 "immune": (["Immune system explained", "Innate vs adaptive immunity", "T cells and B cells"],
    ["how does the immune system work", "immune system explained", "innate vs adaptive immunity", "inflammation", "neutrophils", "macrophages", "t cells", "b cells and antibodies", "memory cells", "how vaccines work", "lymph nodes", "white blood cells", "anatomy and physiology"],
    ["#immunesystem", "#immunity", "#tcells"]),
 "skin": (["Skin anatomy explained", "Layers of the skin", "Melanin and keratin"],
    ["what does skin do", "skin anatomy", "layers of the skin", "epidermis dermis hypodermis", "keratin", "melanin", "melanocytes", "sweat glands", "sebaceous glands", "collagen", "vitamin D from sunlight", "why skin cells are dead", "anatomy and physiology"],
    ["#skin", "#skinanatomy", "#melanin"]),
 "musc": (["Musculoskeletal system explained", "Bones and muscles", "How muscles contract"],
    ["musculoskeletal system", "how do bones and muscles work", "how many bones do babies have", "206 bones", "bone remodeling", "tendons and ligaments", "joints", "types of muscle", "how muscles contract", "biceps and triceps", "actin and myosin", "skeletal muscle", "anatomy and physiology"],
    ["#musculoskeletal", "#bones", "#muscles"]),
 "lymph": (["Lymphatic system explained", "Lymph nodes", "How lymph drains"],
    ["lymphatic system", "what does the lymphatic system do", "lymph nodes", "what is lymph", "lymphatic drainage", "lymphedema", "spleen thymus tonsils", "lacteals", "subclavian vein", "swollen lymph nodes", "interstitial fluid", "immune system", "anatomy and physiology"],
    ["#lymphaticsystem", "#lymphnodes", "#lymph"]),
 "eye": (["How the eye works", "Retina, rods and cones", "The blind spot"],
    ["how does the eye see", "eye anatomy", "how the eye works", "retina rods and cones", "why image is upside down on the retina", "blind spot", "optic nerve", "cornea pupil iris lens", "fovea", "color vision cones", "vision explained", "senses", "anatomy and physiology"],
    ["#eyeanatomy", "#vision", "#retina"]),
 "blood": (["What is blood made of", "Red blood cells, white blood cells and platelets", "Blood types explained"],
    ["what is blood made of", "blood components", "plasma", "red blood cells", "white blood cells", "platelets", "hemoglobin", "bone marrow", "how does blood clot", "blood types", "o negative universal donor", "anemia", "donating blood"],
    ["#blood", "#hematology", "#bloodtypes"]),
 "bpress": (["High blood pressure explained", "What do blood pressure numbers mean", "Systolic and diastolic"],
    ["blood pressure", "high blood pressure", "hypertension", "what do blood pressure numbers mean", "systolic and diastolic", "normal blood pressure", "120 over 80", "how to measure blood pressure", "blood pressure stages", "silent killer", "how to lower blood pressure", "hypertensive crisis", "cardiovascular system"],
    ["#bloodpressure", "#hypertension", "#hearthealth"]),
 "vessels": (["Arteries, veins and capillaries explained", "Blood vessels anatomy and function", "Varicose veins and DVT"],
    ["blood vessels", "arteries veins and capillaries", "difference between arteries and veins", "artery wall layers", "tunica intima media externa", "capillary exchange", "vein valves", "skeletal muscle pump", "varicose veins", "deep vein thrombosis", "dvt symptoms", "blood clot in leg", "cardiovascular system"],
    ["#bloodvessels", "#arteries", "#veins"]),
 "heart7": (["Cardiac cycle explained", "Normal ECG waves P QRS T", "Cardiac output and stroke volume"],
    ["cardiac cycle", "systole and diastole", "ecg explained", "how to read an ecg", "p wave qrs complex t wave", "pr interval", "cardiac output", "stroke volume", "heart rate", "vagus nerve heart", "electrocardiogram", "normal sinus rhythm", "cardiovascular system"],
    ["#cardiaccycle", "#ecg", "#cardiology"]),
 "bls": (["How to do CPR", "BLS step by step 2025 AHA", "Infant CPR and choking"],
    ["how to do cpr", "cpr step by step", "bls", "basic life support", "aha 2025 guidelines", "cpr compression rate and depth", "how to use an aed", "infant cpr", "child cpr", "choking first aid", "back blows and abdominal thrusts", "hands only cpr", "bls certification"],
    ["#cpr", "#bls", "#firstaid"]),
 "heart8": (["Main arteries and veins of the body", "Pulse points", "Fetal circulation"],
    ["arteries and veins", "major arteries of the body", "major veins of the body", "aorta branches", "aortic arch", "pulse points", "how to check your pulse", "fetal circulation", "foramen ovale", "ductus arteriosus", "renin angiotensin aldosterone system", "edema causes", "deep vein thrombosis"],
    ["#arteries", "#veins", "#anatomy"]),
 "heart9": (["Stroke warning signs FAST", "Peripheral artery disease", "Rheumatic heart disease"],
    ["stroke symptoms", "stroke warning signs", "fast stroke", "ischemic vs hemorrhagic stroke", "mini stroke tia", "carotid artery disease", "afib and stroke", "peripheral artery disease", "claudication", "rheumatic fever", "strep throat complications", "why do people faint", "orthostatic hypotension", "low blood pressure symptoms"],
    ["#stroke", "#heartdisease", "#anatomy"]),
 "rs14": (["The 206 bones of the human body", "What does your skeleton actually do", "Why babies have more bones than adults"],
    ["skeletal system", "206 bones", "human skeleton", "bones of the human body", "axial skeleton", "appendicular skeleton", "types of bones", "long bone structure", "bone marrow", "why do babies have more bones", "fontanelle soft spot", "bone remodeling", "osteoclasts and osteoblasts", "osteoporosis", "broken bone"],
    ["#skeleton", "#anatomy", "#bones"]),
 "rs13": (["How the brain controls breathing", "Who tells you to breathe when you are asleep", "Why you can't hold your breath forever"],
    ["brainstem", "how the brain controls breathing", "respiratory center", "medulla oblongata", "pons", "breathing rhythm", "central chemoreceptors", "carotid body", "carbon dioxide and breathing", "why can't you hold your breath", "breathing during exercise", "central sleep apnea", "sleep apnea", "opioids and breathing", "hyperventilation"],
    ["#brainstem", "#anatomy", "#respiratorysystem"]),
 "rs12": (["How red blood cells carry oxygen", "How does oxygen get from your lungs to your body", "Hemoglobin and carbon monoxide explained"],
    ["red blood cells", "hemoglobin", "hemoglobin structure", "how hemoglobin carries oxygen", "heme and iron", "oxygen transport in blood", "bohr effect", "carbon dioxide transport", "bicarbonate", "pulse oximeter", "oxygen saturation", "anemia", "iron deficiency anemia", "carbon monoxide poisoning", "cyanosis blue lips"],
    ["#hemoglobin", "#anatomy", "#respiratorysystem"]),
 "rs11": (["Diaphragm anatomy and function", "Why does your belly move when you breathe", "Hiccups and hiatal hernia explained"],
    ["diaphragm anatomy", "diaphragm function", "how the diaphragm works", "central tendon", "phrenic nerve", "c3 c4 c5 keeps the diaphragm alive", "diaphragm openings", "belly breathing", "diaphragmatic breathing", "why do we get hiccups", "hiatal hernia", "diaphragm paralysis", "shoulder tip pain", "breathing muscles", "respiratory system"],
    ["#diaphragm", "#anatomy", "#respiratorysystem"]),
 "rs10": (["Pleura anatomy and function", "What keeps your lungs stuck to your ribs", "Pleurisy and collapsed lung explained"],
    ["pleura anatomy", "visceral and parietal pleura", "pleural cavity", "pleural fluid", "costodiaphragmatic recess", "pulmonary ligament", "intrapleural pressure", "negative pressure lungs", "surface tension lungs", "pleurisy", "pleural effusion", "pneumothorax", "collapsed lung", "why does it hurt to breathe", "respiratory system"],
    ["#pleura", "#anatomy", "#respiratorysystem"]),
 "rs9": (["Rib cage anatomy", "Why do your ribs move when you breathe", "Intercostal muscles and breathing"],
    ["rib cage anatomy", "thoracic cage", "true false and floating ribs", "sternum anatomy", "sternal angle", "parts of a rib", "intercostal muscles", "external intercostal muscles", "pump handle and bucket handle", "muscles of breathing", "accessory muscles of respiration", "tripod position", "forced expiration", "broken rib", "respiratory system"],
    ["#ribcage", "#anatomy", "#respiratorysystem"]),
 "rs8": (["Lung anatomy lobes and fissures", "Why is the left lung smaller", "Lung volumes and capacities"],
    ["lung anatomy", "lobes of the lungs", "why is the left lung smaller", "cardiac notch", "lingula", "hilum of the lung", "bronchopulmonary segments", "lung fissures", "lung compliance", "lung volumes and capacities", "residual volume", "spirometry", "obstructive vs restrictive lung disease", "pulmonary fibrosis", "respiratory system"],
    ["#lungs", "#anatomy", "#respiratorysystem"]),
 "rs7": (["Alveoli anatomy and function", "How gas exchange works in the lungs", "What does surfactant do"],
    ["alveoli", "alveoli function", "gas exchange", "gas exchange in the lungs", "respiratory membrane", "type 1 alveolar cells", "type 2 alveolar cells", "surfactant", "alveolar macrophages", "partial pressure of oxygen", "external respiration", "pneumonia", "emphysema", "respiratory distress syndrome", "respiratory system"],
    ["#alveoli", "#anatomy", "#respiratorysystem"]),
 "rs6": (["Bronchial tree anatomy and function", "Bronchi vs bronchioles", "What happens in an asthma attack"],
    ["bronchial tree", "bronchi", "bronchioles", "bronchi vs bronchioles", "bronchial tree anatomy", "lobar bronchi", "segmental bronchi", "bronchopulmonary segments", "conducting zone", "respiratory zone", "dead space", "bronchoconstriction", "asthma airways", "bronchitis", "respiratory system"],
    ["#bronchi", "#anatomy", "#respiratorysystem"]),
 "rs5": (["Trachea anatomy and function", "Why the windpipe has cartilage rings", "Croup barking cough"],
    ["trachea", "trachea anatomy", "windpipe", "trachea function", "tracheal cartilage rings", "c shaped cartilage", "trachealis muscle", "carina", "right vs left main bronchus", "mucociliary escalator", "cilia and mucus", "croup", "croup cough", "smoking and cilia", "respiratory system"],
    ["#trachea", "#anatomy", "#respiratorysystem"]),
 "rs4": (["Larynx anatomy and function", "How do vocal cords make sound", "Laryngitis hoarse voice"],
    ["larynx", "larynx anatomy", "voice box", "vocal cords", "how do vocal cords work", "thyroid cartilage", "adams apple", "cricoid cartilage", "arytenoid cartilage", "recurrent laryngeal nerve", "how is voice produced", "laryngitis", "vocal cord nodules", "hoarse voice", "respiratory system"],
    ["#larynx", "#anatomy", "#respiratorysystem"]),
 "rs3": (["Epiglottis anatomy and function", "What does the epiglottis do", "Epiglottitis symptoms"],
    ["epiglottis", "epiglottis function", "what does the epiglottis do", "epiglottis anatomy", "elastic cartilage", "thyroid cartilage", "vallecula", "aryepiglottic fold", "how swallowing works", "food went down the wrong pipe", "why do i choke when i eat", "epiglottitis", "epiglottitis symptoms", "respiratory system"],
    ["#epiglottis", "#anatomy", "#respiratorysystem"]),
 "rs2": (["Pharynx anatomy and function", "Nasopharynx oropharynx laryngopharynx", "How swallowing works"],
    ["pharynx anatomy", "anatomy of the pharynx", "parts of the pharynx", "nasopharynx", "oropharynx", "laryngopharynx", "pharyngeal constrictor muscles", "adenoids and tonsils", "eustachian tube", "how swallowing works", "epiglottis", "strep throat vs sore throat", "obstructive sleep apnea", "respiratory system"],
    ["#pharynx", "#anatomy", "#respiratorysystem"]),
 "rs1": (["Nose anatomy and function", "Nasal cavity and paranasal sinuses", "How the nose filters and warms air"],
    ["nose anatomy", "anatomy of the nose", "nasal cavity", "nasal conchae", "turbinates", "nasal septum", "paranasal sinuses", "frontal ethmoid sphenoid maxillary sinus", "olfactory nerve", "how does smell work", "cilia and mucus", "why do nosebleeds happen", "sinusitis", "respiratory system"],
    ["#nose", "#anatomy", "#respiratorysystem"]),
 "resp1": (["Respiratory system anatomy", "Parts of the respiratory system", "Anatomy of the lungs"],
    ["respiratory system", "respiratory system anatomy", "parts of the respiratory system", "upper and lower respiratory tract", "nasal cavity", "paranasal sinuses", "pharynx", "epiglottis", "larynx and vocal cords", "trachea and bronchi", "bronchial tree", "alveoli", "lung lobes and fissures", "pleura", "diaphragm"],
    ["#respiratorysystem", "#lungs", "#anatomy"]),
 "acls": (["ACLS explained", "Cardiac arrest algorithm 2025 AHA", "Code blue in hospital"],
    ["acls", "advanced cardiovascular life support", "acls algorithm", "cardiac arrest algorithm", "aha 2025 guidelines", "ventricular fibrillation", "asystole and pea", "epinephrine in cardiac arrest", "amiodarone", "hs and ts", "rosc", "code blue", "bradycardia and tachycardia algorithm"],
    ["#acls", "#cardiacarrest", "#codeblue"]),
 "heart3": (["Heart disease explained", "Heart attack warning signs", "How to prevent heart disease"],
    ["heart disease", "heart attack symptoms", "heart attack warning signs", "atherosclerosis", "plaque in arteries", "coronary artery disease", "heart failure symptoms", "atrial fibrillation", "aortic stenosis", "how to prevent heart disease", "heart attack in women", "cholesterol and heart disease", "cardiovascular system"],
    ["#heartdisease", "#heartattack", "#hearthealth"]),
 "heart2": (["How does the heart work", "Blood flow through the heart", "Heart conduction system and heart sounds"],
    ["how does the heart work", "blood flow through the heart", "pulmonary and systemic circulation", "double circulation", "sa node", "heart conduction system", "av node", "purkinje fibers", "what makes the heart beat", "lub dub heart sounds", "normal resting heart rate", "cardiac cycle", "cardiovascular system"],
    ["#howtheheartworks", "#cardiology", "#heart"]),
 "heart1": (["Heart anatomy explained", "Chambers and valves of the heart", "Layers of the heart wall"],
    ["heart anatomy", "anatomy of the heart", "chambers of the heart", "heart valves", "where is the heart located", "pericardium", "layers of the heart wall", "epicardium myocardium endocardium", "coronary arteries", "tricuspid mitral pulmonary aortic valve", "why is the left ventricle thicker", "cardiovascular system", "anatomy and physiology"],
    ["#heartanatomy", "#cardiology", "#heart"]),
 "levels": (["Levels of organization in the human body", "Chemical to organism", "Anatomy basics"],
    ["levels of organization", "levels of organization in the human body", "chemical cellular tissue organ organ system organism", "what is an organ", "what is a tissue", "organ systems", "11 organ systems", "how many organ systems in the human body", "cell to organism", "structural organization of the human body", "anatomy basics", "anatomy and physiology"],
    ["#levelsoforganization", "#anatomy", "#biology"]),
 "tissue": (["4 types of tissue", "Epithelial connective muscle nervous tissue", "Histology basics"],
    ["types of tissue", "4 types of tissue", "what is a tissue", "epithelial tissue", "connective tissue", "muscle tissue", "nervous tissue", "skeletal cardiac smooth muscle", "intercalated discs", "histology", "how do wounds heal", "levels of organization", "anatomy and physiology"],
    ["#histology", "#tissues", "#anatomy"]),
 "mitosis": (["How do cells divide", "Mitosis phases explained", "Cell cycle and cell division"],
    ["how do cells divide", "mitosis", "phases of mitosis", "prophase metaphase anaphase telophase", "cell division", "cell cycle", "interphase", "cytokinesis", "sister chromatids", "spindle fibers", "mitosis vs meiosis", "how many chromosomes do humans have", "cell biology"],
    ["#mitosis", "#celldivision", "#cellbiology"]),
 "energy": (["How cells make energy", "Cellular respiration and ATP", "Mitochondria explained"],
    ["how do cells make energy", "cellular respiration", "atp", "mitochondria", "glycolysis", "krebs cycle", "citric acid cycle", "electron transport chain", "atp synthase", "why do we need oxygen", "oxidative phosphorylation", "cell biology"],
    ["#cellularrespiration", "#mitochondria", "#atp"]),
 "dna": (["How DNA makes proteins", "Transcription and translation", "Protein synthesis explained"],
    ["how does dna make proteins", "protein synthesis", "transcription and translation", "dna to rna to protein", "central dogma", "mrna", "ribosome", "trna", "codon", "chromosomes and histones", "double helix", "gene expression", "cell biology"],
    ["#dna", "#proteinsynthesis", "#genetics"]),
 "cell": (["What is a cell", "Parts of a cell and their functions", "Cell organelles explained"],
    ["what is a cell", "parts of a cell", "cell organelles", "cell structure and function", "nucleus", "mitochondria", "cell membrane", "ribosomes", "golgi apparatus", "lysosomes", "endoplasmic reticulum", "animal cell", "cell biology"],
    ["#cellbiology", "#partsofacell", "#organelles"]),
 "repro": (["How reproduction works", "Ovulation and fertilization", "Reproductive system anatomy"],
    ["how does reproduction work", "reproductive system", "female reproductive system", "male reproductive system", "ovulation", "fertilization", "implantation", "how many eggs is a woman born with", "how does sperm fertilize an egg", "menstrual cycle", "blastocyst", "anatomy and physiology"],
    ["#reproductivesystem", "#ovulation", "#fertilization"]),
 "smelltaste": (["How smell and taste work", "Taste buds and the 5 basic tastes", "Why food tastes bland"],
    ["how do smell and taste work", "taste buds", "sense of smell", "sense of taste", "olfactory system", "five basic tastes", "umami", "tongue map myth", "why food tastes bland when sick", "loss of smell and taste", "flavor taste and smell", "olfactory bulb", "anatomy and physiology"],
    ["#smellandtaste", "#tastebuds", "#senses"]),
 "ear": (["How hearing works", "Ear anatomy", "Cochlea and hair cells"],
    ["how do we hear", "ear anatomy", "how hearing works", "parts of the ear", "smallest bone in the body", "malleus incus stapes", "cochlea", "hair cells", "eardrum", "semicircular canals", "why do you get dizzy after spinning", "noise induced hearing loss", "anatomy and physiology"],
    ["#earanatomy", "#hearing", "#cochlea"]),
}


def tags_for(eid, short=False):
    kw, tags, _ = EP[eid]
    out, seen = [], set()
    base = [b for b in BASE if not (eid in ("brain", "neuron", "spine", "autonomic", "endocrine", "digestive", "kidney", "immune", "skin", "musc", "lymph", "eye", "ear", "smelltaste", "repro", "cell", "dna", "energy", "mitosis", "tissue", "levels") and b == "cardiovascular system")]
    for t in tags + (["shorts", "anatomy shorts"] if short else []) + base:
        if t.lower() not in seen and sum(len(x) + 3 for x in out) + len(t) + 3 <= 480:
            out.append(t); seen.add(t.lower())
    return out


def apply():
    q = json.loads(Q.read_text())
    for x in q:
        eid = x["id"].split("_short")[0]
        if eid not in EP:
            continue
        kw, _, hs = EP[eid]
        short = x["kind"] == "short"
        line = " • ".join(kw)
        d = x["description"]
        lines = d.split("\n")
        if " • " in lines[0]:
            d = "\n".join(lines[2:] if len(lines) > 1 and lines[1] == "" else lines[1:])
        d = d.rstrip()
        while d.split("\n")[-1].startswith("#") or d.endswith(" #shorts"):   # old hashtag lines -> one merged line
            d = d[: -len(" #shorts")].rstrip() if d.endswith(" #shorts") and not d.split("\n")[-1].startswith("#") else "\n".join(d.split("\n")[:-1]).rstrip()
        tagset = (["#shorts"] if short else []) + hs + ["#anatomy", "#physiology", "#medicalstudent", "#nursing"]
        hashtag = " ".join(dict.fromkeys(tagset))
        new_d = f"{line}\n\n{d}\n\n{hashtag}"
        new_t = tags_for(eid, short)
        if new_d != x["description"] or new_t != x["tags"]:
            x["description"], x["tags"] = new_d, new_t
            if x.get("youtube_id"):
                x["update"] = True
    Q.write_text(json.dumps(q, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    apply()
