import streamlit as st
from streamlit_mic_recorder import mic_recorder
from gtts import gTTS
import io
import re
from data_utils import get_weather, get_market_prices
from farming_logic import execute_agentic_workflow

# 1. SECURE KEY RETRIEVAL
try:
    api_keys = {
        "gemini": st.secrets["GEMINI_API_KEY"],
        "weather": st.secrets["WEATHER_API_KEY"],
        "groq": st.secrets["GROQ_API_KEY"]
    }
except Exception:
    st.error("Secrets not found! Check .streamlit/secrets.toml")
    st.stop()

# --- UI STYLING ---
st.set_page_config(page_title="Kisan-Mitra | Agentic AI", page_icon="🌱", layout="centered")
st.markdown("<style>.stButton>button { width: 100%; border-radius: 10px; background-color: #2e7d32; color: white; }</style>", unsafe_allow_html=True)

st.title("🌱 Kisan-Mitra: Agentic Farming AI")
st.caption("Powered by LangGraph, Chroma/Vector RAG, Groq Whisper & Gemini Multimodal")

# --- SIDEBAR (Live Dashboard) ---
with st.sidebar:
    st.header("📍 Live Farm Cockpit")
    city = st.text_input("District / City", value="Lucknow")
    
    w_info = get_weather(city, api_keys["weather"])
    m_info = get_market_prices(city)

    st.metric("Ambient Temp", f"{w_info['temp']}°C", delta=w_info['desc'])
    st.subheader("📊 Dynamic Mandi Rates")
    for crop, price in m_info.items():
        st.write(f"**{crop}**: ₹{price}/q")

# --- MAIN INTERFACE ---
tab1, tab2 = st.tabs(["🎙️ VOICE CONSULTATION (Whisper-v3)", "📸 CROP PATHOLOGY (Gemini Vision)"])

with tab1:
    audio = mic_recorder(start_prompt="Speak Query 🎙️", stop_prompt="Stop & Route ⏹️", key='recorder')

with tab2:
    img_file = st.camera_input("Scan Infected Leaf")

with st.expander("🔄 Knowledge Graph: Multilevel Crop Matrix"):
    st.write("Stratification: Layer 1: Coconut | Layer 2: Banana | Layer 3: Turmeric | Layer 4: Legumes")

# --- EXECUTION PIPELINE ---
if audio or img_file:
    with st.spinner("AI State Machine is processing..."):
        audio_bits = audio['bytes'] if audio else None
        
        response_text, transcribed_text = execute_agentic_workflow(
            api_keys, audio_bits, img_file, w_info, m_info
        )
        
        if transcribed_text and transcribed_text != "फसल रोग पहचान":
            st.info(f"👂 Extracted Intent: {transcribed_text}")
        
        st.subheader("Consultant's Diagnosis & Strategy:")
        st.success(response_text)
        
        # Audio Synthesis
        try:
            clean_voice_text = re.sub(r'[*#_•]', '', response_text).strip()
            lang = 'hi' if any('\u0900' <= c <= '\u097F' for c in clean_voice_text) else 'en'
            
            if clean_voice_text:
                tts = gTTS(text=clean_voice_text, lang=lang)
                speech_fp = io.BytesIO()
                tts.write_to_fp(speech_fp)
                st.audio(speech_fp, format='audio/mp3', autoplay=True)
        except Exception as e:
            st.warning(f"Audio output error: {e}")