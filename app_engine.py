import os
import json
import requests
import streamlit as st

def get_gemini_api_key():
    try:
        if hasattr(st, "secrets"):
            if "GEMINI_API_KEY" in st.secrets:
                return st.secrets["GEMINI_API_KEY"]
            elif "GOOGLE_API_KEY" in st.secrets:
                return st.secrets["GOOGLE_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", os.environ.get("GOOGLE_API_KEY", ""))

def get_groq_api_key():
    try:
        if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "")

def generate_smart_local_fallback(input_text, slide_count):
    clean_input = input_text.strip() if input_text else "Core Strategy"
    deck = [
        {"category": "HOOK", "title": f"The Hard Truth About {clean_input}", "content": f"Most creators struggle with {clean_input} because they lack a systematic execution framework."},
        {"category": "PROBLEM", "title": "Why Standard Approaches Fail", "content": "Relying on guesswork and disjointed advice leads to high friction and zero momentum."},
        {"category": "AGITATION", "title": "The True Cost of Inaction", "content": "Every day you delay optimizing this process wastes valuable time, energy, and resources."},
        {"category": "SOLUTION", "title": "The Proven Solution", "content": "A streamlined, zero-friction blueprint designed specifically to cut through the noise and deliver results."},
        {"category": "STEP 1", "title": "Phase One: Streamline & Simplify", "content": "Isolate your primary bottlenecks and strip away unnecessary complexity from your daily workflow."},
        {"category": "STEP 2", "title": "Phase Two: Deploy & Scale", "content": "Implement structured protocols consistently to turn strategy into tangible outcomes."},
        {"category": "PROOF", "title": "Engineered for Efficiency", "content": "Built for speed, clarity, and direct-response impact without the fluff."},
        {"category": "ACTION", "title": "Take Control Today", "content": "Stop guessing and start executing with a repeatable system."},
        {"category": "SYSTEM", "title": "The Complete Blueprint", "content": "Scale your operations seamlessly using battle-tested templates and steps."},
        {"category": "CTA", "title": "Secure Your Access Now", "content": "Comment below or check the link in bio to unlock the complete toolkit."}
    ]
    
    selected_deck = []
    for i in range(slide_count):
        if i == 0:
            selected_deck.append(deck[0])
        elif i == slide_count - 1:
            selected_deck.append(deck[-1])
        else:
            idx = ((i - 1) % (len(deck) - 2)) + 1
            item = deck[idx].copy()
            item["category"] = f"STEP {i}"
            selected_deck.append(item)
            
    return json.dumps(selected_deck[:slide_count])

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot"):
    errors_log = []

    # 1. Try Gemini First
    gemini_key = get_gemini_api_key()
    if gemini_key:
        model_candidates = ["gemini-1.5-flash", "gemini-2.0-flash-exp"]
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
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_key.strip()}"
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=12)
                if response.status_code == 200:
                    res_json = response.json()
                    raw_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
                    cleaned = raw_text.strip().replace("```json", "").replace("```", "")
                    parsed = json.loads(cleaned)
                    if isinstance(parsed, list):
                        if len(parsed) < slide_count:
                            while len(parsed) < slide_count:
                                parsed.insert(-1, {"category": f"STEP {len(parsed)}", "title": "Execution Phase", "content": "Apply tactical focus to accelerate momentum."})
                        elif len(parsed) > slide_count:
                            parsed = parsed[:slide_count]
                        return json.dumps(parsed), "✨ Gemini AI Engine Active"
                else:
                    errors_log.append(f"Gemini {model_name} HTTP {response.status_code}: {response.text[:80]}")
            except Exception as e:
                errors_log.append(f"Gemini {model_name} Exception: {str(e)}")

    # 2. Try Groq Second
    groq_key = get_groq_api_key()
    if groq_key:
        groq_url = "https://api.groq.com/openai/v1/chat/completions"
        groq_headers = {
            "Authorization": f"Bearer {groq_key.strip()}",
            "Content-Type": "application/json"
        }
        
        system_prompt = f"""You are an expert direct-response social media strategist. 
Generate EXACTLY {slide_count} carousel slides for the given topic. 
You MUST return ONLY a valid JSON array of objects with no extra text, markdown formatting, or backticks. 
Each object in the array must have these exact keys: "category", "title", "content".
Example format:
[
  {{"category": "HOOK", "title": "Example Title", "content": "Example body text..."}}
]"""

        groq_payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input_text}
            ],
            "temperature": 0.7
        }
        
        try:
            g_response = requests.post(groq_url, headers=groq_headers, json=groq_payload, timeout=15)
            if g_response.status_code == 200:
                g_json = g_response.json()
                g_content = g_json["choices"][0]["message"]["content"]
                
                cleaned_g = g_content.strip()
                if cleaned_g.startswith("```json"):
                    cleaned_g = cleaned_g[7:]
                if cleaned_g.startswith("```"):
                    cleaned_g = cleaned_g[3:]
                if cleaned_g.endswith("```"):
                    cleaned_g = cleaned_g[:-3]
                cleaned_g = cleaned_g.strip()
                
                parsed_g = json.loads(cleaned_g)
                if isinstance(parsed_g, list) and len(parsed_g) > 0:
                    if len(parsed_g) < slide_count:
                        while len(parsed_g) < slide_count:
                            parsed_g.insert(-1, {"category": f"STEP {len(parsed_g)}", "title": "Execution Phase", "content": "Apply tactical focus to accelerate momentum."})
                    elif len(parsed_g) > slide_count:
                        parsed_g = parsed_g[:slide_count]
                    return json.dumps(parsed_g), "⚡ Groq Lightning Backup Active"
            else:
                errors_log.append(f"Groq HTTP {g_response.status_code}: {g_response.text[:80]}")
        except Exception as e:
            errors_log.append(f"Groq Exception: {str(e)}")

    # If all fail, return fallback along with the exact error log so we can see it
    error_summary = " | ".join(errors_log) if errors_log else "No API keys detected or keys invalid"
    return generate_smart_local_fallback(input_text, slide_count), f"⚠️ Fallback Active. Reason: {error_summary}"