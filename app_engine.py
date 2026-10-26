import os
import json
import time
import random
import requests
import streamlit as st

# --- SECURE CLOUD & DESKTOP API CONFIGURATION ---
API_KEY = ""

try:
    if hasattr(st, "secrets"):
        if "GEMINI_API_KEY" in st.secrets:
            API_KEY = st.secrets["GEMINI_API_KEY"]
        elif "GOOGLE_API_KEY" in st.secrets:
            API_KEY = st.secrets["GOOGLE_API_KEY"]
except Exception:
    pass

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
        st.warning("⚠️ Warning: No API Key found. Please add your Gemini API key to Streamlit Secrets.")
        return get_fallback_deck(input_text, slide_count, mode)

    # Updated to use the active model endpoint recommended by Google's API
    model_candidates = [
        "gemini-3.8-flash",
        "gemini-3.5-flash"
    ]

    if mode == "autopilot":
        system_instruction = f"""
        You are an expert social media strategist. Turn the following headline/topic into a high-converting carousel deck.
        Generate EXACTLY {slide_count} slides.
        
        Return ONLY a valid JSON array of objects with no extra text or markdown code blocks:
        [
          {{"category": "HOOK", "title": "Slide Title", "content": "Punchy body content..."}},
          ...
        ]
        """
    elif mode == "framework":
        system_instruction = f"""
        You are a precision content editor. Transform the structured framework notes into a high-impact direct-response carousel deck.
        Generate EXACTLY {slide_count} slides following this mandatory logical flow: 
        Slide 1: Hook, Slide 2: Problem, Slide 3: Solution, Intermediate Slides: Sequenced Execution Steps, Final Slide: Call to Action (CTA).
        
        Return ONLY a valid JSON array of objects with no extra text or markdown code blocks:
        [
          {{"category": "HOOK", "title": "Slide Title", "content": "Punchy body content..."}},
          ...
        ]
        """
    else:
        system_instruction = f"""
        You are a content editor. Take the raw coaching notes and format them directly into a cohesive slide sequence.
        Generate EXACTLY {slide_count} slides.
        
        Return ONLY a valid JSON array of objects with no extra text or markdown code blocks:
        [
          {{"category": "INSIGHT", "title": "Slide Title", "content": "Formatted body content..."}},
          ...
        ]
        """
    
    prompt = f"{system_instruction}\n\nUser Input:\n{input_text}"
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    }

    for model_name in model_candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={API_KEY}"
        max_retries = 2
        
        for attempt in range(max_retries):
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=20)
                
                if response.status_code == 401:
                    st.error("🔑 Authentication Error (401): Please verify your Gemini API key in Streamlit Secrets.")
                    return get_fallback_deck(input_text, slide_count, mode)
                
                if response.status_code != 200:
                    raise Exception(f"API status code {response.status_code}")
                    
                res_json = response.json()
                raw_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
                
                cleaned_response = raw_text.strip().replace("```json", "").replace("```", "")
                slides_data = json.loads(cleaned_response)
                
                if mode == "framework" and isinstance(slides_data, list) and len(slides_data) > 0:
                    extracted_cta = ""
                    for line in input_text.split('\n'):
                        if "Call to Action:" in line:
                            extracted_cta = line.split("Call to Action:")[-1].strip()
                    
                    while len(slides_data) < slide_count:
                        slides_data.insert(-1, {
                            "category": f"STEP {len(slides_data)}",
                            "title": f"Implementation Phase",
                            "content": "Execute protocol steps consistently for maximum momentum."
                        })
                    if len(slides_data) > slide_count:
                        slides_data = slides_data[:slide_count]
                    
                    if extracted_cta:
                        slides_data[-1] = {
                            "category": "CTA",
                            "title": "Next Steps",
                            "content": extracted_cta
                        }
                
                return json.dumps(slides_data)
                
            except Exception as e:
                print(f"Model {model_name} attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(1 + random.uniform(0.2, 0.8))
                    continue
                break

    st.info("ℹ️ AI servers are experiencing high traffic. Generated via instant local fallback engine.")
    return get_fallback_deck(input_text, slide_count, mode)