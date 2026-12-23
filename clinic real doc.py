"""
CLINICAL TOOL
An offline health-information companion and personal organizer.
Built with Streamlit. Developed by Md Dilshad Amir.

IMPORTANT: This application provides general health information only.
It is NOT a diagnostic tool and does NOT replace a licensed clinician.
"""

import io
import urllib.parse
from datetime import date, datetime

import requests

import streamlit as st

try:
    from streamlit_option_menu import option_menu
    HAS_OPTION_MENU = True
except ImportError:
    HAS_OPTION_MENU = False

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    HAS_FPDF = False

# ======================================================================================
# 1. PAGE CONFIG
# ======================================================================================
st.set_page_config(
    page_title="Clinical Tool 2.0 | Offline Health Companion",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ======================================================================================
# 2. DESIGN SYSTEM (CSS)
# ======================================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }

.stApp {
    background: radial-gradient(circle at 15% 10%, #11423a 0%, #0f172a 45%, #06100f 100%);
    color: #f1f5f9;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #04070d !important;
    border-right: 1px solid #1e293b;
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

/* Headings */
h1, h2, h3 { color: #2dd4bf !important; font-weight: 800 !important; letter-spacing: -0.02em; }
h4, h5 { color: #99f6e4 !important; font-weight: 700 !important; }

/* Hero banner */
.hero {
    background: linear-gradient(120deg, rgba(13,148,136,0.25), rgba(15,23,42,0.1));
    border: 1px solid rgba(45,212,191,0.25);
    border-radius: 20px;
    padding: 36px 40px;
    margin-bottom: 24px;
}
.hero h1 { font-size: 2.4rem !important; margin-bottom: 4px; }
.hero p { color: #cbd5e1; font-size: 1.05rem; margin: 0; }

/* Generic glass card */
.card {
    background: rgba(30, 41, 59, 0.65);
    backdrop-filter: blur(6px);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 18px;
    box-shadow: 0 8px 20px -8px rgba(0,0,0,0.5);
    transition: transform .15s ease, border-color .15s ease;
}
.card:hover { transform: translateY(-2px); border-color: rgba(45,212,191,0.4); }
.card p { color: #e2e8f0; line-height: 1.55; }

/* Quick-link tiles on Home */
.tile {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 14px;
    padding: 18px;
    text-align: center;
    height: 100%;
}
.tile:hover { border-color: #2dd4bf; }
.tile .emoji { font-size: 2rem; }

/* Badges */
.badge { display:inline-block; padding: 3px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; letter-spacing:.02em; }
.badge-red    { background: rgba(239,68,68,0.18);  color: #fca5a5; border: 1px solid rgba(239,68,68,0.4); }
.badge-yellow { background: rgba(234,179,8,0.18);  color: #fde68a; border: 1px solid rgba(234,179,8,0.4); }
.badge-green  { background: rgba(34,197,94,0.18);  color: #86efac; border: 1px solid rgba(34,197,94,0.4); }
.badge-rx     { background: rgba(99,102,241,0.18); color: #c7d2fe; border: 1px solid rgba(99,102,241,0.4); }

/* Emergency banner */
.emergency-banner {
    background: linear-gradient(90deg, rgba(239,68,68,0.22), rgba(239,68,68,0.05));
    border-left: 5px solid #ef4444;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 14px 0;
}

/* Disclaimer */
.disclaimer {
    font-size: 0.82rem;
    color: #94a3b8;
    border-top: 1px solid rgba(148,163,184,0.2);
    padding-top: 10px;
    margin-top: 10px;
}

/* Inputs */
.stTextInput input, .stNumberInput input, .stDateInput input,
.stSelectbox div[data-baseweb="select"], .stMultiSelect div[data-baseweb="select"] {
    background-color: #1e293b !important;
    border: 1px solid #334155 !important;
    color: #f1f5f9 !important;
    border-radius: 10px !important;
}

/* Buttons */
.stButton>button, .stDownloadButton>button, .stLinkButton>a {
    background-color: #0d9488 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.1rem !important;
}
.stButton>button:hover, .stDownloadButton>button:hover, .stLinkButton>a:hover {
    background-color: #0f766e !important;
}

/* Metric */
div[data-testid="stMetric"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(148,163,184,0.15);
    border-radius: 14px;
    padding: 10px 16px;
}

/* BMI gauge */
.bmi-gauge { position: relative; height: 14px; border-radius: 999px; overflow: hidden;
    background: linear-gradient(90deg, #3b82f6 0 18%, #22c55e 18% 50%, #eab308 50% 75%, #ef4444 75% 100%); margin: 10px 0 4px 0; }
.bmi-marker { position: absolute; top: -6px; width: 3px; height: 26px; background: #ffffff; box-shadow: 0 0 6px #fff;
    animation: dropIn 0.6s cubic-bezier(.2,1.1,.4,1) both; }

/* ---------- Motion & micro-interactions ---------- */
@keyframes fadeInUp { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
@keyframes dropIn { from { opacity: 0; top: -26px; } to { opacity: 1; top: -6px; } }
@keyframes gradientShift { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
@keyframes pulseGlow { 0%,100% { box-shadow: 0 0 0 0 rgba(239,68,68,0.35); } 50% { box-shadow: 0 0 0 10px rgba(239,68,68,0); } }
@keyframes typingBlink { 0%,100% { opacity: .2; } 50% { opacity: 1; } }
@keyframes floatIcon { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }

.fade-in { animation: fadeInUp 0.5s ease both; }
.hero { background-size: 200% 200%; animation: gradientShift 10s ease infinite, fadeInUp 0.6s ease both; }
.emergency-banner.pulse { animation: pulseGlow 2s infinite; }
.tile { animation: fadeInUp 0.5s ease both; transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease; }
.tile:hover { transform: translateY(-4px) scale(1.015); box-shadow: 0 10px 24px -10px rgba(45,212,191,0.35); }
.tile .emoji { display:inline-block; animation: floatIcon 3s ease-in-out infinite; }
.card { animation: fadeInUp 0.45s ease both; }
.badge-red { animation: pulseGlow 2.2s infinite; }
.typing-dot { display:inline-block; width:6px; height:6px; margin-right:3px; border-radius:50%; background:#2dd4bf; animation: typingBlink 1s infinite; }
.typing-dot:nth-child(2) { animation-delay: .2s; }
.typing-dot:nth-child(3) { animation-delay: .4s; }

.stButton>button, .stDownloadButton>button {
    transition: transform .12s ease, background-color .15s ease !important;
}
.stButton>button:active, .stDownloadButton>button:active { transform: scale(0.97) !important; }

/* WhatsApp-inspired conversation */
.chat-shell {max-width: 980px; margin: 0 auto; background:#0b141a;
 border:1px solid #26343d; border-radius:18px; padding:18px;
 background-image:radial-gradient(rgba(255,255,255,.025) 1px,transparent 1px);
 background-size:18px 18px;}
.chat-note {color:#aebac1;font-size:.82rem;text-align:center;margin:4px 0 16px;}
div[data-testid="stChatMessage"] {border:0!important;background:transparent!important;padding:5px 0!important;}
div[data-testid="stChatMessage"]:has(img[alt="🧑"]) {background:transparent!important;}
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
 border-radius:15px;padding:11px 15px;line-height:1.55;
}
div[data-testid="stChatMessage"]:has(img[alt="🩺"]) [data-testid="stMarkdownContainer"] {
 background:#202c33;border:1px solid #2b3b44;
}
div[data-testid="stChatMessage"]:has(img[alt="🧑"]) [data-testid="stMarkdownContainer"] {
 background:#005c4b;border:1px solid #087b65;
}
.chat-status {font-size:.76rem;color:#9fb0b8;margin:0 0 10px;}
.stChatInput textarea {background:#202c33!important;color:#f3f6f7!important;}

</style>
""", unsafe_allow_html=True)

# ======================================================================================
# 3. DATA
# ======================================================================================

DISEASE_MAP = {
    "Fever / Flu / Cold": "General Physician",
    "Chest Pain / Heart Issues": "Cardiologist",
    "Skin Rash / Acne / Hair Fall": "Dermatologist",
    "Diabetes / Thyroid / Hormones": "Endocrinologist",
    "Joint Pain / Bone Fracture": "Orthopedic Surgeon",
    "Anxiety / Stress / Mental Health": "Psychiatrist",
    "High Blood Pressure": "Cardiologist",
    "Stomach / Digestive Issues": "Gastroenterologist",
    "Eye Problems": "Ophthalmologist",
    "Child Health": "Pediatrician",
    "Pregnancy / Women's Health": "Gynecologist",
    "Dental Issues": "Dentist",
}

# Conditions that should always nudge the user toward urgent/emergency care
EMERGENCY_FLAGS = {"Chest Pain / Heart Issues"}

SYMPTOM_DIAGNOSTICS = {
    "Fever": {
        "remedy": "Drink at least 8 to 10 glasses of water or fresh juice throughout the day. "
                  "Use a clean, damp cloth to gently sponge your forehead and neck to bring your heat down. "
                  "Make sure you get plenty of uninterrupted sleep in a room with good air circulation. "
                  "Avoid wearing heavy layers of clothing that can trap heat against your skin. "
                  "Check your temperature every four hours to see if it is rising or falling.",
        "medicine": "Paracetamol (standard adult OTC dose per the product label) for fever and body ache.",
        "avoid": "Cold showers, heavy blankets, and dehydration.",
        "urgency": "Fever > 103°F (39.4°C), confusion, or a stiff neck.",
        "triage": "Yellow",
        "specialist": "Fever / Flu / Cold",
    },
    "Common Cold": {
        "remedy": "Try steam inhalation twice a day by breathing in hot water vapor to clear your nose. "
                  "Gargle with warm salt water at least three times a day to soothe your scratchy throat. "
                  "Focus on eating warm, easy-to-digest foods like soups, broths, and cooked vegetables. "
                  "Keep your head slightly elevated with an extra pillow when sleeping to help you breathe easier. "
                  "Wash your hands frequently to prevent the cold from spreading to other people.",
        "medicine": "Vitamin C or an over-the-counter cold relief tablet, per the product label.",
        "avoid": "Cold drinks, ice cream, and smoking.",
        "urgency": "Shortness of breath or fever lasting more than 7 days.",
        "triage": "Green",
        "specialist": "Fever / Flu / Cold",
    },
    "Cough": {
        "remedy": "Mix one teaspoon of organic honey into a cup of warm water and sip it slowly. "
                  "Keep your throat moist by drinking warm herbal tea or plain warm water frequently. "
                  "Try to cover your mouth with a clean tissue when you cough to keep the air clean. "
                  "Use a humidifier in your room if the air feels very dry to stop the throat irritation. "
                  "Avoid talking excessively or shouting, as this can strain your vocal cords and chest muscles.",
        "medicine": "Dextromethorphan (for a dry cough) or Guaifenesin (for a mucus-producing cough), per label.",
        "avoid": "Dusty environments and cigarette smoke.",
        "urgency": "Coughing up blood, or wheezing/breathlessness.",
        "triage": "Red",
        "specialist": "Fever / Flu / Cold",
    },
    "Sore Throat": {
        "remedy": "Sip warm fluids like herbal tea with lemon to keep the throat lubricated and warm. "
                  "Avoid talking or singing for a few hours to give your irritated vocal cords a chance to rest. "
                  "Use a warm-mist humidifier in your room to prevent the air from drying out your throat lining. "
                  "Try sucking on medicated lozenges to produce more saliva and keep your throat moist naturally. "
                  "Ensure you are getting enough sleep to help your immune system fight off the irritation.",
        "medicine": "Throat lozenges or a warm salt-water gargle.",
        "avoid": "Speaking too much or eating crunchy, sharp foods.",
        "urgency": "Difficulty swallowing saliva or severe swelling.",
        "triage": "Green",
        "specialist": "Fever / Flu / Cold",
    },
    "Asthma Flare": {
        "remedy": "Sit upright and try to stay as calm as possible to help regulate your breathing. "
                  "Move away from anything that might be triggering your breathing difficulty, like dust or smoke. "
                  "Use your prescribed rescue inhaler exactly as your doctor has instructed during an attack. "
                  "Loosen any restrictive clothing around your chest or neck to allow for maximum lung expansion. "
                  "If you have a peak flow meter, use it to check how well your lungs are working right now.",
        "medicine": "Prescribed rescue inhaler (e.g. salbutamol) as directed by your doctor.",
        "avoid": "Strong perfumes, smoke, and cold air.",
        "urgency": "Inability to speak in full sentences, or blue-tinged lips — call emergency services.",
        "triage": "Red",
        "specialist": "Fever / Flu / Cold",
    },
    "Acidity / Heartburn": {
        "remedy": "Eat smaller, more frequent meals throughout the day instead of two or three large ones. "
                  "Make sure you sit upright for at least two hours after you finish your last meal of the day. "
                  "Try to chew your food very thoroughly before swallowing to help your stomach digest it better. "
                  "Loosen any tight clothing around your waist to reduce the pressure on your stomach area. "
                  "Keep a small food diary to identify which specific foods trigger your heartburn symptoms.",
        "medicine": "Antacids, available over the counter, per the product label.",
        "avoid": "Spicy food, caffeine, and late-night snacks.",
        "urgency": "Chest pain radiating to the left arm or jaw — treat as a possible cardiac emergency.",
        "triage": "Yellow",
        "specialist": "Stomach / Digestive Issues",
    },
    "Diarrhea": {
        "remedy": "Mix an Oral Rehydration Salt (ORS) packet into clean water and sip it throughout the day. "
                  "Focus on eating the BRAT diet, which includes bananas, plain rice, applesauce, and dry toast. "
                  "Avoid eating any raw salads, uncooked vegetables, or fruits with skin until you feel better. "
                  "Wash your hands thoroughly with soap after every trip to the bathroom to stop the spread. "
                  "Give your digestive system a break by choosing bland, non-greasy, and low-fiber foods.",
        "medicine": "Oral rehydration salts; discuss any anti-diarrheal medicine with a pharmacist or doctor first.",
        "avoid": "Dairy, spicy food, and caffeine.",
        "urgency": "Blood in stool or signs of severe dehydration.",
        "triage": "Red",
        "specialist": "Stomach / Digestive Issues",
    },
    "Constipation": {
        "remedy": "Increase the amount of fiber in your diet by eating more papaya, beans, and green leafy vegetables. "
                  "Make sure you drink at least two liters of water daily to help soften your digestive waste. "
                  "Try to walk for at least 15 to 20 minutes every day to encourage your bowel movements. "
                  "Establish a consistent daily time for using the bathroom to train your body's natural rhythm. "
                  "If you feel an urge to go, do not ignore it, as waiting can make the stool harder and drier.",
        "medicine": "Fiber supplements, or a mild over-the-counter laxative if needed.",
        "avoid": "Refined flour, excess meat, and processed food.",
        "urgency": "Severe pain or no bowel movement for 7 days.",
        "triage": "Green",
        "specialist": "Stomach / Digestive Issues",
    },
    "Bloating": {
        "remedy": "Sip on warm peppermint or ginger tea after your meals to help relax your stomach muscles. "
                  "Try to eat your meals slowly and mindfully to avoid swallowing extra air while you eat. "
                  "Apply a gentle, circular massage to your abdomen to help move trapped gas through your system. "
                  "Go for a light, gentle walk after eating to aid digestion and release built-up gas pressure. "
                  "Keep track of whether certain foods like beans or lentils consistently cause you to feel swollen.",
        "medicine": "Simethicone drops, available over the counter.",
        "avoid": "Carbonated drinks and chewing gum.",
        "urgency": "Severe, persistent abdominal pain.",
        "triage": "Green",
        "specialist": "Stomach / Digestive Issues",
    },
    "Nausea": {
        "remedy": "Sip small amounts of cold ginger tea or suck on a thin slice of fresh lemon. "
                  "Try to stay in a room with fresh, moving air and avoid stuffy or closed-off environments. "
                  "Focus on deep, slow breaths to help calm your stomach and reduce the feeling of wanting to vomit. "
                  "Choose cold or room-temperature foods, as they have less strong odors than hot, steaming meals. "
                  "Keep yourself upright for a while after eating to prevent that uneasy, sick feeling.",
        "medicine": "Ginger-based remedies; prescription anti-nausea medicine only if a doctor has prescribed it.",
        "avoid": "Strong smells, heavy perfumes, and greasy foods.",
        "urgency": "Vomiting blood or severe abdominal pain.",
        "triage": "Yellow",
        "specialist": "Stomach / Digestive Issues",
    },
    "Headache": {
        "remedy": "Rest in a dark, quiet room and close your eyes to reduce visual stimulation. "
                  "Apply a cool, damp cloth across your forehead or the back of your neck for relief. "
                  "Practice gentle, rhythmic deep breathing to help your muscles and mind relax. "
                  "Ensure you have drunk enough water, as mild dehydration is a very common cause of head pain. "
                  "Try to limit your screen time on phones or computers until the pain completely subsides.",
        "medicine": "Paracetamol or ibuprofen, per the product label.",
        "avoid": "Bright screens, loud music, and harsh light.",
        "urgency": "A sudden 'worst-ever' headache or vision loss — seek emergency care.",
        "triage": "Red",
        "specialist": "Fever / Flu / Cold",
    },
    "Muscle Pain": {
        "remedy": "Give your sore muscle plenty of rest and avoid any heavy lifting or intense movement. "
                  "Use an ice pack wrapped in a thin towel for 15 minutes to reduce inflammation and heat. "
                  "Once the initial swelling goes down, you can switch to a warm pack to improve blood flow. "
                  "Perform very gentle, slow stretches to keep the muscle from getting stiff without straining it. "
                  "Make sure you get good quality sleep to help your body repair the micro-tears in the muscle.",
        "medicine": "Topical pain-relief gel, per the product label.",
        "avoid": "Strenuous exercise until the pain stops.",
        "urgency": "Inability to move the limb, or visible deformity.",
        "triage": "Green",
        "specialist": "Joint Pain / Bone Fracture",
    },
    "Back Pain": {
        "remedy": "Sleep on a firm mattress to provide the right support for your spine while resting. "
                  "Be mindful of your posture; keep your shoulders back and your core slightly engaged while sitting. "
                  "Use a small pillow to support the natural curve of your lower back when sitting for long periods. "
                  "Apply a warm heating pad to the area to soothe the deep muscle tension in your back. "
                  "Move your body gently throughout the day rather than staying in one position for too long.",
        "medicine": "Ibuprofen or a topical muscle-relaxant cream, per the product label.",
        "avoid": "Lifting heavy objects or slouching.",
        "urgency": "Numbness in the legs or loss of bladder control — seek urgent care.",
        "triage": "Yellow",
        "specialist": "Joint Pain / Bone Fracture",
    },
    "Migraine": {
        "remedy": "Find a completely dark and quiet space to lie down until the pulsing sensation starts to fade. "
                  "Place a cold pack on your forehead or the back of your neck to help narrow the blood vessels. "
                  "Stick to a very regular sleep schedule every single day to keep your brain rhythm stable. "
                  "Keep a small snack nearby, as skipping meals can often be a major trigger for a migraine. "
                  "Write down your migraine attacks in a diary to figure out if specific foods or lights start them.",
        "medicine": "Doctor-prescribed triptans, or an OTC NSAID per the product label.",
        "avoid": "Known triggers (light, specific foods, stress).",
        "urgency": "Numbness on one side of the body or sudden speech difficulty — seek emergency care.",
        "triage": "Red",
        "specialist": "Fever / Flu / Cold",
    },
    "Neck Stiffness": {
        "remedy": "Apply a warm compress to the area for 15 minutes to help loosen the tight muscles in your neck. "
                  "Do very gentle, slow side-to-side neck rotations to slowly regain your range of motion. "
                  "Check your pillow height to ensure your neck is aligned straight with your spine while sleeping. "
                  "Avoid hunching over your phone or computer screen, which puts immense pressure on your neck. "
                  "Try a light self-massage with a soothing oil to encourage blood flow to the tense area.",
        "medicine": "Topical anti-inflammatory gel, per the product label.",
        "avoid": "Sudden jerky movements or heavy backpacks.",
        "urgency": "Severe pain with high fever, or inability to touch chin to chest — possible meningitis, seek urgent care.",
        "triage": "Yellow",
        "specialist": "Joint Pain / Bone Fracture",
    },
    "Skin Rash": {
        "remedy": "Clean the area gently with lukewarm water and a very mild, fragrance-free cleanser. "
                  "Pat the skin dry with a soft, clean towel instead of rubbing it, which can cause irritation. "
                  "Wear loose-fitting, breathable cotton clothing that won't rub against the sensitive area. "
                  "Avoid the urge to scratch the rash, as your fingernails can introduce bacteria and cause infection. "
                  "Keep the skin moisturized with a simple, soothing lotion to help the protective barrier heal.",
        "medicine": "Calamine lotion or an OTC antihistamine cream, per the product label.",
        "avoid": "Scratching and perfumed soaps.",
        "urgency": "Rapid spread, blistering, or difficulty breathing — seek emergency care.",
        "triage": "Red",
        "specialist": "Skin Rash / Acne / Hair Fall",
    },
    "Acne": {
        "remedy": "Wash your face twice every day using a gentle cleanser that removes excess oil but doesn't dry skin. "
                  "Avoid touching, squeezing, or popping your pimples, as this leads to permanent dark spots. "
                  "Keep your hair clean and pulled away from your face to stop hair oils from clogging your pores. "
                  "Change your pillowcases at least once a week to prevent bacteria from transferring to your skin. "
                  "Use only oil-free or 'non-comedogenic' makeup and moisturizers to ensure your pores stay open.",
        "medicine": "Salicylic acid or benzoyl peroxide, per the product label.",
        "avoid": "Touching your face and oily cosmetic products.",
        "urgency": "Deep, painful cysts causing fever.",
        "triage": "Green",
        "specialist": "Skin Rash / Acne / Hair Fall",
    },
    "Dry Skin": {
        "remedy": "Apply a thick, unscented moisturizer within three minutes of finishing your shower to lock in water. "
                  "Keep your showers short and use lukewarm water instead of very hot water, which strips natural oils. "
                  "Use a gentle, soap-free cleanser that is designed to be hydrating rather than harsh on the skin. "
                  "Drink plenty of water to hydrate your body from the inside out, which helps skin stay supple. "
                  "Wear gloves when using cleaning chemicals or washing dishes to protect the skin on your hands.",
        "medicine": "Ceramide-based moisturizing lotion.",
        "avoid": "Very hot showers and harsh chemical soaps.",
        "urgency": "Skin cracking, bleeding, or signs of infection.",
        "triage": "Green",
        "specialist": "Skin Rash / Acne / Hair Fall",
    },
    "Allergy": {
        "remedy": "Identify and strictly avoid the specific trigger, such as dust, pollen, or certain pets. "
                  "Use an air purifier in your bedroom to keep the air you breathe while sleeping clean. "
                  "Change your clothes and shower after being outside to wash away pollen or environmental dust. "
                  "Keep your windows closed during high-pollen seasons to keep allergens out of your home. "
                  "Wash your bed linens in hot water every week to kill off dust mites that may be triggering you.",
        "medicine": "Cetirizine or loratadine, per the product label.",
        "avoid": "Known triggers and smoky areas.",
        "urgency": "Swelling of lips/tongue or throat tightness — this can be anaphylaxis, call emergency services.",
        "triage": "Red",
        "specialist": "Fever / Flu / Cold",
    },
    "Eye Strain": {
        "remedy": "Use the 20-20-20 rule: every 20 minutes, look at an object 20 feet away for 20 full seconds. "
                  "Ensure your screen is at a comfortable distance, about an arm's length away from your face. "
                  "Adjust your lighting so that there is no harsh glare hitting your screen from behind or above. "
                  "Blink more frequently than usual while reading or working to keep your eyes naturally lubricated. "
                  "Use a lubricating eye drop if your eyes feel particularly tired or gritty at the end of the day.",
        "medicine": "Artificial tears (lubricating eye drops).",
        "avoid": "Blue light before sleep.",
        "urgency": "Sudden vision loss or severe eye pain — seek emergency care.",
        "triage": "Yellow",
        "specialist": "Eye Problems",
    },
}

# Medicine database grouped by category. "rx" = typically requires a prescription /
# professional supervision; this is a general guide, not a legal classification.
MEDICINE_CATEGORIES = {
    "Pain & Fever": {
        "rx": False,
        "items": {
            "Paracetamol": "Common fever and mild pain reliever.",
            "Acetaminophen": "Same active ingredient as paracetamol; reduces fever and headaches.",
            "Ibuprofen": "Reduces inflammation, body aches, and fever.",
            "Aspirin": "Used for minor pain and, under medical supervision, to help prevent heart attacks.",
            "Naproxen": "Longer-lasting relief for muscle and joint pain.",
            "Diclofenac": "Prescription-strength relief for joint and muscle inflammation.",
            "Tramadol": "Prescription opioid for moderate to severe pain.",
            "Codeine": "Opioid pain reliever, often combined with cough treatments.",
            "Oxycodone": "Strong prescription opioid for severe pain; high dependence risk.",
            "Hydrocodone": "Prescription opioid for severe injury-related pain.",
            "Meloxicam": "Relieves stiffness and pain from arthritis.",
            "Celecoxib": "Helps with chronic pain and arthritis.",
            "Morphine": "Hospital-grade opioid for intense, severe pain.",
            "Fentanyl": "Extremely potent opioid; clinical/hospital use only.",
            "Ketorolac": "Short-term relief for severe post-surgery pain.",
            "Piroxicam": "Reduces pain and swelling in joints.",
            "Indomethacin": "Used specifically for gout pain and inflammation.",
            "Sumatriptan": "Treats migraine headaches once they start.",
        },
    },
    "Allergies & Respiratory": {
        "rx": False,
        "items": {
            "Cetirizine": "Daily allergy relief for sneezing and itchy eyes.",
            "Loratadine": "Non-drowsy relief for seasonal allergies.",
            "Fexofenadine": "Strong relief for hay fever and skin hives.",
            "Diphenhydramine": "Helps with severe allergies and can cause drowsiness.",
            "Fluticasone": "Nasal spray for stuffy, runny noses.",
            "Montelukast": "Keeps airways open for asthma and allergies (prescription).",
            "Albuterol / Salbutamol": "Inhaler for sudden asthma or breathing trouble (prescription).",
            "Budesonide": "Inhaled steroid to control asthma (prescription).",
            "Pseudoephedrine": "Decongestant to help breathe through a blocked nose.",
            "Guaifenesin": "Thins mucus to make coughing more productive.",
            "Dextromethorphan": "Blocks the urge to cough.",
            "Chlorpheniramine": "Relieves cold and allergy symptoms.",
            "Levocetirizine": "Potent relief for year-round allergies.",
            "Theophylline": "Prescription medicine that relaxes muscles around the airways.",
            "Ipratropium": "Prescription inhaler that helps dry up runny noses and open airways.",
        },
    },
    "Digestion & Stomach": {
        "rx": False,
        "items": {
            "Omeprazole": "Reduces acid for heartburn and reflux.",
            "Pantoprazole": "Treats stomach acid issues and GERD.",
            "Esomeprazole": "Stronger acid reducer for chronic heartburn.",
            "Ranitidine / Famotidine": "Relieves occasional heartburn.",
            "Antacids (e.g. Digene)": "Neutralizes gas and stomach acid immediately.",
            "Simethicone": "Reduces painful bloating and gas.",
            "Loperamide": "Stops sudden diarrhea (short-term use only).",
            "Bisacodyl": "Helps with occasional constipation.",
            "Lactulose": "Gentle stool softener for constipation.",
            "Ondansetron": "Prescription medicine for severe nausea and vomiting.",
            "Domperidone": "Helps with bloating and nausea after eating (prescription in many countries).",
            "Dicyclomine / Hyoscine": "Calms stomach cramps and spasms (prescription).",
            "Psyllium Husk": "Natural fiber for regular bowel movements.",
        },
    },
    "Infections (Antibiotics & Antivirals)": {
        "rx": True,
        "items": {
            "Amoxicillin": "Standard antibiotic for throat and ear infections.",
            "Azithromycin": "Short-course antibiotic for bacterial infections.",
            "Ciprofloxacin": "Treats urinary and some skin infections.",
            "Doxycycline": "Treats acne and various bacterial illnesses.",
            "Cephalexin": "Used for common skin and bone infections.",
            "Metronidazole": "Treats infections caused by parasites or anaerobic bacteria.",
            "Clindamycin": "Strong antibiotic for deep skin or dental infections.",
            "Nitrofurantoin / Trimethoprim": "Used specifically for urinary tract infections.",
            "Acyclovir / Valacyclovir": "Treats viral infections like cold sores and shingles.",
            "Fluconazole": "Treats fungal/yeast infections.",
            "Clotrimazole": "Topical cream for athlete's foot and skin fungus (often OTC).",
            "Terbinafine": "Strong medicine for nail fungus.",
            "Oseltamivir": "Reduces the duration of influenza if started early.",
        },
    },
    "Chronic Conditions (BP, Diabetes, Cholesterol, Thyroid)": {
        "rx": True,
        "items": {
            "Metformin": "Controls blood sugar in type 2 diabetes.",
            "Insulin Glargine": "Long-acting insulin for blood sugar control.",
            "Lisinopril / Enalapril": "ACE inhibitors that lower blood pressure.",
            "Amlodipine": "Relaxes blood vessels to lower blood pressure.",
            "Losartan / Telmisartan": "Helps manage high blood pressure.",
            "Metoprolol / Carvedilol": "Slows heart rate and lowers blood pressure.",
            "Atorvastatin / Rosuvastatin / Simvastatin": "Lowers bad cholesterol.",
            "Furosemide / Spironolactone": "Diuretics for fluid buildup and heart failure.",
            "Levothyroxine": "Replaces hormones for an underactive thyroid.",
            "Clopidogrel / Warfarin": "Prevents blood clots; requires close monitoring.",
        },
    },
    "Mental Health & Nerves": {
        "rx": True,
        "items": {
            "Sertraline / Escitalopram / Fluoxetine": "Common treatments for anxiety and depression.",
            "Duloxetine / Amitriptyline": "Treats depression and nerve-related pain.",
            "Gabapentin / Pregabalin": "Treats nerve pain and helps prevent seizures.",
            "Lorazepam / Diazepam / Alprazolam / Clonazepam": "Benzodiazepines for severe anxiety or seizures — habit-forming.",
            "Quetiapine": "Helps stabilize mood swings.",
            "Zolpidem": "Short-term prescription aid for sleeping problems.",
            "Mirtazapine / Bupropion": "Helps with mood and, in some cases, sleep or smoking cessation.",
        },
    },
    "Muscle & Bone": {
        "rx": False,
        "items": {
            "Cyclobenzaprine / Methocarbamol / Baclofen / Tizanidine": "Prescription muscle relaxants.",
            "Allopurinol / Colchicine": "Prevents or relieves gout attacks (prescription).",
            "Calcium Carbonate / Calcium Citrate": "Supplements bone health.",
            "Vitamin D3": "Essential for bone and immune health.",
            "Glucosamine / Chondroitin": "Supports joint flexibility and cushioning.",
            "Dexamethasone / Prednisone / Methylprednisolone": "Potent steroids for severe inflammation (prescription).",
            "Hydrocortisone": "Mild topical steroid cream for skin inflammation (often OTC at low strength).",
        },
    },
    "Supplements & Essentials": {
        "rx": False,
        "items": {
            "Folic Acid": "Crucial for blood health and pregnancy.",
            "Ferrous Sulfate": "Iron supplement for anemia/low energy.",
            "Multivitamin": "General daily supplement for health.",
            "Vitamin C / Vitamin E / Vitamin K2": "Antioxidant and general health support.",
            "Zinc / Selenium": "Supports immune and thyroid function.",
            "Omega-3": "Fish oil for heart and brain health.",
            "Probiotic": "Helps with gut health and digestion.",
            "Vitamin B12 / B-Complex": "Boosts energy and nerve health.",
            "Magnesium (Oxide / Glycinate)": "Supports muscle and nerve function.",
            "Ashwagandha / Turmeric / Ginger": "Herbal supplements for stress, inflammation and nausea.",
        },
    },
    "Skin, Eyes, & Ears": {
        "rx": False,
        "items": {
            "Benzoyl Peroxide / Salicylic Acid": "Kills bacteria and clears pores for acne.",
            "Adapalene": "Retinoid for deep acne prevention (prescription in many countries).",
            "Calamine": "Relieves itchy bug bites or rashes.",
            "Ketoconazole (shampoo)": "Fights stubborn dandruff and fungus.",
            "Timolol / Latanoprost": "Prescription eye drops for glaucoma.",
            "Antibiotic eye/ear drops (e.g. Ciprofloxacin, Ofloxacin)": "For bacterial eye or ear infections (prescription).",
            "Sodium Hyaluronate (artificial tears)": "Lubricates dry eyes.",
            "Povidone-Iodine / Chlorhexidine": "Antiseptics to clean wounds or as a mouthwash.",
        },
    },
    "Other Prescription Essentials": {
        "rx": True,
        "items": {
            "Tamsulosin / Finasteride / Dutasteride": "Used for prostate conditions.",
            "Sildenafil / Tadalafil": "Treats erectile dysfunction.",
            "Oxybutynin / Tolterodine": "Controls overactive bladder.",
            "Tamoxifen / Anastrozole / Letrozole": "Hormone therapy in breast cancer care.",
            "Methotrexate / Hydroxychloroquine / Sulfasalazine": "Used for autoimmune and inflammatory arthritis.",
            "Levodopa / Carbidopa": "Treats tremors in Parkinson's disease.",
            "Donepezil": "Helps with memory in Alzheimer's disease.",
        },
    },
}

HEALTH_GUIDES = {
    "Diabetes": {
        "icon": "🍎",
        "points": [
            "Prioritize low-GI foods: focus on oats, legumes, and non-starchy vegetables to keep blood sugar stable.",
            "Portion control: use the 'plate method' — half vegetables, one quarter protein, one quarter whole grains.",
            "Consistency is key: eat meals at the same time daily to help manage your insulin response.",
            "Stay active: aim for at least 20 minutes of moderate cardio (brisk walking) daily.",
            "Hydration: choose water or herbal teas instead of sugary sodas or juices.",
            "Regular monitoring: keep a log of your blood sugar levels to share with your endocrinologist.",
        ],
    },
    "High Blood Pressure (BP)": {
        "icon": "❤️",
        "points": [
            "Adopt the DASH diet: focus on fruits, vegetables, and low-fat dairy while minimizing sodium intake.",
            "Limit salt: strictly avoid processed/canned foods, a hidden source of sodium.",
            "Potassium-rich diet: incorporate bananas, spinach, and sweet potatoes to help balance blood pressure.",
            "Stress management: dedicate 10 minutes daily to deep breathing, yoga, or meditation.",
            "Limit stimulants: reduce caffeine and alcohol, which can cause temporary BP spikes.",
            "Quality sleep: aim for 7-9 hours of restful sleep to let your cardiovascular system recover.",
        ],
    },
    "Obesity": {
        "icon": "🏃",
        "points": [
            "Protein-focused meals: increase protein intake to stay fuller for longer and preserve muscle mass.",
            "Track your intake: use a food log to become aware of your daily caloric consumption.",
            "Strength training: aim for resistance training 3x weekly to boost your basal metabolic rate.",
            "Mindful eating: eat slowly without distractions (TV/phones) to recognize fullness cues.",
            "Increase daily movement: use stairs and walk more to raise your overall daily activity.",
            "Gradual progress: aim for sustainable, slow weight loss (0.5-1 kg per week).",
        ],
    },
    "Heart Disease": {
        "icon": "🫀",
        "points": [
            "Healthy fats: replace saturated/trans fats with heart-healthy sources like olive oil, nuts, and avocados.",
            "Boost fiber: eat more whole grains and legumes to help lower LDL (bad) cholesterol.",
            "Quit smoking: smoking is the #1 risk factor; seek support to stop as soon as possible.",
            "Monitor markers: keep a regular check on your cholesterol panels and triglyceride levels.",
            "Active recovery: prioritize low-intensity cardio like swimming or cycling, as advised by your doctor.",
            "Medical adherence: never skip prescribed medications without consulting your physician.",
        ],
    },
    "Depression & Anxiety": {
        "icon": "🧠",
        "points": [
            "Mindfulness practice: spend 5-10 minutes daily on breathing exercises to lower stress hormones.",
            "Gratitude journaling: write down three positive things daily to shift your focus.",
            "Sunlight exposure: get at least 15 minutes of natural sunlight daily.",
            "Sleep hygiene: maintain a consistent wake-up and bedtime to regulate your body clock.",
            "Social connection: reach out to one person per day — social interaction supports mood.",
            "Limit screen time: reduce exposure to blue light and stressful content before bed.",
        ],
    },
    "Chronic Fatigue Syndrome": {
        "icon": "⚡",
        "points": [
            "Structured pacing: budget your energy by dividing tasks into smaller, manageable chunks.",
            "Prioritize rest: don't wait until you're exhausted — take micro-breaks throughout the day.",
            "Avoid push-crash cycles: keep exertion levels steady rather than overdoing it on 'good' days.",
            "Gentle movement: if your doctor agrees, do very light stretching — never push to exhaustion.",
            "Nutrition: focus on easy-to-digest, nutrient-dense small meals.",
            "Prioritize tasks: focus only on the most important tasks on lower-energy days.",
        ],
    },
}

EMERGENCY_NUMBERS = {
    "Ambulance (India)": "102 / 108",
    "National Emergency Number (India)": "112",
    "Women's Helpline": "1091",
}

TRIAGE_STYLE = {
    "Red": ("#ef4444", "🔴", "Seek care urgently"),
    "Yellow": ("#eab308", "🟡", "See a doctor soon"),
    "Green": ("#22c55e", "🟢", "Manage at home, monitor"),
}

# ---------------------------------------------------------------------------------------
# Local chatbot knowledge (no external API, no cost — pure rule-based matching over the
# app's own data). Synonyms widen what a person can type and still be understood.
# ---------------------------------------------------------------------------------------
SYMPTOM_SYNONYMS = {
    "Fever": ["fever", "temperature", "feeling hot", "running a temperature", "high temp"],
    "Common Cold": ["cold", "runny nose", "blocked nose", "stuffy nose", "sneezing"],
    "Cough": ["cough", "coughing", "dry cough", "wet cough"],
    "Sore Throat": ["sore throat", "throat pain", "scratchy throat", "throat hurts"],
    "Asthma Flare": ["asthma", "wheezing", "can't breathe well", "tight chest breathing"],
    "Acidity / Heartburn": ["acidity", "heartburn", "acid reflux", "gerd"],
    "Diarrhea": ["diarrhea", "diarrhoea", "loose motion", "loose motions", "loose stool"],
    "Constipation": ["constipation", "can't poop", "hard stool", "not able to pass stool"],
    "Bloating": ["bloating", "gas", "gassy", "stomach full of gas"],
    "Nausea": ["nausea", "feel like vomiting", "feel sick", "queasy"],
    "Headache": ["headache", "head pain", "head hurts", "my head hurts"],
    "Muscle Pain": ["muscle pain", "sore muscles", "muscle ache", "body pain"],
    "Back Pain": ["back pain", "backache", "lower back pain", "spine pain"],
    "Migraine": ["migraine", "throbbing headache", "one sided headache"],
    "Neck Stiffness": ["neck pain", "stiff neck", "neck stiffness"],
    "Skin Rash": ["rash", "skin rash", "red spots", "itchy skin patch"],
    "Acne": ["acne", "pimples", "breakout"],
    "Dry Skin": ["dry skin", "flaky skin", "itchy dry skin"],
    "Allergy": ["allergy", "allergic reaction", "itchy eyes sneezing"],
    "Eye Strain": ["eye strain", "tired eyes", "eyes hurt from screen"],
}

# Phrases that should short-circuit straight to "this needs urgent attention," regardless
# of any symptom keyword match.
EMERGENCY_KEYWORDS = [
    "chest pain", "can't breathe", "cannot breathe", "difficulty breathing",
    "severe bleeding", "heavy bleeding", "unconscious", "unresponsive", "collapsed",
    "stroke", "slurred speech", "face drooping", "numb one side", "numbness on one side",
    "overdose", "poisoned", "poisoning", "severe allergic reaction", "anaphylaxis",
    "blue lips", "seizure", "convulsion", "worst headache of my life",
]

SELF_HARM_KEYWORDS = [
    "suicide", "suicidal", "kill myself", "want to die", "end my life", "self harm",
    "self-harm", "hurting myself", "no reason to live",
]

CRISIS_RESOURCES = {
    "iCall (India)": "+91 9152987821",
    "Vandrevala Foundation (India, 24x7)": "1860-2662-345 / 1800-2333-330",
    "KIRAN Mental Health Helpline (India, 24x7)": "1800-599-0019",
    "AASRA": "+91 9820466726",
}

# ======================================================================================
# 4. HELPERS
# ======================================================================================

def triage_badge(triage: str) -> str:
    color, dot, label = TRIAGE_STYLE.get(triage, ("#94a3b8", "⚪", "Unknown"))
    cls = f"badge-{triage.lower()}" if triage in TRIAGE_STYLE else ""
    return f"<span class='badge {cls}'>{dot} {triage.upper()} — {label}</span>"


def bmi_category(bmi: float):
    if bmi < 18.5:
        return "Underweight", ["Prioritize nutrient-dense foods.", "Incorporate strength training to build muscle mass."]
    if bmi < 25:
        return "Healthy", ["Maintain your balanced diet.", "Continue regular activity to stay in this range."]
    if bmi < 30:
        return "Overweight", ["Focus on portion control.", "Increase aerobic activity to 150+ minutes/week."]
    return "Obese", ["Consult a healthcare provider for a personalized weight-management plan.", "Focus on sustainable, low-impact movement."]


def ideal_weight_range_kg(height_cm: float):
    h_m = height_cm / 100
    return round(18.5 * h_m ** 2, 1), round(24.9 * h_m ** 2, 1)


def bmi_marker_position(bmi: float) -> float:
    # Map a BMI value (visually) onto the 15-40 scale used by the gauge, clamped 0-100%
    lo, hi = 15, 40
    pct = (bmi - lo) / (hi - lo) * 100
    return max(0, min(100, pct))


def render_bmi_gauge(bmi: float):
    pos = bmi_marker_position(bmi)
    st.markdown(
        f"""
        <div class="bmi-gauge"><div class="bmi-marker" style="left:{pos}%;"></div></div>
        <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#94a3b8;">
            <span>Underweight</span><span>Healthy</span><span>Overweight</span><span>Obese</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _pdf_safe(text: str) -> str:
    """Core PDF fonts (Helvetica) only support Latin-1. Strip anything they can't render
    (emoji etc.) instead of crashing the whole report."""
    return text.encode("latin-1", "ignore").decode("latin-1")


def generate_pdf_bytes(title: str, lines: list) -> bytes:
    """Generate a clean multi-page PDF with consistent typography and section hierarchy."""
    if not HAS_FPDF:
        return None
    try:
        pdf = FPDF()
        pdf.set_margins(16, 16, 16)
        pdf.set_auto_page_break(auto=True, margin=18)
        pdf.add_page()
        pdf.set_title(_pdf_safe(title))
        pdf.set_author("Clinical Tool | Md Dilshad Amir")
        pdf.set_font("Helvetica", "B", 17)
        pdf.set_text_color(13, 105, 98)
        pdf.multi_cell(0, 9, _pdf_safe(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(13, 148, 136)
        pdf.set_line_width(0.8)
        y = pdf.get_y() + 1
        pdf.line(16, y, 194, y)
        pdf.ln(7)

        for raw in lines:
            line = _pdf_safe(str(raw))
            if not line.strip():
                pdf.ln(2)
                continue
            if line.startswith("## "):
                line = line[3:]
            if line in {
                "CLINICAL TOOL | BMI ASSESSMENT REPORT", "PATIENT DETAILS",
                "MEASUREMENT DETAILS", "HEALTH CONTEXT", "GENERAL CONSIDERATIONS",
                "IMPORTANT INTERPRETATION & LIMITATIONS"
            }:
                pdf.ln(3)
                pdf.set_fill_color(232, 246, 244)
                pdf.set_text_color(13, 105, 98)
                pdf.set_font("Helvetica", "B", 11)
                pdf.multi_cell(0, 8, line, fill=True, new_x="LMARGIN", new_y="NEXT")
                pdf.set_text_color(35, 45, 55)
                pdf.set_font("Helvetica", "", 9.5)
            else:
                pdf.set_text_color(35, 45, 55)
                pdf.set_font("Helvetica", "", 9.5)
                pdf.multi_cell(0, 6, line, new_x="LMARGIN", new_y="NEXT")

        pdf.ln(5)
        pdf.set_draw_color(210, 220, 225)
        pdf.line(16, pdf.get_y(), 194, pdf.get_y())
        pdf.ln(3)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 110, 120)
        pdf.multi_cell(
            0, 4.5,
            "Clinical Tool | Educational information only. This document is not a diagnosis, "
            "medical certificate, prescription, or substitute for advice from a qualified healthcare professional.",
            new_x="LMARGIN", new_y="NEXT"
        )
        return bytes(pdf.output())
    except Exception:
        return None


def specialist_search_links(spec: str, location: str):
    search_q = f"best {spec} in {location} reviews"
    maps_q = f"{spec} clinics in {location}"
    return (
        f"https://www.google.com/search?q={urllib.parse.quote(search_q)}",
        f"https://www.google.com/maps/search/{urllib.parse.quote(maps_q)}",
    )


def show_emergency_banner():
    numbers = " · ".join(f"{k}: **{v}**" for k, v in EMERGENCY_NUMBERS.items())
    st.markdown(
        f"<div class='emergency-banner pulse'>🚨 <b>In a medical emergency, do not use this app.</b> "
        f"Call emergency services immediately. {numbers}</div>",
        unsafe_allow_html=True,
    )


def show_footer_disclaimer():
    st.markdown(
        "<div class='disclaimer'>⚕️ Clinical Tool provides general health information for educational "
        "purposes only. It is not a substitute for professional medical advice, diagnosis, or treatment. "
        "Always consult a qualified healthcare provider with questions about a medical condition, and "
        "never disregard professional advice because of something you read here.</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------------------
# LOCAL CHATBOT ENGINE — entirely rule-based, runs in-process, zero external API calls
# and zero running cost. It only ever answers from the app's own data above.
# ---------------------------------------------------------------------------------------
import difflib
import re


def _contains_any(text: str, phrases: list) -> bool:
    return any(p in text for p in phrases)


def match_symptom(user_text: str):
    """Try to map free text to one of our known symptoms via synonyms, then fuzzy match."""
    text = user_text.lower()
    for symptom, synonyms in SYMPTOM_SYNONYMS.items():
        if any(s in text for s in synonyms):
            return symptom
    # Fuzzy fallback against the raw symptom names themselves
    words = re.findall(r"[a-zA-Z]+", text)
    candidates = list(SYMPTOM_DIAGNOSTICS.keys())
    for w in words:
        close = difflib.get_close_matches(w, " ".join(candidates).lower().split(), n=1, cutoff=0.8)
        if close:
            for c in candidates:
                if close[0] in c.lower():
                    return c
    return None


def match_medicine(user_text: str):
    text = user_text.lower()
    for cat, info in MEDICINE_CATEGORIES.items():
        for name in info["items"]:
            # match on any individual drug name inside a combined "A / B" entry
            for part in re.split(r"[/(),]", name):
                part = part.strip().lower()
                if len(part) > 3 and part in text:
                    return name, info["items"][name], cat, info["rx"]
    return None


def generate_bot_reply(user_text: str) -> str:
    text = user_text.lower().strip()

    # 1) Self-harm / crisis check — always takes priority
    if _contains_any(text, SELF_HARM_KEYWORDS):
        resources = "\n".join(f"- **{k}**: {v}" for k, v in CRISIS_RESOURCES.items())
        return (
            "I'm really glad you told me this, and I want you to get support right now, not just "
            "information from an app. If you are in immediate danger, please call emergency services "
            f"({EMERGENCY_NUMBERS['National Emergency Number (India)']}) right away.\n\n"
            f"You can also reach out to a crisis line any time:\n{resources}\n\n"
            "You don't have to go through this alone — please reach out to one of these, or to someone "
            "you trust, right now."
        )

    # 2) Emergency symptom check
    if _contains_any(text, EMERGENCY_KEYWORDS):
        return (
            "🚨 **This sounds like it could be a medical emergency.** Please don't rely on this chat — "
            f"call emergency services immediately ({EMERGENCY_NUMBERS['Ambulance (India)']} or "
            f"{EMERGENCY_NUMBERS['National Emergency Number (India)']}), or get to the nearest emergency "
            "room now. If someone is with you, ask them to stay with you until help arrives."
        )

    # 3) Greetings / small talk
    if _contains_any(text, ["hello", "hi", "hey", "good morning", "good evening"]):
        return ("Hi there! 👋 I'm your Clinical Tool assistant. Tell me a symptom you're experiencing "
                "(e.g. \"I have a headache and sore throat\"), ask about a medicine, or ask which "
                "specialist you should see.")
    if _contains_any(text, ["thank", "thanks"]):
        return "You're welcome! Take care of yourself — and see a doctor if anything feels serious. 💚"

    # 4) BMI intent
    if _contains_any(text, ["bmi", "my weight", "am i overweight", "body mass index"]):
        return ("I can't calculate that in chat just yet — head over to **⚖️ BMI Calculator** in the "
                "sidebar. It'll work out your BMI, show your healthy weight range, track your trend over "
                "time, and let you download a PDF report.")

    # 5) Doctor-finding intent
    if _contains_any(text, ["doctor", "specialist", "which doctor", "who should i see", "clinic", "hospital"]):
        return ("I can help point you to the right kind of specialist — open **🔍 Find a Doctor** in the "
                "sidebar, choose your concern and city, and I'll suggest a specialist plus nearby search "
                "links.")

    # 6) Medicine lookup
    med_match = match_medicine(text)
    if med_match:
        name, desc, cat, rx = med_match
        rx_note = ("⚠️ This is typically a **prescription-only** medicine — please don't take it without "
                   "a doctor's advice.") if rx else ("ℹ️ Often available over the counter, but still check "
                   "the label and ask a pharmacist if you're unsure.")
        return f"**{name}** ({cat})\n\n{desc}\n\n{rx_note}"

    # 7) Symptom lookup (possibly several mentioned at once)
    found = []
    for symptom in SYMPTOM_DIAGNOSTICS:
        if symptom.lower() in text:
            found.append(symptom)
    if not found:
        single = match_symptom(text)
        if single:
            found.append(single)

    if found:
        replies = []
        worst_triage = "Green"
        for symptom in found[:3]:
            data = SYMPTOM_DIAGNOSTICS[symptom]
            if data["triage"] == "Red":
                worst_triage = "Red"
            elif data["triage"] == "Yellow" and worst_triage != "Red":
                worst_triage = "Yellow"
            dot = TRIAGE_STYLE[data["triage"]][1]
            replies.append(
                f"**{symptom}** {dot}\n"
                f"- Self-care: {data['remedy'][:160]}{'…' if len(data['remedy']) > 160 else ''}\n"
                f"- Commonly used OTC options: {data['medicine']}\n"
                f"- ⚠️ Seek urgent care if: {data['urgency']}"
            )
        closing = ("\n\nThis looks urgent — please see a doctor promptly." if worst_triage == "Red" else
                   "\n\nOpen **🩺 Symptom Checker** in the sidebar for the full guidance card, or "
                   "**🔍 Find a Doctor** if you'd like a specialist recommendation.")
        return "\n\n".join(replies) + closing

    # 8) Fallback
    return (
        "I didn't quite catch that. I can help with:\n"
        "- A symptom you're feeling (e.g. \"I have a fever and headache\")\n"
        "- A medicine name (e.g. \"what is paracetamol for\")\n"
        "- Finding the right specialist\n"
        "- Pointing you to the BMI calculator\n\n"
        "Try rephrasing, or use the sidebar to go straight to a specific tool."
    )



# ======================================================================================
# LOCAL HEALTH ASSISTANT — no API key, account, or paid AI service required
# ======================================================================================

def stream_ai_reply(history):
    """Use the built-in local rule-based assistant; no external AI API is called."""
    if not history:
        yield "Tell me what you would like help understanding."
        return
    yield generate_bot_reply(history[-1].get("content", ""))


# ======================================================================================
# 5. SESSION STATE
# ======================================================================================
if "bmi_history" not in st.session_state:
    st.session_state.bmi_history = []  # list of {"date": str, "weight": float, "bmi": float}
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hi! 👋 I'm your Clinical Tool assistant — ask me about a "
                                          "symptom, a medicine, or which specialist to see."}
    ]

PAGES = ["Home", "Health Assistant", "Personal Assistant", "Find a Doctor", "Medicine Database", "BMI Calculator", "Health Guidance", "Symptom Checker", "About"]
PAGE_ICONS = ["house", "chat-dots", "calendar-check", "search", "capsule", "clipboard2-pulse", "heart-pulse", "activity", "info-circle"]
if st.session_state.active_page not in PAGES:
    st.session_state.active_page = "Home"

# ======================================================================================
# 6. SIDEBAR NAVIGATION
# ======================================================================================
st.sidebar.markdown("<h2 style='text-align:center;'>🩺 CLINICAL TOOL</h2>", unsafe_allow_html=True)

if HAS_OPTION_MENU:
    with st.sidebar:
        selection = option_menu(
            menu_title=None,
            options=PAGES,
            icons=PAGE_ICONS,
            default_index=PAGES.index(st.session_state.active_page),
            styles={
                "container": {"padding": "0", "background-color": "#04070d"},
                "icon": {"color": "#2dd4bf", "font-size": "16px"},
                "nav-link": {"font-size": "15px", "text-align": "left", "margin": "2px", "color": "#e2e8f0"},
                "nav-link-selected": {"background-color": "#0d9488"},
            },
        )
else:
    selection = st.sidebar.radio("Navigation", PAGES, index=PAGES.index(st.session_state.active_page))

st.session_state.active_page = selection

st.sidebar.markdown("---")
st.sidebar.info("👨‍💻 Developed by **Md Dilshad Amir**\n\nFeedback: mddilshadamir@gmail.com")
st.sidebar.caption("Assistant mode: Built-in responses (no API required)")
show_emergency_banner_sidebar = st.sidebar.container()
with show_emergency_banner_sidebar:
    st.markdown(
        f"<div style='font-size:0.78rem; color:#fca5a5; padding-top:6px;'>🚨 Emergency: "
        f"{EMERGENCY_NUMBERS['Ambulance (India)']}</div>",
        unsafe_allow_html=True,
    )

# ======================================================================================
# 7. PAGE: HOME
# ======================================================================================

def page_home():
    st.markdown(
        """
        <div class="hero">
            <h1>Your Health, Clearly Explained.</h1>
            <p>Check symptoms, find the right specialist, track your BMI, and get practical,
            everyday guidance — all in one place.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    show_emergency_banner()

    tiles = [
        ("💬", "Health Assistant", "A built-in assistant for common health-information questions."),
        ("🔍", "Find a Doctor", "Match your concern to the right specialist, instantly."),
        ("💊", "Medicine Database", "Look up common medicines, grouped by category."),
        ("⚖️", "BMI Calculator", "Track your BMI over time with a downloadable PDF report."),
        ("🥗", "Health Guidance", "Practical daily habits for chronic conditions."),
        ("🩺", "Symptom Checker", "Understand symptoms and know when to seek care."),
        ("🗓️", "Personal Assistant", "Organize medicine reminders and doctor appointments in this session."),
    ]
    for start in range(0, len(tiles), 3):
        row = st.columns(3)
        for col, (emoji, label, desc) in zip(row, tiles[start:start + 3]):
            with col:
                st.markdown(
                    f"<div class='tile'><div class='emoji'>{emoji}</div>"
                    f"<h4 style='margin:8px 0 4px;'>{label}</h4>"
                    f"<p style='color:#94a3b8; font-size:0.85rem;'>{desc}</p></div>",
                    unsafe_allow_html=True,
                )
                if st.button("Open", key=f"home_{label}", use_container_width=True):
                    st.session_state.active_page = label
                    st.rerun()

    st.write("")
    st.markdown("### 💡 Today's Health Tip")
    st.markdown(
        "<div class='card'><p>Small, consistent habits beat occasional big efforts. Pick <b>one</b> "
        "habit from the Health Guidance section and stick with it for a week before adding another.</p></div>",
        unsafe_allow_html=True,
    )
    show_footer_disclaimer()


# ======================================================================================
# 8. PAGE: FIND A DOCTOR
# ======================================================================================

def page_find_doctor():
    st.markdown("## 🔍 Find the Right Specialist")
    st.caption("Tell us your concern and city — we'll point you to the right kind of specialist and nearby options.")

    col1, col2 = st.columns(2)
    with col1:
        disease = st.selectbox("What's your health concern?", list(DISEASE_MAP.keys()))
    with col2:
        location = st.text_input("Your city", placeholder="e.g. Bengaluru, Patna, Delhi")

    if disease in EMERGENCY_FLAGS:
        st.markdown(
            "<div class='emergency-banner'>⚠️ Chest pain or heart-related symptoms can be a medical "
            "emergency. If you have chest pain, shortness of breath, or pain spreading to your arm/jaw, "
            "call emergency services immediately instead of searching online.</div>",
            unsafe_allow_html=True,
        )

    if st.button("Search Specialists", type="primary"):
        if not location.strip():
            st.error("Please enter a location to continue.")
        else:
            spec = DISEASE_MAP[disease]
            st.markdown(
                f"<div class='card'><h3 style='margin:0;'>Recommended Specialist: {spec}</h3>"
                f"<p style='color:#94a3b8;'>Showing search results for {location.strip()}…</p></div>",
                unsafe_allow_html=True,
            )
            search_url, maps_url = specialist_search_links(spec, location.strip())
            c1, c2 = st.columns(2)
            with c1:
                st.link_button(f"🌐 Search {spec}s Online", search_url, use_container_width=True)
            with c2:
                st.link_button("📍 Locate Nearby Clinics", maps_url, use_container_width=True)
            st.caption("These links open a regular web/maps search — always verify a clinic's credentials "
                       "and reviews independently before booking.")
    show_footer_disclaimer()


# ======================================================================================
# 8B. PAGE: HEALTH ASSISTANT (local, rule-based chatbot — no external AI API)
# ======================================================================================

def page_chatbot():
    st.markdown("## 💬 Clinical Health Assistant")
    st.caption("A WhatsApp-inspired offline assistant for general health information — not a doctor.")
    status = "🟢 Local assistant · no API key or subscription required"
    st.markdown(f"<div class='chat-shell'><div class='chat-note'>🔒 Conversation stays in this browser session · Not saved to a medical record</div><div class='chat-status'>{status}</div>", unsafe_allow_html=True)

    st.info("Runs locally with built-in health-information rules. No AI API key, external AI account, or per-message API charge is needed. Responses are limited to the topics covered by the built-in knowledge base.")
    st.warning("Do not use this chat for emergencies. Do not share highly sensitive identifiers. Never use its replies as a prescription.")

    starters = [
        "Help me understand my symptoms",
        "Explain a medicine in simple words",
        "Prepare questions for my doctor",
        "Build a healthy daily routine",
    ]
    cols = st.columns(2)
    for i, prompt in enumerate(starters):
        if cols[i % 2].button(prompt, key=f"chat_starter_{i}", use_container_width=True):
            st.session_state.pending_chat_prompt = prompt
            st.rerun()

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"], avatar="🩺" if msg["role"] == "assistant" else "🧑"):
            st.markdown(msg["content"])

    prompt = st.chat_input("Message Clinical Assistant…")
    if not prompt and st.session_state.get("pending_chat_prompt"):
        prompt = st.session_state.pop("pending_chat_prompt")
    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(prompt)
        with st.chat_message("assistant", avatar="🩺"):
            reply = st.write_stream(stream_ai_reply(st.session_state.chat_messages))
        st.session_state.chat_messages.append({"role": "assistant", "content": reply})

    st.markdown("</div>", unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        transcript = "\\n\\n".join(
            ("You: " if m["role"] == "user" else "Clinical Assistant: ") + m["content"]
            for m in st.session_state.chat_messages
        )
        st.download_button("⬇️ Export conversation", transcript, "clinical_tool_conversation.txt",
                           mime="text/plain", use_container_width=True)
    with right:
        if st.button("🗑️ Clear conversation", use_container_width=True):
            st.session_state.chat_messages = [{
                "role": "assistant",
                "content": "Hello! 👋 I'm your Clinical Tool assistant. What would you like help understanding today?"
            }]
            st.rerun()
    show_footer_disclaimer()


# ======================================================================================
# 8C. PAGE: PERSONAL HEALTH ORGANIZER (session-only; no patient database)
# ======================================================================================

def page_personal_assistant():
    st.markdown("## 🗓️ Personal Health Assistant")
    st.caption("A lightweight organizer for your own reminders and appointments. It does not send notifications or store medical records.")
    st.info("Privacy note: entries remain in this Streamlit session and may disappear when the session resets. Do not enter highly sensitive information.")

    if "personal_meds" not in st.session_state:
        st.session_state.personal_meds = []
    if "personal_appointments" not in st.session_state:
        st.session_state.personal_appointments = []

    tab1, tab2, tab3 = st.tabs(["💊 Medicine reminders", "📅 Appointments", "📋 My day"])

    with tab1:
        st.markdown("### Add a reminder")
        with st.form("add_personal_medicine", clear_on_submit=True):
            c1, c2 = st.columns(2)
            med_name = c1.text_input("Medicine name", placeholder="Use the name on your prescription")
            med_time = c2.time_input("Reminder time")
            med_note = st.text_input("Optional note", placeholder="e.g. after breakfast")
            med_submit = st.form_submit_button("Add reminder", type="primary")
        if med_submit:
            if not med_name.strip():
                st.error("Enter a medicine name.")
            else:
                st.session_state.personal_meds.append({
                    "name": med_name.strip(), "time": med_time.strftime("%H:%M"),
                    "note": med_note.strip(), "done": False
                })
                st.success("Reminder added to this session.")
        if st.session_state.personal_meds:
            st.markdown("### Your reminders")
            for idx, item in enumerate(st.session_state.personal_meds):
                c1, c2, c3 = st.columns([5, 2, 1])
                c1.markdown(f"**{item['name']}**  \n<small>{item['time']} · {item['note'] or 'No note'}</small>", unsafe_allow_html=True)
                checked = c2.checkbox("Taken", value=item["done"], key=f"med_done_{idx}")
                st.session_state.personal_meds[idx]["done"] = checked
                if c3.button("Remove", key=f"med_remove_{idx}"):
                    st.session_state.personal_meds.pop(idx)
                    st.rerun()
            st.caption("These are organizational reminders only. Follow the exact prescription and schedule provided by your clinician; this app does not recommend doses or change treatment.")
        else:
            st.caption("No reminders added yet.")

    with tab2:
        st.markdown("### Add an appointment")
        with st.form("add_personal_appointment", clear_on_submit=True):
            c1, c2 = st.columns(2)
            appt_title = c1.text_input("Appointment / doctor", placeholder="e.g. Dentist follow-up")
            appt_date = c2.date_input("Date", min_value=date.today())
            c3, c4 = st.columns(2)
            appt_time = c3.time_input("Time", value=datetime.now().replace(second=0, microsecond=0).time())
            appt_place = c4.text_input("Clinic / location (optional)")
            appt_submit = st.form_submit_button("Save appointment", type="primary")
        if appt_submit:
            if not appt_title.strip():
                st.error("Enter an appointment title.")
            else:
                st.session_state.personal_appointments.append({
                    "title": appt_title.strip(), "date": appt_date.isoformat(),
                    "time": appt_time.strftime("%H:%M"), "place": appt_place.strip()
                })
                st.success("Appointment saved to this session.")
        if st.session_state.personal_appointments:
            for idx, item in enumerate(sorted(st.session_state.personal_appointments, key=lambda x: (x["date"], x["time"]))):
                with st.container(border=True):
                    a, b = st.columns([5, 1])
                    a.markdown(f"**{item['title']}**  \n{item['date']} at {item['time']}  \n{item['place'] or 'Location not added'}")
                    if b.button("Remove", key=f"appt_remove_{idx}"):
                        # Remove the matching record from the underlying list.
                        st.session_state.personal_appointments.remove(item)
                        st.rerun()
        else:
            st.caption("No appointments saved yet.")

    with tab3:
        st.markdown("### Your session overview")
        total = len(st.session_state.personal_meds)
        taken = sum(1 for x in st.session_state.personal_meds if x["done"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Medicine reminders", total)
        c2.metric("Marked taken", taken)
        c3.metric("Appointments", len(st.session_state.personal_appointments))
        upcoming = sorted(
            [x for x in st.session_state.personal_appointments if x["date"] >= date.today().isoformat()],
            key=lambda x: (x["date"], x["time"])
        )
        if upcoming:
            st.markdown("**Upcoming appointments**")
            for item in upcoming:
                st.write(f"• {item['date']} · {item['time']} — {item['title']}")
        else:
            st.caption("No upcoming appointments in this session.")
        if st.button("Clear all organizer entries", type="secondary"):
            st.session_state.personal_meds = []
            st.session_state.personal_appointments = []
            st.rerun()

    show_footer_disclaimer()


# ======================================================================================
# 9. PAGE: MEDICINE DATABASE
# ======================================================================================

@st.cache_data(ttl=86400, show_spinner=False)
def load_rxnorm_ingredients():
    """Load a broad ingredient-name index from the public NIH RxNorm API.
    Names only: this is not a prescribing, dosage, or brand-equivalence database.
    """
    url = "https://rxnav.nlm.nih.gov/REST/allconcepts.json"
    response = requests.get(url, params={"tty": "IN"}, timeout=20)
    response.raise_for_status()
    payload = response.json()
    names = []
    for group in payload.get("minConceptGroup", {}).get("minConcept", []) or []:
        name = (group.get("name") or "").strip()
        rxcui = str(group.get("rxcui") or "").strip()
        if name and rxcui:
            names.append({"name": name, "rxcui": rxcui})
    # Stable unique list; cap the in-app index at 5,000 to keep rendering responsive.
    unique = {}
    for item in names:
        unique.setdefault(item["name"].casefold(), item)
    return sorted(unique.values(), key=lambda x: x["name"].casefold())[:5000]


def page_medicine_db():
    st.markdown("## 💊 Medicine & Ingredient Reference")
    st.caption("Search generic ingredient names and browse educational reference entries. This is not a prescribing tool.")
    st.markdown(
        "<div class='emergency-banner' style='border-left-color:#6366f1;'>"
        "This reference is for identification and education only. A search result is not a "
        "recommendation to take a medicine. It does not provide dosage, diagnose illness, or "
        "confirm availability/brand equivalence in India. Never start, stop, or combine medicines "
        "without advice from a qualified doctor or pharmacist. Antibiotics, steroids, blood thinners, "
        "opioids, psychiatric medicines and other prescription medicines need professional supervision."
        "</div>", unsafe_allow_html=True,
    )

    curated = {}
    for category, info in MEDICINE_CATEGORIES.items():
        for name, desc in info["items"].items():
            curated[name.casefold()] = {
                "name": name, "description": desc, "category": category,
                "rx": bool(info["rx"]), "source": "Curated app reference"
            }

    with st.spinner("Loading the searchable ingredient catalogue…"):
        try:
            rx_items = load_rxnorm_ingredients()
            online_ok = True
        except Exception:
            rx_items = []
            online_ok = False

    if online_ok:
        st.success(f"Ingredient index loaded: {len(rx_items):,} searchable generic ingredient entries (RxNorm).")
    else:
        st.warning("The external ingredient index is temporarily unavailable. Showing the built-in reference list.")

    query = st.text_input(
        "Search medicine / generic ingredient",
        placeholder="e.g. paracetamol, amoxicillin, metformin…",
        help="Search by generic ingredient name. Brand names may not be included."
    ).strip().casefold()

    if query:
        curated_matches = [
            item for item in curated.values()
            if query in item["name"].casefold() or query in item["description"].casefold()
        ]
        rx_matches = [
            item for item in rx_items if query in item["name"].casefold()
        ][:100]
        seen = {x["name"].casefold() for x in curated_matches}
        rx_matches = [x for x in rx_matches if x["name"].casefold() not in seen]
        st.caption(f"{len(curated_matches) + len(rx_matches)} result(s) shown (maximum 100 external matches).")
        for item in curated_matches[:100]:
            badge = "Prescription supervision" if item["rx"] else "Classification varies by product/country"
            with st.expander(f"{item['name']}  ·  {item['category']}"):
                st.write(item["description"])
                st.caption(f"{badge} · {item['source']}")
        for item in rx_matches:
            with st.expander(item["name"]):
                st.write("Generic ingredient name listed in the NIH RxNorm terminology.")
                st.caption(f"RxNorm concept ID: {item['rxcui']} · Ingredient listing only; verify clinical use with a professional.")
        if not curated_matches and not rx_matches:
            st.info("No matching ingredient found. Try the generic name or a shorter spelling.")
    else:
        st.info("Type a medicine or ingredient name to search. Browse the curated reference categories below.")
        tabs = st.tabs(list(MEDICINE_CATEGORIES.keys()))
        for tab, (category, info) in zip(tabs, MEDICINE_CATEGORIES.items()):
            with tab:
                for name, desc in info["items"].items():
                    with st.expander(name):
                        st.write(desc)
                        st.caption("Prescription status and suitability vary by medicine, strength, patient and country.")

    st.caption("Catalogue source: NIH National Library of Medicine RxNorm terminology. RxNorm is an ingredient terminology index, not a clinical prescribing guide. Verify every medicine with a licensed clinician or pharmacist.")
    show_footer_disclaimer()


# ======================================================================================
# 10. PAGE: BMI CALCULATOR
# ======================================================================================

def page_bmi():
    st.markdown("## ⚖️ Professional BMI Assessment")
    st.caption("Enter the required patient details and measurement information to create a printable PDF report.")
    st.markdown(
        "<div class='card'><b>Patient information</b><p style='color:#94a3b8;margin-bottom:0;'>"
        "Your full name is required. Other fields improve the report and provide context for interpreting BMI.</p></div>",
        unsafe_allow_html=True,
    )

    with st.form("bmi_assessment_form", clear_on_submit=False):
        st.markdown("### 1. Patient details")
        c1, c2 = st.columns(2)
        with c1:
            user_name = st.text_input("Full name *", placeholder="Enter patient's full name")
            dob = st.date_input("Date of birth", value=date(2000, 1, 1), min_value=date(1900, 1, 1), max_value=date.today())
            mobile = st.text_input("Mobile number", placeholder="e.g. +91 98765 43210")
        with c2:
            gender = st.selectbox("Sex (for report context)", ["Prefer not to say", "Female", "Male", "Intersex / Other"])
            weighing_date = st.date_input("Date of weighing *", value=date.today(), max_value=date.today())
            patient_id = st.text_input("Patient / record ID (optional)", placeholder="Optional reference number")

        st.markdown("### 2. Body measurements")
        c3, c4, c5 = st.columns(3)
        with c3:
            weight = st.number_input("Weight (kg) *", min_value=1.0, max_value=400.0, value=70.0, step=0.1)
        with c4:
            height_cm = st.number_input("Height (cm) *", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
        with c5:
            waist_cm = st.number_input("Waist circumference (cm)", min_value=0.0, max_value=250.0, value=0.0, step=0.5,
                                       help="Optional. Enter 0 if not measured.")
        c6, c7 = st.columns(2)
        with c6:
            body_type = st.selectbox("Body type", ["Not specified", "Average", "Athletic / muscular", "Slim", "Broad / stocky"])
        with c7:
            activity = st.selectbox("Usual activity level", ["Not specified", "Sedentary", "Lightly active", "Moderately active", "Very active"])

        st.markdown("### 3. Health context (optional)")
        conditions = [
            "Diabetes", "High blood pressure", "Low blood pressure", "Heart condition",
            "Thyroid condition", "Kidney condition", "Liver condition", "Pregnancy",
            "History of eating disorder", "Other / not listed"
        ]
        health_conditions = st.multiselect("Known conditions", conditions)
        current_medicines = st.text_area("Current medicines / supplements", placeholder="List names if the patient chooses to share them. Do not enter doses unless needed for your own record.")
        notes = st.text_area("Additional notes", placeholder="Optional notes for the clinician or patient record…")
        consent = st.checkbox("I confirm these details were entered with the patient's knowledge and are accurate to the best of my knowledge.")
        submitted = st.form_submit_button("Calculate BMI & Generate Report", type="primary", use_container_width=True)

    if submitted:
        errors = []
        if not user_name.strip():
            errors.append("Full name is compulsory.")
        if weighing_date > date.today():
            errors.append("Date of weighing cannot be in the future.")
        if dob > weighing_date:
            errors.append("Date of birth cannot be after the weighing date.")
        if mobile.strip() and not re.fullmatch(r"[+()\-\s\d]{7,20}", mobile.strip()):
            errors.append("Please enter a valid mobile number or leave it blank.")
        if not consent:
            errors.append("Please confirm the patient details before generating the report.")
        if errors:
            for error in errors:
                st.error(error)
            return

        age_years = (weighing_date - dob).days / 365.2425
        bmi = weight / ((height_cm / 100) ** 2)
        status, advice_list = bmi_category(bmi)
        lo_kg, hi_kg = ideal_weight_range_kg(height_cm)
        adult_interpretation = age_years >= 20

        if not adult_interpretation:
            interpretation = "Adult BMI categories are not appropriate for this age. A child/teen BMI-for-age percentile assessment by a qualified clinician is needed."
            status_display = "Age-specific assessment required"
        else:
            interpretation = "BMI is a screening measure and should be interpreted alongside clinical history and body composition."
            status_display = status

        if "Diabetes" in health_conditions:
            advice_list = ["Diabetes noted: discuss weight and nutrition goals with the treating clinician."] + advice_list
        if "High blood pressure" in health_conditions:
            advice_list = ["High blood pressure noted: follow the clinician's monitoring and treatment plan."] + advice_list
        if "Pregnancy" in health_conditions:
            advice_list = ["Pregnancy noted: standard BMI-based weight advice is not suitable during pregnancy; consult the maternity care team."]

        st.session_state.bmi_history.append({
            "date": weighing_date.isoformat(), "weight": weight, "bmi": round(bmi, 2),
            "name": user_name.strip()
        })

        st.markdown("### Assessment summary")
        m1, m2, m3 = st.columns(3)
        m1.metric("BMI", f"{bmi:.1f}")
        m2.metric("Category", status_display)
        m3.metric("Healthy adult reference range", f"{lo_kg}–{hi_kg} kg" if adult_interpretation else "Not applied")
        if adult_interpretation:
            render_bmi_gauge(bmi)
        st.info(interpretation)

        st.markdown("#### General considerations")
        for point in advice_list:
            st.markdown(f"- {point}")

        report_lines = [
            "CLINICAL TOOL | BMI ASSESSMENT REPORT",
            "PATIENT DETAILS",
            f"Full name: {user_name.strip()}",
            f"Date of birth: {dob.isoformat()}",
            f"Age on weighing date: {age_years:.1f} years",
            f"Sex: {gender}",
            f"Mobile: {mobile.strip() or 'Not provided'}",
            f"Patient / record ID: {patient_id.strip() or 'Not provided'}",
            "",
            "MEASUREMENT DETAILS",
            f"Date of weighing: {weighing_date.isoformat()}",
            f"Report generated: {date.today().isoformat()}",
            f"Height: {height_cm:.1f} cm",
            f"Weight: {weight:.1f} kg",
            f"BMI: {bmi:.2f} kg/m²",
            f"Interpretation: {status_display}",
            f"Body type (self-reported): {body_type}",
            f"Activity level: {activity}",
            f"Waist circumference: {waist_cm:.1f} cm" if waist_cm else "Waist circumference: Not measured",
            f"Healthy adult reference weight range: {lo_kg}–{hi_kg} kg" if adult_interpretation else "Healthy adult reference weight range: Not applied",
            "",
            "HEALTH CONTEXT",
            f"Known conditions: {', '.join(health_conditions) if health_conditions else 'Not reported'}",
            f"Current medicines / supplements: {current_medicines.strip() or 'Not provided'}",
            f"Additional notes: {notes.strip() or 'None'}",
            "",
            "GENERAL CONSIDERATIONS",
        ] + [f"- {item}" for item in advice_list] + [
            "",
            "IMPORTANT INTERPRETATION & LIMITATIONS",
            interpretation,
            "BMI does not directly measure body fat or diagnose a disease. It may be less informative for muscular people and requires age-specific interpretation for children and adolescents. Pregnancy requires separate clinical assessment.",
            "This report is an informational record, not a medical diagnosis, prescription, fitness clearance, or substitute for a qualified healthcare professional.",
        ]

        pdf_bytes = generate_pdf_bytes(f"BMI Assessment — {user_name.strip()}", report_lines)
        if pdf_bytes:
            safe_filename = re.sub(r"[^A-Za-z0-9_-]+", "_", user_name.strip()).strip("_") or "patient"
            st.download_button(
                "📄 Download professional BMI PDF",
                data=pdf_bytes,
                file_name=f"BMI_Assessment_{safe_filename}_{weighing_date.isoformat()}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )
        else:
            st.error("PDF generation failed. Please ensure fpdf2 is installed and updated.")

    if st.session_state.bmi_history:
        with st.expander(f"📊 Measurement history ({len(st.session_state.bmi_history)})"):
            st.dataframe(st.session_state.bmi_history, use_container_width=True, hide_index=True)
            if st.button("Clear history"):
                st.session_state.bmi_history = []
                st.rerun()

    st.caption("BMI is a screening measure, not a diagnosis. For people under 20, use BMI-for-age assessment; during pregnancy, seek maternity-team guidance.")
    show_footer_disclaimer()


# ======================================================================================
# 11. PAGE: HEALTH GUIDANCE
# ======================================================================================

def page_health_guidance():
    st.markdown("## 🥗 Lifestyle & Chronic Condition Guidance")
    options = [f"{info['icon']} {name}" for name, info in HEALTH_GUIDES.items()]
    selected_option = st.selectbox("Select a condition to view your personalized guide:", options)
    condition = selected_option.split(" ", 1)[1]
    info = HEALTH_GUIDES[condition]

    st.markdown(f"### {info['icon']} Management Plan for {condition}")
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    for i, point in enumerate(info["points"], 1):
        st.markdown(f"**{i}.** {point}")
    st.markdown("</div>", unsafe_allow_html=True)
    st.info("💡 **Pro tip:** Consistency beats intensity. Start with just two of these habits today.")
    show_footer_disclaimer()


# ======================================================================================
# 12. PAGE: SYMPTOM CHECKER
# ======================================================================================

def page_symptom_checker():
    st.markdown("## 🩺 Symptom Checker & Triage")
    st.caption("Select a symptom to get general self-care guidance and know when it's time to see a doctor.")

    symptom = st.selectbox("Select your symptom:", list(SYMPTOM_DIAGNOSTICS.keys()))

    if st.button("Get Guidance", type="primary"):
        data = SYMPTOM_DIAGNOSTICS[symptom]

        st.markdown(
            f"<div class='card'>"
            f"<h4>Guidance for {symptom}</h4>"
            f"{triage_badge(data['triage'])}"
            f"<p style='margin-top:14px;'><b>🏡 Self-care:</b> {data['remedy']}</p>"
            f"<p><b>💊 Commonly used OTC options:</b> {data['medicine']}</p>"
            f"<p><b>🚫 Avoid:</b> {data['avoid']}</p>"
            f"<div class='emergency-banner'><b>⚠️ Seek urgent care if:</b> {data['urgency']}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        if data["triage"] == "Red":
            st.error("🚨 This symptom pattern can be serious. Please consult a doctor promptly, or "
                      "emergency services if symptoms are severe or worsening.")

        spec = DISEASE_MAP.get(data.get("specialist", ""), None)
        if spec:
            st.markdown(f"**Suggested specialist:** {spec}")
            if st.button("🔍 Find this specialist near me"):
                st.session_state.active_page = "Find a Doctor"
                st.rerun()

        report_lines = [
            f"Symptom: {symptom}",
            f"Triage level: {data['triage']}",
            "## Self-care",
            data["remedy"],
            "## Commonly used OTC options",
            data["medicine"],
            "## Avoid",
            data["avoid"],
            "## Seek urgent care if",
            data["urgency"],
        ]
        pdf_bytes = generate_pdf_bytes(f"Symptom Report — {symptom}", report_lines)
        if pdf_bytes:
            st.download_button("📥 Download this guidance as PDF", data=pdf_bytes,
                                file_name=f"symptom_{symptom.replace(' ', '_')}.pdf", mime="application/pdf")

    show_footer_disclaimer()


# ======================================================================================
# 13. PAGE: ABOUT
# ======================================================================================

def page_about():
    st.markdown("## 👨‍💻 About Clinical Tool")
    st.markdown(
        "<div class='card'><p>Hi, I'm <b>Md Dilshad Amir</b> — the developer of Clinical Tool. "
        "I built this app to make everyday health information clearer and more accessible: a quick "
        "way to understand symptoms, find the right specialist, track your BMI, and build healthier "
        "habits.</p>"
        "<p>Built with Python and Streamlit. Feedback and feature requests are always welcome at "
        "<b>mddilshadamir@gmail.com</b>.</p></div>",
        unsafe_allow_html=True,
    )
    show_footer_disclaimer()


# ======================================================================================
# 14. ROUTER
# ======================================================================================
PAGE_FUNCS = {
    "Home": page_home,
    "Health Assistant": page_chatbot,
    "Personal Assistant": page_personal_assistant,
    "Find a Doctor": page_find_doctor,
    "Medicine Database": page_medicine_db,
    "BMI Calculator": page_bmi,
    "Health Guidance": page_health_guidance,
    "Symptom Checker": page_symptom_checker,
    "About": page_about,
}
PAGE_FUNCS.get(st.session_state.active_page, page_home)()

# ======================================================================================
# 15. GLOBAL FOOTER
# ======================================================================================
st.write("---")
st.markdown(
    """
    <div style='text-align:center; color:#64748b; padding: 10px 0 24px;'>
        <p>🚨 <b>Emergency Services (India):</b> Dial 102 / 108 (Ambulance) or 112 (National Emergency Number).</p>
        <p>© 2026 Clinical Tool — built by Md Dilshad Amir.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
