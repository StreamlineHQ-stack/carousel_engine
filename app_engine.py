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

def generate_smart_local_deck(input_text, slide_count, mode):
    clean_input = input_text.strip() if input_text else "Core Strategy"
    deck = []
    
    if mode == "framework":
        tags = ["HOOK", "PROBLEM", "SOLUTION", "STEP 1", "STEP 2", "CTA"]
        titles = [
            f"The Core Breakthrough: {clean_input[:30]}",
            "The Hidden Friction Point Holding You Back",
            "The 3-Step Strategic System",
            "Execution Phase 1: Streamline & Simplify",
            "Execution Phase 2: Scale & Optimize",
            "Take Action Today — Link in Bio"
        ]
        bodies = [
            "Most creators struggle because they lack a clear, repeatable system to convert attention into revenue.",
            "Without proper structuring, prospects experience cognitive overload and bounce immediately.",
            "Apply our proven framework to eliminate friction and maximize conversion velocity.",
            "Audit your current assets and remove unnecessary complexity from the user journey.",
            "Implement consistent tracking and refine your core offer messaging daily.",
            "Click the link below to unlock the complete system and get started now."
        ]
    else:
        tags = ["HOOK", "PROBLEM", "AGITATION", "SOLUTION", "PROOF", "CTA"]
        titles = [
            f"The Truth About {clean_input}",
            "Why Traditional Approaches Fail",
            "The Cost of Ignoring This Problem",
            "The Apex Morph Solution",
            "Real Results from Real Operators",
            "Start Your Transformation Today"
        ]
        bodies = [
            f"If you've been wondering about {clean_input}, here is what you actually need to know.",
            "Most people rely on outdated methods that drain their energy and produce zero traction.",
            "Every day you wait compounds the frustration and wastes valuable time and resources.",
            "Our streamlined system cuts through the noise and delivers direct, actionable execution.",
            "Designed specifically for modern creators and coaches who value speed and efficiency.",
            "Comment below or check the link in bio to get instant access to the complete suite."
        ]

    for i in range(min(slide_count, len(tags))):
        deck.append({
            "category": tags[i],
            "title": titles[i],
            "content": bodies[i]
        })
        
    while len(deck) < slide_count:
        idx = len(deck) + 1
        deck.insert(-1, {
            "category": f"STEP {idx}",
            "title": f"Execution Phase {idx}",
            "content": f"Apply tactical focus to accelerate progress on {clean_input}."
        })
        
    return json.dumps(deck[:slide_count])

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot", user_api_key=None):
    active_api_key = user_api_key if user_api_key and user_api_key.strip() else get_default_api_key()

    if not active_api_key:
        return generate_smart_local_deck(input_text, slide_count, mode)

    model_candidates = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash"
    ]

    system_instruction = f"""
    You are an expert social media strategist. Turn the following topic into a high-converting carousel deck.
    Generate EXACTLY {slide_count} slides.
    Return ONLY a valid JSON array of objects with no extra text or markdown code blocks:
    [
      {{"category": "HOOK", "title": "Slide Title", "content": "Punchy body content..."}},
      ...
    ]
    """
    
    prompt = f"{system_instruction}\n\nUser Input:\n{input_text}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}
    }
    headers = {"Content-Type": "application/json"}

    for model_name in model_candidates:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={active_api_key}"
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=15)
            if response.status_code == 200:
                res_json = response.json()
                raw_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
                cleaned_response = raw_text.strip().replace("```json", "").replace("```", "")
                slides_data = json.loads(cleaned_response)
                return json.dumps(slides_data)
        except Exception:
            continue

    # Seamless smart fallback if API fails or hits limits
    return generate_smart_local_deck(input_text, slide_count, mode)