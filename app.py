import streamlit as st
import os
from groq import Groq

# Initialize Groq client
client = Groq(api_key=st.secrets.get("GROQ_API_KEY", os.environ.get('GROQ_API_KEY')))

def detect_language(text):
    # Check if text contains Tamil characters (Unicode range 0x0B80 to 0x0BFF)
    if any(0x0B80 <= ord(c) <= 0x0BFF for c in text):
        return 'ta'
    else:
        return 'en'

def detect_condition(text, lang):
    text_lower = text.lower()
    if lang == 'ta':
        keywords = {
            'heat stress': ['சுருங்குதல்'],
            'drought stress': ['வறண்டு'],
            'nitrogen deficiency': ['மஞ்சள்'],
            'fungal infection': ['புள்ளிகள்'],
            'pest attack': ['துளைகள்', 'பூச்சி']
        }
    else:
        keywords = {
            'heat stress': ['curl', 'curling'],
            'drought stress': ['dry', 'no water'],
            'nitrogen deficiency': ['yellow'],
            'fungal infection': ['spots'],
            'pest attack': ['holes', 'insects']
        }
    for cond, words in keywords.items():
        if any(word in text_lower for word in words):
            return cond
    return None

def get_advice(crop, condition, lang):
    if not condition:
        if lang == 'ta':
            return "நிலை கண்டறியப்படவில்லை. சிக்கலை தெளிவாக விவரிக்கவும்."
        else:
            return "Condition not detected. Please describe the problem clearly."
    
    language_name = 'Tamil' if lang == 'ta' else 'English'
    prompt = f"""
    For the crop {crop}, the detected condition is {condition}.
    
    Provide a clear, simple, actionable advice in {language_name}.
    
    Format exactly as:
    
    🔍 Condition: {condition}
    
    📢 Advice:
    
    1. What is happening
    2. How serious it is
    3. What to do immediately
    
    Keep it farmer-friendly, no technical terms, natural language.
    """
    
    response = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Streamlit UI
st.set_page_config(page_title="AI Crop Health Advisor", page_icon="🌾", layout="centered")

# Custom CSS for green/white theme
st.markdown("""
    <style>
    .main {
        background-color: #f0f8f0;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        font-size: 18px;
        padding: 10px 20px;
        border: none;
        border-radius: 5px;
    }
    .stTextArea>textarea {
        font-size: 16px;
    }
    .stSelectbox>div>div>input {
        font-size: 16px;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🌾 AI Crop Health Advisor")

crop = st.selectbox("Select Crop", ["Rice", "Maize", "Tomato"], help="Choose the crop you are having issues with")

problem = st.text_area("Describe the problem (in Tamil or English)", height=100, help="Describe what you see on the crop, e.g., 'leaves are curling' or 'இலைகள் சுருங்குகின்றன'")

if st.button("Get Advice"):
    if not problem.strip():
        st.error("Please describe the problem.")
    else:
        lang = detect_language(problem)
        condition = detect_condition(problem, lang)
        advice = get_advice(crop, condition, lang)
        st.markdown("--- RESULT ---")
        st.markdown(advice)