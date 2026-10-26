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
    
    # Define a rich sequential pool of direct-response content blocks
    flow_blueprint = [
        {"tag": "HOOK", "title": f"The Hard Truth About {clean_input}", "content": f"Most creators fail with {clean_input} because they lack a systematic execution framework."},
        {"tag": "PROBLEM", "title": "Why Standard Approaches Fail", "content": "Relying on guesswork and disjointed advice leads to high friction and zero conversion momentum."},
        {"tag": "AGITATION", "title": "The True Cost of Inaction", "content": "Every day you delay optimizing this process wastes valuable time, energy, and prospective revenue."},
        {"tag": "SOLUTION", "title": "The Apex Morph System", "content": "A streamlined, zero-friction blueprint designed specifically to cut through the noise and deliver results."},
        {"tag": "STEP 1", "title": "Phase One: Audit & Simplify", "content": "Isolate your primary bottlenecks and strip away unnecessary complexity from your workflow."},
        {"tag": "STEP 2", "title": "Phase Two: Deploy & Scale", "content": "Implement structured protocols consistently to turn cold traffic into high-value clients."},
        {"tag": "PROOF", "title": "Built for Modern Operators", "content": "Engineered for speed, high contrast, and direct-response efficiency without the fluff."},
        {"tag": "ACTION", "title": "Take Control Today", "content": "Stop guessing and start executing with precision infrastructure."},
        {"tag": "SYSTEM", "title": "The Complete Framework", "content": "Scale your operations seamlessly using battle-tested templates and automated engines."},
        {"tag": "CTA", "title": "Secure Your Access Now", "content": "Comment below or check the link in bio to unlock the complete execution toolkit."}
    ]

    # Dynamically build slides matching the user's requested slide count
    for i in range(slide_count):
        if i == 0:
            deck.append(flow_blueprint[0]) # Hook
        elif i == slide_count - 1:
            deck.append(flow_blueprint[-1]) # CTA
        else:
            # Map intermediate slots cleanly from the blueprint pool
            blueprint_idx = (i % (len(flow_blueprint) - 2)) + 1
            slide_item = flow_blueprint[blueprint_idx].copy()
            slide_item["tag"] = f"STEP {i}" if blueprint_idx > 3 else slide_item["tag"]
            deck.append(slide_item)
            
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
    Generate EXACTLY {slide_count} slides following a strict logical flow: Hook, Problem, Agitation, Solution, Execution Steps, and a strong CTA.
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
                
                # Ensure the returned data strictly matches requested slide count
                if isinstance(slides_data, list):
                    if len(slides_data) < slide_count:
                        while len(slides_data) < slide_count:
                            slides_data.insert(-1, {
                                "category": f"STEP {len(slides_data)}",
                                "title": "Execution Phase",
                                "content": "Apply tactical focus to accelerate momentum."
                            })
                    elif len(slides_data) > slide_count:
                        slides_data = slides_data[:slide_count]
                    return json.dumps(slides_data)
        except Exception:
            continue

    # Seamless smart fallback matching exact slide count and narrative flow
    return generate_smart_local_deck(input_text, slide_count, mode)