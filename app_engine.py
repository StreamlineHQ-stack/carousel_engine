import os
import json
import time
import random
import requests
import streamlit as st

# --- DIAGNOSTIC API CONFIGURATION ---
API_KEY = ""

try:
    if hasattr(st, "secrets"):
        if "GEMINI_API_KEY" in st.secrets:
            API_KEY = st.secrets["GEMINI_API_KEY"]
        elif "GOOGLE_API_KEY" in st.secrets:
            API_KEY = st.secrets["GOOGLE_API_KEY"]
except Exception as e:
    st.error(f"Secret reading error: {e}")

if not API_KEY:
    API_KEY = os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY", ""))

def get_fallback_deck(input_text, slide_count, mode):
    deck = []
    categories = ["HOOK", "PROBLEM", "AGITATION", "SYSTEM", "PROOF", "CTA"]
    clean_headline = input_text.strip()
    for i in range(1, slide_count + 1):
        cat = categories[(i - 1) % len(categories)]
        deck.append({
            "category": cat,
            "title": f"Strategic Pillar #{i}" if i > 1 else "The Core Dilemma",
            "content": f"Detailed execution phase {i} addressing {clean_headline}."
        })
    return json.dumps(deck)

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot"):
    if not API_KEY:
        st.error("🚨 CRITICAL: Streamlit Secrets did not provide a valid API_KEY! Check your Streamlit Cloud Settings -> Secrets formatting.")
        return get_fallback_deck(input_text, slide_count, mode)

    model_candidates = ["gemini-2.5-flash", "gemini-1.5-flash"]
    
    system_instruction = f"Turn this topic into exactly {slide_count} slides. Return ONLY a valid JSON array of objects with keys: category, title, content."
    prompt = f"{system_instruction}\n\nUser Input:\n{input_text}"
    
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY}

    for model_name in model_candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={API_KEY}"
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=20)
            if response.status_code == 200:
                res_json = response.json()
                raw_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = raw_text.strip().replace("```json", "").replace("```", "")
                return json.dumps(json.loads(cleaned))
            else:
                st.warning(f"Model {model_name} returned status code {response.status_code}: {response.text}")
        except Exception as e:
            st.warning(f"Model {model_name} connection error: {e}")

    return get_fallback_deck(input_text, slide_count, mode)