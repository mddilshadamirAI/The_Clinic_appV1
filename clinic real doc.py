"""
CLINICAL TOOL
A health information & self-triage companion.
Built with Streamlit. Developed by Md Dilshad Amir.

IMPORTANT: This application provides general health information only.
It is NOT a diagnostic tool and does NOT replace a licensed clinician.
"""

import difflib
import io
import re
import urllib.parse
from datetime import date, datetime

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
    page_title="Clinical Tool | Health Companion",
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

/* ---------- WhatsApp-style chat ---------- */
.wa-wrap { border-radius: 16px; overflow: hidden; border: 1px solid rgba(148,163,184,0.18);
    box-shadow: 0 10px 30px -12px rgba(0,0,0,0.6); margin-bottom: 10px; }
.wa-header { display: flex; align-items: center; gap: 12px; padding: 12px 18px;
    background: linear-gradient(90deg, #075e54, #0d9488); }
.wa-avatar { width: 42px; height: 42px; border-radius: 50%; background: rgba(255,255,255,0.18);
    display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.wa-title { font-weight: 700; color: #ffffff; font-size: 1rem; line-height: 1.2; }
.wa-status { font-size: 0.76rem; color: #d1fae5; display:flex; align-items:center; gap:5px; }
.wa-dot-online { width:7px; height:7px; border-radius:50%; background:#4ade80; display:inline-block; }
.wa-screen { background: #0b141a; background-image: radial-gradient(rgba(255,255,255,0.025) 1px, transparent 1px);
    background-size: 14px 14px; padding: 16px 16px 6px; min-height: 160px; }
.wa-day { text-align: center; margin: 6px 0 12px; }
.wa-day span { background: rgba(255,255,255,0.08); color: #cbd5e1; font-size: 0.72rem;
    padding: 3px 10px; border-radius: 8px; }
.wa-row { display: flex; margin: 3px 0; }
.wa-row.out { justify-content: flex-end; }
.wa-row.in { justify-content: flex-start; }
.wa-bubble { max-width: 78%; padding: 7px 10px 6px; border-radius: 10px; font-size: 0.92rem;
    line-height: 1.45; color: #e9edef; animation: fadeInUp 0.25s ease both; word-wrap: break-word; }
.wa-bubble b { color: #99f6e4; }
.wa-bubble.in-b { background: #1f2c34; border-top-left-radius: 2px; }
.wa-bubble.out-b { background: #075e54; border-top-right-radius: 2px; }
.wa-meta { font-size: 0.66rem; color: #8696a0; margin-top: 2px; text-align: right; white-space: nowrap; }
.wa-tick { color: #53bdeb; margin-left: 3px; font-weight: 700; }
.wa-typing-bubble { background: #1f2c34; border-top-left-radius: 2px; display: inline-flex;
    gap: 4px; padding: 10px 14px; border-radius: 10px; }

div[data-testid="stChatInput"] { border-radius: 999px !important; }
div[data-testid="stChatInput"] textarea { background-color: #1e293b !important; border-radius: 999px !important; }

.stButton>button, .stDownloadButton>button {
    transition: transform .12s ease, background-color .15s ease !important;
}
.stButton>button:active, .stDownloadButton>button:active { transform: scale(0.97) !important; }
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
# professional supervision; this is a general guide, not a legal classification, and
# availability varies by country. Entries are individually searchable (not bundled under
# slash-separated names) so the in-app search and chatbot can match each one directly.
MEDICINE_CATEGORIES = {
    "Pain & Fever": {
        "rx": False,
        "items": {
            "Paracetamol": "Common fever and mild pain reliever.",
            "Acetaminophen": "Same active ingredient as paracetamol; reduces fever and headaches.",
            "Ibuprofen": "NSAID that reduces inflammation, body aches, and fever.",
            "Aspirin": "NSAID for minor pain; low dose used under medical supervision for heart protection.",
            "Naproxen": "Longer-lasting NSAID relief for muscle and joint pain.",
            "Diclofenac": "Prescription-strength NSAID for joint and muscle inflammation.",
            "Mefenamic Acid": "NSAID often used for menstrual and mild-to-moderate pain.",
            "Etoricoxib": "COX-2 selective NSAID for arthritis and acute pain (prescription).",
            "Tramadol": "Prescription opioid-like medicine for moderate to severe pain.",
            "Codeine": "Mild opioid pain reliever, often combined with cough treatments.",
            "Oxycodone": "Strong prescription opioid for severe pain; high dependence risk.",
            "Hydrocodone": "Prescription opioid for severe injury-related pain.",
            "Meloxicam": "NSAID that relieves stiffness and pain from arthritis.",
            "Celecoxib": "COX-2 selective NSAID for chronic pain and arthritis.",
            "Morphine": "Hospital-grade opioid for intense, severe pain.",
            "Fentanyl": "Extremely potent opioid; clinical/hospital use only.",
            "Ketorolac": "Short-term NSAID for severe post-surgery pain.",
            "Piroxicam": "Long-acting NSAID for joint pain and swelling.",
            "Indomethacin": "NSAID used specifically for gout pain and inflammation.",
            "Nimesulide": "NSAID used for short-term pain and fever in some countries.",
            "Sumatriptan": "Triptan that treats migraine headaches once they start.",
            "Rizatriptan": "Fast-acting triptan for migraine relief (prescription).",
            "Butalbital": "Barbiturate-combination medicine for tension headaches (prescription).",
            "Topiramate": "Anticonvulsant also used to prevent frequent migraines (prescription).",
            "Propranolol": "Beta-blocker also used off-label to prevent migraines (prescription).",
            "Flunarizine": "Prescription medicine used for migraine prevention.",
            "Tapentadol": "Prescription opioid-class pain reliever for moderate-severe pain.",
            "Buprenorphine": "Opioid used for pain and in opioid-dependence treatment (prescription).",
            "Pentazocine": "Prescription opioid for moderate to severe pain.",
            "Capsaicin Cream": "Topical cream that can ease nerve and joint pain.",
            "Diclofenac Gel": "Topical NSAID gel for localized joint/muscle pain.",
            "Lidocaine Patch": "Topical anesthetic patch for localized nerve pain (prescription).",
        },
    },
    "Allergies & Respiratory": {
        "rx": False,
        "items": {
            "Cetirizine": "Daily antihistamine for sneezing and itchy eyes.",
            "Loratadine": "Non-drowsy antihistamine for seasonal allergies.",
            "Fexofenadine": "Non-drowsy antihistamine for hay fever and hives.",
            "Diphenhydramine": "Sedating antihistamine for severe allergies; also used for sleep.",
            "Levocetirizine": "Potent antihistamine for year-round allergies.",
            "Desloratadine": "Non-drowsy antihistamine for chronic allergic symptoms.",
            "Chlorpheniramine": "Older-generation antihistamine for cold and allergy symptoms.",
            "Hydroxyzine": "Prescription antihistamine also used for anxiety-related itching.",
            "Fluticasone Nasal Spray": "Steroid nasal spray for stuffy, runny noses.",
            "Mometasone Nasal Spray": "Steroid nasal spray for long-term allergy congestion.",
            "Budesonide Nasal Spray": "Steroid nasal spray to reduce nasal inflammation.",
            "Azelastine Nasal Spray": "Antihistamine nasal spray for allergic rhinitis (prescription).",
            "Montelukast": "Keeps airways open for asthma and allergies (prescription).",
            "Salbutamol Inhaler": "Rescue inhaler for sudden asthma or breathing trouble (prescription).",
            "Levosalbutamol": "Bronchodilator inhaler for asthma relief (prescription).",
            "Formoterol": "Long-acting bronchodilator used for asthma/COPD maintenance (prescription).",
            "Budesonide Inhaler": "Inhaled steroid to control asthma long-term (prescription).",
            "Fluticasone/Salmeterol Inhaler": "Combination inhaler for asthma and COPD control (prescription).",
            "Tiotropium": "Long-acting inhaler for COPD maintenance (prescription).",
            "Ipratropium Inhaler": "Opens airways and dries secretions in asthma/COPD (prescription).",
            "Theophylline": "Prescription medicine that relaxes muscles around the airways.",
            "Pseudoephedrine": "Oral decongestant for a blocked nose.",
            "Phenylephrine": "Oral/nasal decongestant for nasal congestion.",
            "Oxymetazoline Nasal Spray": "Fast-acting decongestant spray; not for long-term daily use.",
            "Guaifenesin": "Expectorant that thins mucus to make coughing more productive.",
            "Dextromethorphan": "Cough suppressant that blocks the urge to cough.",
            "Bromhexine": "Mucolytic that helps clear sticky phlegm.",
            "Ambroxol": "Mucolytic used in cough syrups to loosen chest congestion.",
            "Codeine Cough Syrup": "Prescription cough suppressant for severe, persistent cough.",
            "Montelukast + Levocetirizine": "Combination for allergic rhinitis with asthma symptoms (prescription).",
        },
    },
    "Digestion & Stomach": {
        "rx": False,
        "items": {
            "Omeprazole": "Proton-pump inhibitor that reduces acid for heartburn and reflux.",
            "Pantoprazole": "Proton-pump inhibitor for stomach acid issues and GERD.",
            "Esomeprazole": "Stronger proton-pump inhibitor for chronic heartburn.",
            "Rabeprazole": "Proton-pump inhibitor that heals acid-related ulcers.",
            "Lansoprazole": "Proton-pump inhibitor that protects the stomach lining.",
            "Ranitidine": "Older H2-blocker for occasional heartburn (restricted in some countries).",
            "Famotidine": "H2-blocker that reduces stomach acid before a meal.",
            "Antacid (e.g. Calcium Carbonate Combo)": "Neutralizes stomach acid immediately.",
            "Simethicone": "Reduces painful bloating and trapped gas.",
            "Loperamide": "Stops sudden diarrhea; short-term use only.",
            "Oral Rehydration Salts (ORS)": "Replaces fluids and electrolytes lost in diarrhea.",
            "Racecadotril": "Prescription antidiarrheal that reduces fluid loss in the gut.",
            "Bisacodyl": "Stimulant laxative for occasional constipation.",
            "Lactulose": "Gentle osmotic laxative for constipation.",
            "Polyethylene Glycol (PEG)": "Osmotic laxative widely used for constipation relief.",
            "Senna": "Plant-based stimulant laxative.",
            "Psyllium Husk": "Natural fiber supplement for regular bowel movements.",
            "Ondansetron": "Prescription medicine for severe nausea and vomiting.",
            "Domperidone": "Helps with bloating and nausea after eating (prescription in many countries).",
            "Metoclopramide": "Prescription medicine that speeds stomach emptying and eases nausea.",
            "Dicyclomine": "Prescription antispasmodic for stomach cramps.",
            "Hyoscine Butylbromide": "Prescription antispasmodic for abdominal cramping.",
            "Mebeverine": "Prescription antispasmodic often used for IBS.",
            "Rifaximin": "Antibiotic used for traveler's diarrhea and some IBS symptoms (prescription).",
            "Sucralfate": "Coats and protects stomach ulcers (prescription).",
            "Misoprostol": "Prescription medicine that protects against NSAID-related ulcers.",
            "Activated Charcoal": "Used for certain cases of poisoning, under medical guidance only.",
            "Dimenticone": "Anti-colic/anti-gas drop sometimes used in infants (check with pediatrician).",
        },
    },
    "Antibiotics": {
        "rx": True,
        "items": {
            "Amoxicillin": "Penicillin-class antibiotic for throat and ear infections.",
            "Amoxicillin-Clavulanate": "Broad-spectrum antibiotic for resistant bacterial infections.",
            "Ampicillin": "Penicillin-class antibiotic for various bacterial infections.",
            "Penicillin V": "Classic antibiotic for strep throat and similar infections.",
            "Azithromycin": "Short-course macrolide antibiotic for respiratory/skin infections.",
            "Clarithromycin": "Macrolide antibiotic for respiratory infections.",
            "Erythromycin": "Older macrolide antibiotic, also used topically for acne.",
            "Ciprofloxacin": "Fluoroquinolone antibiotic for urinary and some skin infections.",
            "Levofloxacin": "Fluoroquinolone antibiotic for respiratory infections.",
            "Ofloxacin": "Fluoroquinolone antibiotic, also used as eye/ear drops.",
            "Moxifloxacin": "Fluoroquinolone antibiotic for respiratory and eye infections.",
            "Doxycycline": "Tetracycline antibiotic for acne and various bacterial illnesses.",
            "Minocycline": "Tetracycline antibiotic, often used for persistent acne.",
            "Tetracycline": "Older broad-spectrum antibiotic.",
            "Cephalexin": "First-generation cephalosporin for skin and bone infections.",
            "Cefuroxime": "Cephalosporin antibiotic for respiratory and urinary infections.",
            "Cefixime": "Cephalosporin antibiotic for bacterial infections of the ear, throat, urinary tract.",
            "Cefpodoxime": "Cephalosporin antibiotic for common bacterial infections.",
            "Ceftriaxone": "Injectable cephalosporin for serious bacterial infections (hospital use).",
            "Metronidazole": "Treats infections caused by parasites or anaerobic bacteria.",
            "Tinidazole": "Similar to metronidazole; used for parasitic and anaerobic infections.",
            "Clindamycin": "Strong antibiotic for deep skin or dental infections.",
            "Nitrofurantoin": "Used specifically for uncomplicated urinary tract infections.",
            "Trimethoprim-Sulfamethoxazole (Co-trimoxazole)": "Combination antibiotic for UTIs and other infections.",
            "Vancomycin": "Potent antibiotic for serious resistant infections (hospital use).",
            "Linezolid": "Antibiotic for drug-resistant bacterial infections.",
            "Gentamicin": "Injectable/topical aminoglycoside antibiotic for serious infections.",
            "Amikacin": "Aminoglycoside antibiotic for severe hospital-acquired infections.",
            "Chloramphenicol": "Antibiotic eye drops/ointment for bacterial eye infections.",
            "Rifampicin": "Key antibiotic in tuberculosis treatment (combination therapy).",
            "Isoniazid": "Core antibiotic used in tuberculosis treatment (combination therapy).",
            "Ethambutol": "Antibiotic used as part of combination tuberculosis therapy.",
            "Pyrazinamide": "Antibiotic used as part of combination tuberculosis therapy.",
            "Mupirocin Ointment": "Topical antibiotic for infected skin wounds or nasal MRSA carriage.",
            "Fusidic Acid Cream": "Topical antibiotic for localized skin infections.",
            "Neomycin + Polymyxin Ointment": "Topical combination antibiotic for minor skin infections.",
        },
    },
    "Antivirals & Antifungals": {
        "rx": True,
        "items": {
            "Acyclovir": "Antiviral for cold sores, chickenpox, and shingles.",
            "Valacyclovir": "Antiviral for genital herpes and shingles.",
            "Famciclovir": "Antiviral alternative for herpes/shingles treatment.",
            "Oseltamivir": "Reduces the duration of influenza if started early.",
            "Zanamivir": "Inhaled antiviral for influenza treatment.",
            "Remdesivir": "Hospital-administered antiviral used for certain viral infections.",
            "Tenofovir": "Antiviral used in HIV and hepatitis B treatment.",
            "Lamivudine": "Antiviral used in HIV and hepatitis B treatment.",
            "Efavirenz": "Antiretroviral used as part of HIV combination therapy.",
            "Sofosbuvir": "Direct-acting antiviral used for hepatitis C treatment.",
            "Fluconazole": "Oral antifungal for yeast infections.",
            "Itraconazole": "Oral antifungal for more resistant fungal infections.",
            "Voriconazole": "Antifungal for serious invasive fungal infections (hospital use).",
            "Terbinafine": "Strong oral/topical antifungal for nail and skin fungus.",
            "Griseofulvin": "Older oral antifungal for ringworm infections.",
            "Clotrimazole Cream": "Topical antifungal for athlete's foot and skin fungus (often OTC).",
            "Miconazole Cream": "Topical antifungal for skin and vaginal yeast infections (often OTC).",
            "Ketoconazole Cream/Shampoo": "Antifungal for skin fungus and dandruff.",
            "Nystatin": "Antifungal used for oral thrush and some skin infections.",
            "Albendazole": "Deworming medicine for intestinal parasites (often OTC in some countries).",
            "Mebendazole": "Deworming medicine for common intestinal worms.",
            "Ivermectin": "Antiparasitic used for scabies and certain worm infections (prescription).",
        },
    },
    "Diabetes": {
        "rx": True,
        "items": {
            "Metformin": "First-line medicine that controls blood sugar in type 2 diabetes.",
            "Glimepiride": "Sulfonylurea that stimulates insulin release.",
            "Gliclazide": "Sulfonylurea used to control blood sugar.",
            "Glipizide": "Sulfonylurea that helps the pancreas release insulin.",
            "Pioglitazone": "Improves insulin sensitivity in type 2 diabetes.",
            "Sitagliptin": "DPP-4 inhibitor that helps regulate blood sugar levels.",
            "Vildagliptin": "DPP-4 inhibitor used alongside other diabetes medicines.",
            "Linagliptin": "DPP-4 inhibitor for blood sugar control.",
            "Empagliflozin": "SGLT2 inhibitor that also supports heart and kidney health.",
            "Dapagliflozin": "SGLT2 inhibitor that lowers blood sugar via the kidneys.",
            "Canagliflozin": "SGLT2 inhibitor for type 2 diabetes management.",
            "Liraglutide": "Injectable GLP-1 agonist that aids blood sugar and weight control.",
            "Semaglutide": "Injectable/oral GLP-1 agonist for diabetes and weight management.",
            "Dulaglutide": "Weekly injectable GLP-1 agonist for type 2 diabetes.",
            "Insulin Glargine": "Long-acting basal insulin for steady blood sugar control.",
            "Insulin Detemir": "Long-acting basal insulin option.",
            "Insulin Degludec": "Ultra-long-acting basal insulin.",
            "Insulin Aspart": "Rapid-acting insulin taken around meals.",
            "Insulin Lispro": "Rapid-acting insulin for mealtime blood sugar control.",
            "Regular (Soluble) Insulin": "Short-acting insulin used around meals or in hospital settings.",
            "Acarbose": "Slows carbohydrate absorption to reduce blood sugar spikes.",
        },
    },
    "Heart & Blood Pressure": {
        "rx": True,
        "items": {
            "Amlodipine": "Calcium channel blocker that relaxes blood vessels to lower blood pressure.",
            "Nifedipine": "Calcium channel blocker for high blood pressure and angina.",
            "Lisinopril": "ACE inhibitor that lowers blood pressure and protects the heart/kidneys.",
            "Enalapril": "ACE inhibitor used for blood pressure and heart failure.",
            "Ramipril": "ACE inhibitor for blood pressure and cardiovascular protection.",
            "Losartan": "ARB that manages high blood pressure.",
            "Telmisartan": "ARB for blood pressure and heart health.",
            "Valsartan": "ARB used for blood pressure and heart failure.",
            "Olmesartan": "ARB for long-term blood pressure control.",
            "Metoprolol": "Beta-blocker that slows heart rate and lowers blood pressure.",
            "Atenolol": "Beta-blocker for blood pressure and angina.",
            "Bisoprolol": "Beta-blocker commonly used in heart failure management.",
            "Carvedilol": "Beta-blocker that helps the heart pump more efficiently.",
            "Hydrochlorothiazide": "Thiazide diuretic that helps the body shed excess fluid.",
            "Chlorthalidone": "Long-acting thiazide-like diuretic for blood pressure.",
            "Furosemide": "Loop diuretic for fluid overload and heart failure.",
            "Torsemide": "Loop diuretic used in heart failure and fluid retention.",
            "Spironolactone": "Potassium-sparing diuretic for heart failure and fluid buildup.",
            "Eplerenone": "Potassium-sparing diuretic used in heart failure.",
            "Atorvastatin": "Statin that lowers LDL (bad) cholesterol.",
            "Rosuvastatin": "Potent statin for cholesterol management.",
            "Simvastatin": "Standard statin to lower cholesterol.",
            "Pravastatin": "Statin option with fewer drug interactions.",
            "Ezetimibe": "Reduces cholesterol absorption in the gut; often combined with a statin.",
            "Fenofibrate": "Lowers triglycerides and raises good cholesterol.",
            "Clopidogrel": "Antiplatelet that helps prevent blood clots and heart attacks.",
            "Ticagrelor": "Antiplatelet used after heart attack or stent placement.",
            "Prasugrel": "Antiplatelet used to prevent clotting after cardiac procedures.",
            "Warfarin": "Anticoagulant that prevents harmful blood clots; needs regular monitoring.",
            "Apixaban": "Newer oral anticoagulant for stroke/clot prevention.",
            "Rivaroxaban": "Newer oral anticoagulant for atrial fibrillation and clot prevention.",
            "Dabigatran": "Oral anticoagulant alternative to warfarin.",
            "Digoxin": "Helps control heart rate/rhythm and strengthens heart contractions.",
            "Amiodarone": "Antiarrhythmic used for serious irregular heart rhythms.",
            "Isosorbide Mononitrate": "Prevents angina (chest pain) episodes in heart disease.",
            "Nitroglycerin (Sublingual)": "Fast-acting medicine to relieve an angina attack.",
            "Sacubitril-Valsartan": "Combination medicine used in chronic heart failure.",
        },
    },
    "Thyroid & Hormones": {
        "rx": True,
        "items": {
            "Levothyroxine": "Replaces hormone for an underactive thyroid (hypothyroidism).",
            "Liothyronine": "Faster-acting thyroid hormone, sometimes combined with levothyroxine.",
            "Carbimazole": "Reduces thyroid hormone production in an overactive thyroid.",
            "Methimazole": "Reduces thyroid hormone production in hyperthyroidism.",
            "Propylthiouracil": "Used for hyperthyroidism, including in some pregnancies.",
            "Hydrocortisone (Oral)": "Replaces cortisol in adrenal insufficiency.",
            "Fludrocortisone": "Hormone replacement for certain adrenal conditions.",
            "Desmopressin": "Helps control water balance; also used for bedwetting.",
        },
    },
    "Mental Health & Nerves": {
        "rx": True,
        "items": {
            "Sertraline": "SSRI commonly used for depression and anxiety.",
            "Escitalopram": "SSRI used for anxiety and depression.",
            "Fluoxetine": "SSRI also used for OCD and some eating disorders.",
            "Paroxetine": "SSRI used for depression and social anxiety.",
            "Citalopram": "SSRI used for depression.",
            "Venlafaxine": "SNRI used for depression and anxiety.",
            "Duloxetine": "SNRI that treats depression and nerve-related pain.",
            "Amitriptyline": "Older antidepressant also used for nerve pain and migraine prevention.",
            "Nortriptyline": "Tricyclic antidepressant, also used for nerve pain.",
            "Mirtazapine": "Antidepressant that can also help with sleep and appetite.",
            "Bupropion": "Antidepressant also used to help with smoking cessation.",
            "Gabapentin": "Treats nerve pain and helps prevent certain seizures.",
            "Pregabalin": "Treats nerve pain, seizures, and generalized anxiety.",
            "Lorazepam": "Benzodiazepine for severe short-term anxiety — habit-forming.",
            "Diazepam": "Benzodiazepine for anxiety and muscle spasms — habit-forming.",
            "Alprazolam": "Benzodiazepine for panic attacks — habit-forming.",
            "Clonazepam": "Benzodiazepine for anxiety and certain seizures — habit-forming.",
            "Zolpidem": "Short-term prescription aid for sleeping problems.",
            "Zopiclone": "Short-term prescription sleep aid.",
            "Melatonin": "Supplement that can help regulate sleep-wake cycles.",
            "Quetiapine": "Antipsychotic also used for mood stabilization.",
            "Olanzapine": "Antipsychotic used for schizophrenia and bipolar disorder.",
            "Risperidone": "Antipsychotic for schizophrenia and some mood disorders.",
            "Aripiprazole": "Antipsychotic also used as an add-on for depression.",
            "Haloperidol": "Older antipsychotic for severe agitation or psychosis.",
            "Lithium": "Mood stabilizer for bipolar disorder; requires blood-level monitoring.",
            "Valproate (Sodium Valproate)": "Mood stabilizer and anticonvulsant.",
            "Lamotrigine": "Anticonvulsant also used as a mood stabilizer.",
            "Carbamazepine": "Anticonvulsant also used for nerve pain and mood stabilization.",
            "Levetiracetam": "Anticonvulsant used for seizure control.",
            "Phenytoin": "Older anticonvulsant for seizure control.",
            "Methylphenidate": "Stimulant used to treat ADHD.",
            "Atomoxetine": "Non-stimulant medicine used to treat ADHD.",
            "Donepezil": "Helps with memory symptoms in Alzheimer's disease.",
            "Memantine": "Used for moderate-to-severe Alzheimer's disease.",
            "Levodopa-Carbidopa": "Core combination treatment for Parkinson's disease tremors.",
            "Pramipexole": "Used for Parkinson's disease and restless legs syndrome.",
        },
    },
    "Muscle, Bone & Joint": {
        "rx": True,
        "items": {
            "Cyclobenzaprine": "Muscle relaxant for short-term muscle spasm relief.",
            "Methocarbamol": "Muscle relaxant for acute musculoskeletal pain.",
            "Baclofen": "Muscle relaxant for spasticity-related conditions.",
            "Tizanidine": "Muscle relaxant for muscle spasms and tightness.",
            "Allopurinol": "Prevents gout attacks by lowering uric acid.",
            "Febuxostat": "Alternative uric-acid-lowering medicine for gout.",
            "Colchicine": "Relieves pain during an acute gout flare-up.",
            "Calcium Carbonate": "Supplements bone health.",
            "Calcium Citrate": "Easier-to-absorb calcium supplement.",
            "Vitamin D3 (Cholecalciferol)": "Essential for bone and immune health.",
            "Alendronate": "Bisphosphonate that strengthens bone to prevent osteoporosis.",
            "Risedronate": "Bisphosphonate for osteoporosis treatment.",
            "Zoledronic Acid": "Injectable bisphosphonate for osteoporosis (hospital/clinic administered).",
            "Denosumab": "Injectable medicine that slows bone loss in osteoporosis.",
            "Teriparatide": "Injectable medicine that builds new bone in severe osteoporosis.",
            "Glucosamine Sulfate": "Supports joint flexibility and cushioning.",
            "Chondroitin Sulfate": "Supports joint health and cartilage cushioning.",
            "Methotrexate (Low Dose)": "Used for rheumatoid arthritis and some autoimmune conditions.",
            "Hydroxychloroquine": "Used for rheumatoid arthritis and lupus.",
            "Sulfasalazine": "Reduces inflammation in rheumatoid arthritis and some bowel disease.",
            "Leflunomide": "Disease-modifying medicine for rheumatoid arthritis.",
            "Etanercept": "Biologic injection for moderate-to-severe rheumatoid arthritis.",
            "Adalimumab": "Biologic injection for rheumatoid arthritis, psoriasis and related conditions.",
            "Dexamethasone": "Potent steroid for severe inflammation and allergic reactions.",
            "Prednisone": "Oral steroid for severe inflammation or allergic reactions.",
            "Prednisolone": "Oral steroid similar to prednisone, often used in children.",
            "Methylprednisolone": "Steroid used for acute, severe inflammatory flares.",
            "Hydrocortisone Cream": "Mild topical steroid for skin inflammation (often OTC at low strength).",
            "Betamethasone Cream": "Stronger topical steroid for stubborn skin inflammation.",
            "Triamcinolone Cream": "Mid-strength topical steroid for eczema/psoriasis patches.",
        },
    },
    "Vitamins & Supplements": {
        "rx": False,
        "items": {
            "Folic Acid": "Crucial for blood health and pregnancy; prevents neural tube defects.",
            "Ferrous Sulfate": "Iron supplement for anemia and low energy.",
            "Ferrous Fumarate": "Alternative iron supplement, sometimes gentler on the stomach.",
            "Iron Bisglycinate": "Gentler-absorbed iron supplement for sensitive stomachs.",
            "Multivitamin": "General daily supplement covering multiple nutrients.",
            "Vitamin C": "Antioxidant that supports immunity and skin health.",
            "Vitamin E": "Antioxidant that supports skin and cell health.",
            "Vitamin K2": "Helps direct calcium to bones rather than arteries.",
            "Vitamin A": "Supports vision and immune function (avoid excess in pregnancy).",
            "Zinc": "Supports immune system function and wound healing.",
            "Selenium": "Supports thyroid and antioxidant function.",
            "Omega-3 Fish Oil": "Supports heart and brain health.",
            "Probiotic (multi-strain)": "Supports gut flora balance and digestion.",
            "Vitamin B12 (Cyanocobalamin)": "Boosts energy and supports nerve health.",
            "Vitamin B12 (Methylcobalamin)": "Form of B12 that supports nerve repair.",
            "Vitamin B-Complex": "Group of B vitamins supporting energy and metabolism.",
            "Magnesium Oxide": "Common, less-absorbable magnesium supplement form.",
            "Magnesium Glycinate": "Better-absorbed magnesium, often used for sleep/relaxation.",
            "Coenzyme Q10": "Antioxidant supplement that supports heart and cellular energy.",
            "Biotin": "Supports hair, skin and nail health.",
            "Collagen Peptides": "Supplement marketed for skin and joint support.",
            "Ashwagandha": "Adaptogenic herb used for stress management.",
            "Turmeric / Curcumin": "Natural anti-inflammatory supplement.",
            "Ginger Extract": "Natural remedy that can ease nausea.",
            "Fish Oil (EPA/DHA)": "Concentrated omega-3 supplement for heart and joint health.",
            "Calcium + Vitamin D Combo": "Common combination supplement for bone health.",
            "Glucosamine + Chondroitin Combo": "Popular joint-support supplement combination.",
            "Prenatal Multivitamin": "Formulated for pregnancy; always confirm with an obstetrician.",
            "Electrolyte Powder (ORS-style)": "Replaces salts and fluids lost through sweat or illness.",
            "Melatonin Supplement": "Over-the-counter aid for occasional sleep difficulty.",
        },
    },
    "Skin (Dermatology)": {
        "rx": False,
        "items": {
            "Benzoyl Peroxide": "Kills acne-causing bacteria and unclogs pores.",
            "Salicylic Acid": "Exfoliates and clears pores for acne and warts.",
            "Adapalene": "Retinoid for deep acne prevention (prescription in many countries).",
            "Tretinoin": "Prescription retinoid for acne and skin renewal.",
            "Isotretinoin": "Oral retinoid for severe, resistant acne (closely monitored prescription).",
            "Clindamycin Gel": "Topical antibiotic gel for acne.",
            "Azelaic Acid": "Treats acne and reduces redness/pigmentation.",
            "Hydroquinone": "Lightens dark spots/hyperpigmentation (prescription in many countries).",
            "Calamine Lotion": "Soothes itchy bug bites or rashes.",
            "Permethrin Cream": "Treats scabies or lice infestations.",
            "Ketoconazole Shampoo": "Fights stubborn dandruff and scalp fungus.",
            "Selenium Sulfide Shampoo": "Anti-dandruff and anti-fungal scalp shampoo.",
            "Coal Tar Shampoo/Cream": "Used for psoriasis and stubborn dandruff.",
            "Calcipotriol Cream": "Vitamin D-derived cream for psoriasis plaques (prescription).",
            "Silver Sulfadiazine Cream": "Antimicrobial cream for burn wound care.",
            "Mupirocin Ointment": "Topical antibiotic for small infected skin areas.",
            "Minoxidil (Topical)": "Over-the-counter treatment that may help with hair thinning.",
            "Finasteride (Topical/Oral, low dose)": "Prescription option for male pattern hair loss.",
            "Ceramide Moisturizer": "Repairs and protects the skin's natural barrier.",
            "Urea Cream": "Intensive moisturizer for very dry, cracked skin.",
            "Petrolatum/Vaseline": "Basic skin-barrier protectant for dry or irritated skin.",
            "Antihistamine Cream": "Topical relief for mild itching (oral antihistamines are often preferred).",
            "Diphenhydramine Cream": "Topical antihistamine for itchy insect bites or rashes.",
        },
    },
    "Eyes, Ears & Dental": {
        "rx": False,
        "items": {
            "Sodium Hyaluronate Eye Drops": "Artificial tears that lubricate dry eyes.",
            "Carboxymethylcellulose Eye Drops": "Another common artificial-tears formulation.",
            "Chloramphenicol Eye Drops": "Antibiotic drops for bacterial eye infections (prescription).",
            "Ciprofloxacin Eye Drops": "Antibiotic drops for bacterial eye infections (prescription).",
            "Olopatadine Eye Drops": "Antihistamine eye drops for allergic conjunctivitis.",
            "Timolol Eye Drops": "Lowers eye pressure in glaucoma (prescription).",
            "Latanoprost Eye Drops": "Lowers eye pressure in glaucoma (prescription).",
            "Brimonidine Eye Drops": "Lowers eye pressure in glaucoma (prescription).",
            "Ofloxacin Ear Drops": "Antibiotic drops for outer or middle ear infections.",
            "Carbamide Peroxide Ear Drops": "Helps soften and remove excess earwax.",
            "Fluocinolone Ear Drops": "Steroid drops for ear canal inflammation (prescription).",
            "Chlorhexidine Mouthwash": "Antiseptic mouthwash for gum infections or after dental work.",
            "Povidone-Iodine Mouthwash/Gargle": "Antiseptic gargle for mouth or throat infections.",
            "Benzocaine Gel": "Numbs minor mouth or gum pain.",
            "Lidocaine Gel (Oral)": "Prescription-strength numbing gel for painful mouth sores.",
            "Fluoride Mouthwash": "Strengthens enamel and helps prevent cavities.",
            "Triamcinolone Oral Paste": "Treats painful mouth ulcers (prescription).",
        },
    },
    "Women's Health & Hormones": {
        "rx": True,
        "items": {
            "Combined Oral Contraceptive Pill": "Hormonal birth control; also used to regulate cycles (prescription).",
            "Progesterone-Only Pill": "Hormonal contraceptive option (prescription).",
            "Emergency Contraceptive Pill": "Used to prevent pregnancy after unprotected intercourse.",
            "Medroxyprogesterone": "Hormonal treatment for irregular periods or contraception.",
            "Clomiphene": "Used to stimulate ovulation in fertility treatment.",
            "Letrozole (Fertility Use)": "Also used off-label to stimulate ovulation.",
            "Mefenamic Acid (Period Pain)": "NSAID commonly used for menstrual cramps.",
            "Tranexamic Acid": "Reduces heavy menstrual bleeding.",
            "Folic Acid (Pregnancy)": "Recommended before and during early pregnancy.",
            "Iron + Folic Acid Combo": "Common antenatal supplement combination.",
            "Progesterone Supplements": "Used in certain pregnancy or fertility situations (prescription).",
            "Hormone Replacement Therapy (HRT)": "Estrogen (± progesterone) for menopausal symptoms (prescription).",
            "Clotrimazole Vaginal Cream": "Treats vaginal yeast infections.",
            "Metronidazole Vaginal Gel": "Treats bacterial vaginosis.",
            "Fluconazole (Vaginal Yeast Infection)": "Single-dose oral treatment for yeast infections.",
        },
    },
    "Urology & Men's Health": {
        "rx": True,
        "items": {
            "Tamsulosin": "Relaxes prostate/bladder muscles for urinary symptoms.",
            "Alfuzosin": "Alpha-blocker for enlarged-prostate urinary symptoms.",
            "Finasteride": "Shrinks enlarged prostate over time; also used for hair loss.",
            "Dutasteride": "Similar to finasteride for enlarged prostate.",
            "Sildenafil": "Treats erectile dysfunction.",
            "Tadalafil": "Longer-acting treatment for erectile dysfunction.",
            "Oxybutynin": "Controls overactive bladder symptoms.",
            "Tolterodine": "Reduces urinary urgency in overactive bladder.",
            "Solifenacin": "Once-daily medicine for overactive bladder.",
            "Mirabegron": "Alternative overactive-bladder medicine with a different mechanism.",
            "Phenazopyridine": "Short-term relief of pain/burning from a urinary infection.",
            "Desmopressin (Bedwetting)": "Reduces nighttime urine production in enuresis.",
        },
    },
    "Oncology & Autoimmune Support": {
        "rx": True,
        "items": {
            "Tamoxifen": "Hormone therapy used in breast cancer care.",
            "Anastrozole": "Aromatase inhibitor used in breast cancer maintenance.",
            "Letrozole (Oncology Use)": "Aromatase inhibitor used in breast cancer treatment.",
            "Methotrexate (Oncology Dose)": "Chemotherapy agent at higher doses (closely monitored).",
            "Cyclophosphamide": "Chemotherapy agent used across several cancer types.",
            "Cisplatin": "Chemotherapy agent used in solid-tumor cancers.",
            "Rituximab": "Biologic used in certain lymphomas and autoimmune conditions.",
            "Azathioprine": "Immunosuppressant used in autoimmune disease and transplant care.",
            "Mycophenolate": "Immunosuppressant used in autoimmune disease and transplant care.",
            "Tacrolimus": "Immunosuppressant used after organ transplant or for severe eczema (topical form).",
            "Cyclosporine": "Immunosuppressant used in autoimmune disease and transplant care.",
            "Ondansetron (Chemo Nausea)": "Commonly used to prevent chemotherapy-related nausea.",
        },
    },
    "Pediatric OTC Essentials": {
        "rx": False,
        "items": {
            "Paracetamol (Pediatric Syrup)": "Weight-based fever/pain reliever for children — always use the label's dosing chart.",
            "Ibuprofen (Pediatric Syrup)": "Weight-based fever/pain reliever for children over 6 months — check the label.",
            "Oral Rehydration Salts (Pediatric)": "Replaces fluids lost to diarrhea or vomiting in children.",
            "Zinc Sulfate Syrup": "Often given alongside ORS for childhood diarrhea (per pediatric guidance).",
            "Saline Nasal Drops": "Gentle way to clear a baby's blocked nose.",
            "Gripe Water": "Traditional remedy for infant colic; evidence is limited — ask your pediatrician.",
            "Pediatric Multivitamin Drops": "General supplement for growing children, per pediatrician guidance.",
            "Vitamin D Drops (Infant)": "Commonly recommended for breastfed infants — confirm dose with your pediatrician.",
            "Cetirizine (Pediatric Drops)": "Weight/age-based antihistamine for children's allergies.",
            "Calamine Lotion (Pediatric)": "Soothes childhood rashes, bites, and chickenpox itching.",
        },
    },
    "Cold, Flu & Combination OTC": {
        "rx": False,
        "items": {
            "Paracetamol + Phenylephrine": "Common combination tablet for cold symptoms plus fever.",
            "Paracetamol + Caffeine": "Pain reliever combination that may improve headache relief.",
            "Paracetamol + Chlorpheniramine": "Cold-and-allergy combination for a runny nose with fever.",
            "Ibuprofen + Pseudoephedrine": "Combination for sinus pressure with pain/fever.",
            "Paracetamol + Dextromethorphan + Phenylephrine": "All-in-one cold and cough daytime formula.",
            "Cough Syrup (Dextromethorphan + Guaifenesin)": "Common combination for a chesty cough with congestion.",
            "Night-time Cold & Flu Syrup": "Combination formula with a sedating antihistamine for nighttime relief.",
            "Throat Lozenges (Menthol/Benzocaine)": "Soothes throat irritation and mild pain.",
            "Vitamin C + Zinc Effervescent": "Common immune-support combination during colds.",
            "Steam Inhalant Capsules (Menthol/Eucalyptus)": "Inhaled vapor to ease nasal congestion.",
            "Multi-Symptom Cold Tablet": "Combines a decongestant, antihistamine, and pain reliever.",
            "Honey & Lemon Cough Syrup": "Soothing, mild OTC option often suitable for milder coughs.",
            "Saline Nasal Spray (Adult)": "Non-medicated spray that moistens and clears nasal passages.",
            "Oxymetazoline + Menthol Spray": "Fast-acting decongestant spray with a cooling sensation.",
        },
    },
    "First Aid & Wound Care": {
        "rx": False,
        "items": {
            "Povidone-Iodine Solution": "Antiseptic for cleaning cuts and scrapes.",
            "Chlorhexidine Solution": "Antiseptic used to clean skin or minor wounds.",
            "Hydrogen Peroxide": "Cleans minor cuts; should not be used on deep wounds.",
            "Antiseptic Wipes": "Convenient on-the-go wound cleaning.",
            "Mupirocin Ointment (Minor Cuts)": "Topical antibiotic for small infected cuts.",
            "Silver Sulfadiazine Cream": "Used for minor burn wound care.",
            "Burn Gel (Aloe-based)": "Soothing gel for minor burns and sunburn.",
            "Antihistamine + Hydrocortisone Cream": "Combination cream for itchy insect bites.",
            "Adhesive Bandages": "Basic wound covering for small cuts and blisters.",
            "Sterile Gauze & Tape": "Standard first-aid wound dressing supplies.",
            "Crepe/Compression Bandage": "Used for sprains and minor swelling support.",
            "Cold Pack (Instant)": "Reduces swelling and pain from sprains or bruises.",
            "Oral Rehydration Salts (First Aid Kit)": "Useful to keep on hand for sudden dehydration.",
            "Tetanus Toxoid Booster": "Vaccine booster given after certain wound injuries (clinic-administered).",
            "Eye Wash Solution": "Flushes dust or minor irritants from the eye.",
        },
    },
    "Travel, Motion Sickness & Smoking Cessation": {
        "rx": False,
        "items": {
            "Dimenhydrinate": "Common OTC option for motion sickness and nausea.",
            "Meclizine": "Used to prevent and treat motion sickness.",
            "Cinnarizine": "Used for motion sickness and vertigo in some countries.",
            "Scopolamine Patch": "Prescription patch for motion sickness on long trips.",
            "Promethazine": "Prescription antihistamine also used for severe nausea/motion sickness.",
            "Ginger Tablets": "Natural option some people use for travel-related nausea.",
            "Loperamide (Travel Pack)": "Often carried for traveler's diarrhea; use short-term only.",
            "Oral Rehydration Salts (Travel Pack)": "Useful for dehydration during travel-related illness.",
            "Nicotine Patch": "Helps reduce cravings during smoking cessation.",
            "Nicotine Gum": "On-demand craving relief during smoking cessation.",
            "Nicotine Lozenge": "Discreet option for nicotine replacement therapy.",
            "Varenicline": "Prescription medicine that reduces nicotine cravings and withdrawal.",
            "Bupropion (Smoking Cessation)": "Prescription medicine also used to support quitting smoking.",
            "Orlistat": "Reduces fat absorption as part of a medically supervised weight-loss plan.",
            "Phentermine": "Prescription appetite suppressant for short-term weight management.",
        },
    },
}

# Total number of individually listed medicines across every category (used in the UI so
# the count shown always matches what's actually in the database below).
TOTAL_MEDICINE_COUNT = sum(len(info["items"]) for info in MEDICINE_CATEGORIES.values())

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


def compute_age(dob: date, as_of: date) -> int:
    years = as_of.year - dob.year - ((as_of.month, as_of.day) < (dob.month, dob.day))
    return max(years, 0)


def validate_mobile(number: str):
    """Return (is_valid, cleaned_digits). Accepts an optional leading country code.
    Empty input is treated as valid-but-absent (mobile number is optional)."""
    digits = re.sub(r"[^\d]", "", number or "")
    if not digits:
        return True, ""
    # Accept 10-digit local numbers, or longer numbers that include a country code.
    if 10 <= len(digits) <= 13:
        return True, digits
    return False, digits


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
    """Build a simple, clean PDF report. Returns None (never raises) if fpdf2 is
    unavailable or generation fails for any reason, so the app can fall back to a
    plain-text download instead of crashing."""
    if not HAS_FPDF:
        return None
    try:
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(13, 148, 136)
        pdf.cell(0, 12, _pdf_safe(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(13, 148, 136)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(6)
        pdf.set_text_color(30, 41, 59)
        pdf.set_font("Helvetica", "", 11)
        for line in lines:
            safe_line = _pdf_safe(line) or " "
            if safe_line.startswith("## "):
                pdf.ln(3)
                pdf.set_font("Helvetica", "B", 13)
                pdf.set_text_color(13, 148, 136)
                pdf.multi_cell(0, 8, safe_line.replace("## ", ""), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("Helvetica", "", 11)
                pdf.set_text_color(30, 41, 59)
            else:
                pdf.multi_cell(0, 7, safe_line, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(120, 120, 120)
        pdf.multi_cell(0, 6, "Generated by Clinical Tool. This report is for general information only and "
                             "is not a medical diagnosis. Always consult a licensed healthcare professional.",
                       new_x="LMARGIN", new_y="NEXT")
        output = pdf.output()
        return bytes(output)
    except Exception:
        return None


def generate_bmi_report_pdf(patient: dict, measurements: dict, advice_list: list) -> bytes:
    """A polished, clinic-style BMI report: header banner, a patient-details table,
    a measurements/results table, and a recommendations section. Returns None (never
    raises) on failure so the UI can fall back to a plain-text download."""
    if not HAS_FPDF:
        return None
    try:
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=18)
        pdf.add_page()

        # --- Header banner ---
        pdf.set_fill_color(13, 148, 136)
        pdf.rect(0, 0, 210, 28, style="F")
        pdf.set_xy(10, 7)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 8, _pdf_safe("CLINICAL TOOL"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(10)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, _pdf_safe("BMI & Health Assessment Report"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(14)

        pdf.set_text_color(30, 41, 59)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 6, _pdf_safe(f"Report generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
                                  f"    |    Report ID: {patient.get('report_id', '-')}"),
                 new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        # --- Patient details table ---
        pdf.set_text_color(13, 148, 136)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, _pdf_safe("Patient Details"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(30, 41, 59)
        pdf.set_draw_color(203, 213, 225)
        pdf.set_fill_color(236, 253, 250)

        patient_rows = [
            ("Full Name", patient.get("name", "-")),
            ("Age / Date of Birth", patient.get("age_dob", "-")),
            ("Mobile Number", patient.get("mobile", "Not provided")),
            ("Measurement Date", patient.get("measurement_date", "-")),
        ]
        with pdf.table(col_widths=(60, 120), text_align=("LEFT", "LEFT"),
                        borders_layout="HORIZONTAL_LINES", line_height=7) as table:
            for label, value in patient_rows:
                row = table.row()
                row.cell(_pdf_safe(label))
                row.cell(_pdf_safe(str(value)))
        pdf.ln(4)

        # --- Measurements / results table ---
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(13, 148, 136)
        pdf.cell(0, 8, _pdf_safe("Measurements & Results"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(30, 41, 59)

        result_rows = [
            ("Height", measurements.get("height", "-")),
            ("Weight", measurements.get("weight", "-")),
            ("Body Mass Index (BMI)", measurements.get("bmi", "-")),
            ("BMI Category", measurements.get("category", "-")),
            ("Healthy Weight Range (for height)", measurements.get("healthy_range", "-")),
            ("Body / Activity Type", measurements.get("body_type", "-")),
            ("Noted Health Conditions", measurements.get("conditions", "None reported")),
        ]
        with pdf.table(col_widths=(70, 110), text_align=("LEFT", "LEFT"),
                        borders_layout="HORIZONTAL_LINES", line_height=7) as table:
            for label, value in result_rows:
                row = table.row()
                row.cell(_pdf_safe(label))
                row.cell(_pdf_safe(str(value)))
        pdf.ln(5)

        # --- Recommendations ---
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(13, 148, 136)
        pdf.cell(0, 8, _pdf_safe("Recommendations"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_text_color(30, 41, 59)
        for point in advice_list:
            pdf.multi_cell(0, 7, _pdf_safe(f"-  {point}"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

        # --- Footer / disclaimer ---
        pdf.set_draw_color(203, 213, 225)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)
        pdf.set_font("Helvetica", "I", 8.5)
        pdf.set_text_color(120, 120, 120)
        pdf.multi_cell(
            0, 5.5,
            _pdf_safe(
                "This report is a general screening summary generated by Clinical Tool. BMI does not "
                "account for muscle mass, body composition, age, or ethnicity, and is not a medical "
                "diagnosis. Please consult a qualified healthcare professional for personalized advice. "
                "Developed by Md Dilshad Amir."
            ),
            new_x="LMARGIN", new_y="NEXT",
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


FOLLOW_UP_AVOID = ["avoid", "what should i not", "stay away", "shouldn't i eat", "should i not eat"]
FOLLOW_UP_MEDICINE = ["medicine", "tablet", "otc", "what should i take", "what can i take"]
FOLLOW_UP_URGENCY = ["serious", "urgent", "worried", "is this bad", "should i see a doctor", "dangerous"]
FOLLOW_UP_MORE = ["more", "else", "tell me more", "go on", "continue", "what else"]
AFFIRMATIONS = ["yes", "yeah", "yep", "sure", "ok", "okay", "please"]


def _new_chat_context() -> dict:
    return {"name": None, "awaiting_name": True, "last_symptom": None, "last_medicine": None}


def generate_bot_reply(user_text: str, ctx: dict) -> str:
    """ctx is st.session_state.chat_context — mutated in place so the assistant remembers
    the person's name and what was last discussed across turns, instead of answering each
    message in total isolation."""
    raw = user_text.strip()
    text = raw.lower()

    # 0) First-contact onboarding — ask for a name once, use it afterwards.
    if ctx.get("awaiting_name"):
        ctx["awaiting_name"] = False
        # If their very first message already looks like a real question/symptom rather
        # than a name, skip the name step instead of misreading it as one.
        looks_like_name = bool(re.fullmatch(r"[A-Za-z][A-Za-z .'-]{1,30}", raw)) and len(raw.split()) <= 4
        if looks_like_name and not _contains_any(text, ["hi", "hello", "hey", "fever", "pain", "doctor"]):
            ctx["name"] = raw.split()[0].capitalize()
            return (f"Nice to meet you, {ctx['name']}! 😊 I'm your Clinical Tool assistant. Tell me a "
                     "symptom you're feeling, ask about a medicine, or ask which specialist to see.")
        # Otherwise, answer their actual message below, but still ask their name once.
        ctx["_pending_name_ask"] = True

    name = ctx.get("name")
    greet = f"{name}, " if name else ""

    # 1) Self-harm / crisis check — always takes priority, regardless of anything else.
    if _contains_any(text, SELF_HARM_KEYWORDS):
        resources = "\n".join(f"- **{k}**: {v}" for k, v in CRISIS_RESOURCES.items())
        return (
            f"{greet}I'm really glad you told me this, and I want you to get support right now, not just "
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
    if _contains_any(text, ["hello", "hi", "hey", "good morning", "good evening"]) and len(text.split()) <= 4:
        base = (f"Hey {name}! 👋" if name else "Hi there! 👋 I'm your Clinical Tool assistant.")
        return base + (" What's going on — a symptom, a medicine question, or finding a doctor?"
                        if name else " Tell me a symptom you're feeling, ask about a medicine, or "
                        "ask which specialist to see.")
    if _contains_any(text, ["thank", "thanks"]):
        return f"You're welcome{', ' + name if name else ''}! Take care of yourself — and see a doctor if anything feels serious. 💚"
    if _contains_any(text, ["who are you", "what are you", "what can you do"]):
        return ("I'm a small, free assistant built right into Clinical Tool — I run locally in this app "
                "(no outside AI service, no cost) and I only know what's in this app's own Symptom "
                "Checker and Medicine Database. I can discuss a symptom, look up a medicine, point you to "
                "a specialist, or send you to the BMI calculator.")

    # 4) BMI intent
    if _contains_any(text, ["bmi", "my weight", "am i overweight", "body mass index"]):
        return (f"{greet}I can't calculate that right in chat — head over to **⚖️ BMI Calculator** in the "
                "sidebar. It'll work out your BMI, show your healthy weight range, track your trend over "
                "time, and generate a professional PDF report.")

    # 5) Doctor-finding intent
    if _contains_any(text, ["doctor", "specialist", "which doctor", "who should i see", "clinic", "hospital"]):
        hint = f" For what you mentioned before ({ctx['last_symptom']}), " if ctx.get("last_symptom") else " "
        return (f"I can help point you to the right kind of specialist.{hint}open **🔍 Find a Doctor** in "
                "the sidebar, choose your concern and city, and I'll suggest a specialist plus nearby "
                "search links.")

    # 6) Follow-up questions that refer back to the last symptom discussed
    if ctx.get("last_symptom") and not match_symptom(text) and not match_medicine(text):
        data = SYMPTOM_DIAGNOSTICS[ctx["last_symptom"]]
        if _contains_any(text, FOLLOW_UP_AVOID):
            return f"For **{ctx['last_symptom']}**, it's best to avoid: {data['avoid']}"
        if _contains_any(text, FOLLOW_UP_MEDICINE):
            return f"For **{ctx['last_symptom']}**, commonly used OTC options: {data['medicine']}"
        if _contains_any(text, FOLLOW_UP_URGENCY):
            return f"⚠️ For **{ctx['last_symptom']}**, seek care urgently if: {data['urgency']}"
        if _contains_any(text, FOLLOW_UP_MORE) or (text in AFFIRMATIONS):
            return (f"Here's the fuller picture for **{ctx['last_symptom']}**:\n\n"
                    f"- Self-care: {data['remedy']}\n- Avoid: {data['avoid']}\n"
                    f"- ⚠️ Seek care if: {data['urgency']}")

    # 7) Medicine lookup
    med_match = match_medicine(text)
    if med_match:
        mname, desc, cat, rx = med_match
        ctx["last_medicine"] = mname
        rx_note = ("⚠️ This is typically a **prescription-only** medicine — please don't take it without "
                   "a doctor's advice.") if rx else ("ℹ️ Often available over the counter, but still check "
                   "the label and ask a pharmacist if you're unsure.")
        return f"**{mname}** ({cat})\n\n{desc}\n\n{rx_note}"

    # 8) Symptom lookup (possibly several mentioned at once)
    found = []
    for symptom in SYMPTOM_DIAGNOSTICS:
        if symptom.lower() in text:
            found.append(symptom)
    if not found:
        single = match_symptom(text)
        if single:
            found.append(single)

    if found:
        ctx["last_symptom"] = found[0]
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
                   "\n\nAsk me to \"tell me more\", what to avoid, or whether it's serious — or open "
                   "**🩺 Symptom Checker** for the full guidance card.")
        prefix = f"{greet}got it.\n\n" if greet else ""
        return prefix + "\n\n".join(replies) + closing

    # 9) Fallback
    ask_name = ("\n\nBy the way, what should I call you?" if ctx.get("_pending_name_ask") else "")
    ctx["_pending_name_ask"] = False
    return (
        "I didn't quite catch that. I can help with:\n"
        "- A symptom you're feeling (e.g. \"I have a fever and headache\")\n"
        "- A medicine name (e.g. \"what is paracetamol for\")\n"
        "- Finding the right specialist\n"
        "- Pointing you to the BMI calculator\n\n"
        "Try rephrasing, or use the sidebar to go straight to a specific tool." + ask_name
    )


# ======================================================================================
# 5. SESSION STATE
# ======================================================================================
if "bmi_history" not in st.session_state:
    st.session_state.bmi_history = []  # list of {"date": str, "weight": float, "bmi": float}
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant",
         "content": "Hi! 👋 I'm your Clinical Tool assistant. Ask me about a symptom, a medicine, or "
                     "which specialist to see — and what should I call you?",
         "time": datetime.now().strftime("%I:%M %p")}
    ]
if "chat_context" not in st.session_state:
    st.session_state.chat_context = _new_chat_context()

PAGES = ["Home", "AI Assistant", "Find a Doctor", "Medicine Database", "BMI Calculator", "Health Guidance", "Symptom Checker", "About"]
PAGE_ICONS = ["house", "chat-dots", "search", "capsule", "clipboard2-pulse", "heart-pulse", "activity", "info-circle"]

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
        ("💬", "AI Assistant", "Chat about a symptom, medicine, or specialist — free, built-in, instant."),
        ("🔍", "Find a Doctor", "Match your concern to the right specialist, instantly."),
        ("💊", "Medicine Database", "Look up common medicines, grouped by category."),
        ("⚖️", "BMI Calculator", "Track your BMI over time with a downloadable PDF report."),
        ("🥗", "Health Guidance", "Practical daily habits for chronic conditions."),
        ("🩺", "Symptom Checker", "Understand symptoms and know when to seek care."),
    ]
    cols = st.columns(3)
    cols = cols + st.columns(3) if len(tiles) > 3 else cols
    for col, (emoji, label, desc) in zip(cols, tiles):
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
# 8B. PAGE: AI ASSISTANT (local, rule-based chatbot — no external API, no running cost)
# ======================================================================================

def _chat_md_to_html(text: str) -> str:
    """Tiny markdown-ish renderer for chat bubbles: **bold**, line breaks, and "- " bullets."""
    escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    lines = escaped.split("\n")
    html_lines = [f"&nbsp;&nbsp;• {l[2:]}" if l.startswith("- ") else l for l in lines]
    return "<br>".join(html_lines)


def _render_chat_bubble(msg: dict) -> str:
    is_user = msg["role"] == "user"
    row_cls = "out" if is_user else "in"
    bubble_cls = "out-b" if is_user else "in-b"
    body = _chat_md_to_html(msg["content"])
    ticks = " <span class='wa-tick'>✓✓</span>" if is_user else ""
    meta = f"<div class='wa-meta'>{msg.get('time', '')}{ticks}</div>"
    return (f"<div class='wa-row {row_cls}'><div class='wa-bubble {bubble_cls}'>"
            f"{body}{meta}</div></div>")


def page_chatbot():
    st.markdown("## 💬 AI Health Assistant")
    st.caption("A free, built-in assistant — it runs entirely inside this app "
               "(no external AI service, no API cost) and answers only from the data in "
               "this app's Symptom Checker and Medicine Database.")
    show_emergency_banner()

    ctx = st.session_state.chat_context
    header_name = ctx.get("name") or "Clinical Assistant"

    # --- WhatsApp-style header + message screen ---
    bubbles_html = "".join(_render_chat_bubble(m) for m in st.session_state.chat_messages)
    st.markdown(
        f"""
        <div class="wa-wrap">
            <div class="wa-header">
                <div class="wa-avatar">🩺</div>
                <div>
                    <div class="wa-title">Clinical Assistant</div>
                    <div class="wa-status"><span class="wa-dot-online"></span>
                        {'Chatting with ' + header_name if ctx.get('name') else 'Online'}</div>
                </div>
            </div>
            <div class="wa-screen" id="wa-screen">
                <div class="wa-day"><span>Today</span></div>
                {bubbles_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- Quick-reply chips (real, functional shortcuts — not decorative) ---
    st.caption("Quick questions")
    q1, q2, q3, q4 = st.columns(4)
    quick_prompt = None
    if q1.button("🤒 I have a fever", use_container_width=True):
        quick_prompt = "I have a fever"
    if q2.button("💊 Ask a medicine", use_container_width=True):
        quick_prompt = "what is paracetamol for"
    if q3.button("👨‍⚕️ Find a doctor", use_container_width=True):
        quick_prompt = "which doctor should I see"
    if q4.button("⚖️ About BMI", use_container_width=True):
        quick_prompt = "how is my bmi"

    typed_prompt = st.chat_input("Message Clinical Assistant…")
    prompt = quick_prompt or typed_prompt

    if prompt:
        now = datetime.now().strftime("%I:%M %p")
        st.session_state.chat_messages.append({"role": "user", "content": prompt, "time": now})
        reply = generate_bot_reply(prompt, ctx)
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": reply, "time": datetime.now().strftime("%I:%M %p")}
        )
        st.rerun()

    if st.button("🗑️ Clear conversation"):
        st.session_state.chat_messages = [st.session_state.chat_messages[0]]
        st.session_state.chat_context = _new_chat_context()
        st.rerun()

    show_footer_disclaimer()


# ======================================================================================
# 9. PAGE: MEDICINE DATABASE
# ======================================================================================

def page_medicine_db():
    st.markdown("## 💊 Pharmaceutical Reference")
    m1, m2 = st.columns(2)
    m1.metric("Medicines in database", f"{TOTAL_MEDICINE_COUNT}+")
    m2.metric("Categories", len(MEDICINE_CATEGORIES))
    st.markdown(
        "<div class='emergency-banner' style='border-left-color:#6366f1; background:linear-gradient(90deg, rgba(99,102,241,0.18), rgba(99,102,241,0.03));'>"
        "ℹ️ This is a general information reference, <b>not</b> a recommendation to use any medicine. "
        "Many entries require a doctor's prescription. Always confirm dosage and suitability with a "
        "pharmacist or doctor, especially for children, pregnant or breastfeeding people, the elderly, "
        "or anyone on other medications.</div>",
        unsafe_allow_html=True,
    )

    all_names = {}
    for cat, info in MEDICINE_CATEGORIES.items():
        for name, desc in info["items"].items():
            all_names[name] = (desc, cat, info["rx"])

    search_med = st.text_input("🔎 Search for a medicine", placeholder="Start typing a name…")

    if search_med:
        matches = [m for m in all_names if search_med.lower() in m.lower()]
        if matches:
            st.caption(f"Found {len(matches)} match(es).")
            for name in matches:
                desc, cat, rx = all_names[name]
                badge = "<span class='badge badge-rx'>Rx ONLY</span>" if rx else "<span class='badge badge-green'>Often OTC</span>"
                st.markdown(
                    f"<div class='card'><h4 style='margin:0 0 6px;'>{name} {badge}</h4>"
                    f"<p>{desc}</p><p style='color:#94a3b8; font-size:0.8rem; margin:0;'>Category: {cat}</p></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.warning(f"No matches found among the {TOTAL_MEDICINE_COUNT}+ medicines in this database.")
            st.link_button(
                f"Search the web for '{search_med}'",
                f"https://www.google.com/search?q={urllib.parse.quote(search_med + ' uses dosage')}",
            )
    else:
        st.info(f"💡 Browse {TOTAL_MEDICINE_COUNT}+ medicines by category below, or type above to search instantly.")
        tabs = st.tabs(list(MEDICINE_CATEGORIES.keys()))
        for tab, (cat, info) in zip(tabs, MEDICINE_CATEGORIES.items()):
            with tab:
                badge = "<span class='badge badge-rx'>Mostly Rx</span>" if info["rx"] else "<span class='badge badge-green'>Mostly OTC</span>"
                st.markdown(f"{badge}", unsafe_allow_html=True)
                for name, desc in info["items"].items():
                    with st.expander(name):
                        st.write(desc)
    show_footer_disclaimer()


# ======================================================================================
# 10. PAGE: BMI CALCULATOR
# ======================================================================================

def page_bmi():
    st.markdown("## ⚖️ BMI & Health Assessment")
    st.caption("Fill in your details for a professional, clinic-style report you can save or share. "
               "Fields marked **\\*** are required.")

    with st.form("bmi_form", clear_on_submit=False):
        st.markdown("#### 🧾 Patient Details")
        c1, c2 = st.columns(2)
        with c1:
            user_name = st.text_input("Full Name *", placeholder="e.g. Md Dilshad Amir")
            dob = st.date_input(
                "Date of Birth (optional)", value=None,
                min_value=date(1900, 1, 1), max_value=date.today(),
            )
        with c2:
            mobile = st.text_input("Mobile Number (optional)", placeholder="e.g. 98765 43210")
            last_weighing_date = st.date_input("Measurement / Weighing Date", value=date.today(), max_value=date.today())

        st.markdown("#### 📏 Measurements")
        c3, c4 = st.columns(2)
        with c3:
            weight = st.number_input("Weight (kg) *", min_value=1.0, max_value=400.0, value=70.0, step=0.1)
            height_cm = st.number_input("Height (cm) *", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
        with c4:
            body_type = st.selectbox("Body / Activity Type", ["Average", "Athletic / Gym-goer", "Slim / Ectomorph"])
            health_conditions = st.multiselect(
                "Known Health Conditions (optional)",
                ["Diabetes", "High BP", "Low BP", "Heart-related issues", "Obesity"],
            )

        submitted = st.form_submit_button("✨ Calculate & Generate Report", type="primary", use_container_width=True)

    if submitted:
        # --- Validation ---
        errors = []
        if not user_name or not user_name.strip():
            errors.append("Full Name is required.")
        mobile_ok, mobile_digits = validate_mobile(mobile)
        if not mobile_ok:
            errors.append("Mobile number looks invalid — please enter 10 digits (with an optional country code).")
        if dob is not None and dob > last_weighing_date:
            errors.append("Date of Birth can't be after the measurement date.")

        if errors:
            for e in errors:
                st.error(f"⚠️ {e}")
            show_footer_disclaimer()
            return

        user_name = user_name.strip()
        bmi = weight / ((height_cm / 100) ** 2)
        status, advice_list = bmi_category(bmi)
        lo_kg, hi_kg = ideal_weight_range_kg(height_cm)

        if "Diabetes" in health_conditions:
            advice_list = ["⚠️ Diabetes noted: monitor your glucose regularly and coordinate changes with your doctor."] + advice_list
        if "High BP" in health_conditions:
            advice_list = ["⚠️ High BP noted: keep sodium intake low and monitor your blood pressure."] + advice_list

        st.session_state.bmi_history.append({
            "date": last_weighing_date.isoformat(),
            "weight": weight,
            "bmi": round(bmi, 2),
        })

        st.success(f"✅ Report generated for **{user_name}**.")

        m1, m2, m3 = st.columns(3)
        m1.metric("BMI", f"{bmi:.1f}")
        m2.metric("Category", status)
        m3.metric("Healthy weight range", f"{lo_kg}–{hi_kg} kg")

        render_bmi_gauge(bmi)

        st.markdown("#### Recommendations")
        for point in advice_list:
            st.markdown(f"✅ {point}")

        if len(st.session_state.bmi_history) > 1:
            st.markdown("#### Your BMI Trend")
            chart_data = {h["date"]: h["bmi"] for h in st.session_state.bmi_history}
            st.line_chart(chart_data)

        # --- Build the professional PDF report ---
        if dob is not None:
            age = compute_age(dob, last_weighing_date)
            age_dob_str = f"{age} yrs (DOB: {dob.isoformat()})"
        else:
            age_dob_str = "Not provided"

        report_id = f"CT-{last_weighing_date.strftime('%Y%m%d')}-{re.sub(r'[^A-Z]', '', user_name.upper())[:4] or 'PT'}"

        patient = {
            "name": user_name,
            "age_dob": age_dob_str,
            "mobile": mobile_digits if mobile_digits else "Not provided",
            "measurement_date": last_weighing_date.isoformat(),
            "report_id": report_id,
        }
        measurements = {
            "height": f"{height_cm:.1f} cm",
            "weight": f"{weight:.1f} kg",
            "bmi": f"{bmi:.2f}",
            "category": status,
            "healthy_range": f"{lo_kg}–{hi_kg} kg",
            "body_type": body_type,
            "conditions": ", ".join(health_conditions) if health_conditions else "None reported",
        }

        with st.spinner("Generating your professional PDF report…"):
            pdf_bytes = generate_bmi_report_pdf(patient, measurements, advice_list)

        if pdf_bytes:
            st.download_button(
                "📥 Download Professional PDF Report",
                data=pdf_bytes,
                file_name=f"bmi_report_{user_name.replace(' ', '_')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            report_lines = [
                f"Name: {user_name}", f"Age/DOB: {age_dob_str}", f"Mobile: {patient['mobile']}",
                f"Measurement date: {last_weighing_date.isoformat()}",
                f"Height: {height_cm} cm | Weight: {weight} kg",
                f"BMI: {bmi:.2f} ({status})",
                f"Healthy weight range: {lo_kg}-{hi_kg} kg",
                f"Body/activity type: {body_type}",
                f"Noted conditions: {measurements['conditions']}",
                "## Recommendations",
            ] + [f"- {a}" for a in advice_list]
            st.download_button(
                "📥 Download Report (text)",
                data="\n".join(report_lines),
                file_name=f"bmi_report_{user_name.replace(' ', '_')}.txt",
                mime="text/plain",
            )
            st.caption("PDF generation isn't available right now — install `fpdf2` (see requirements.txt).")

    if st.session_state.bmi_history:
        with st.expander(f"📊 Measurement history ({len(st.session_state.bmi_history)})"):
            st.table(st.session_state.bmi_history)
            if st.button("Clear history"):
                st.session_state.bmi_history = []
                st.rerun()

    st.caption("BMI is a general screening measure and does not account for muscle mass, body composition, "
               "age, or ethnicity. It is not diagnostic on its own.")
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
    "AI Assistant": page_chatbot,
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
        <p>© 2026 Clinical Tool — built by Md Dilshad Amir using Claude.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
