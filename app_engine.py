import os
import json
import time
import random
import requests
import streamlit as st

# --- SECURE CLOUD & DESKTOP API CONFIGURATION ---
def get_default_api_key():
    key = ""
    try:
        if hasattr(st, "secrets"):
            if "GEMINI_API_KEY" in st.secrets:
                key = st.secrets["GEMINI_API_KEY"]
            elif "GOOGLE_API_KEY" in st.secrets:
                key = st.secrets["GOOGLE_API_KEY"]
    except Exception:
        pass

    if not key:
        key = os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY", ""))
    return key

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot", user_api_key=None):
    active_api_key = user_api_key if user_api_key and user_api_key.strip() else get_default_api_key()

    if not active_api_key:
        st.warning("⚠️ Warning: No API Key found. Please add your Gemini API key or enter a custom key in the sidebar.")
        raise Exception("Missing API Key")

    # Corrected model candidate names for the v1beta API
    model_candidates = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash"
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
    
    # Correct REST payload structure for Gemini v1beta API
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.7,
            "responseMimeType": "application/json"
        }
    }
    headers = {
        "Content-Type": "application/json"
    }

    for model_name in model_candidates:
        # Pass API key as a query parameter (standard Google AI Studio REST format)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={active_api_key}"
        max_retries = 2
        
        for attempt in range(max_retries):
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=25)
                
                if response.status_code == 401:
                    st.error("🔑 Authentication Error (401): Please verify your Gemini API key.")
                    raise Exception("Unauthorized API Key")
                
                if response.status_code != 200:
                    raise Exception(f"API status code {response.status_code}: {response.text}")
                    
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
                if attempt < max_retries - 1:
                    time.sleep(1 + random.uniform(0.2, 0.8))
                    continue
                break

    raise Exception("Gemini model connection failure or rate limit reached.")