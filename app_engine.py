import os
import json
import requests
import streamlit as st

def get_clean_secret(key_name):
    """Safely retrieves and sanitizes secrets by stripping invisible newlines and spaces."""
    val = ""
    try:
        if hasattr(st, "secrets") and key_name in st.secrets:
            val = str(st.secrets[key_name])
    except Exception:
        pass
    
    if not val:
        val = os.environ.get(key_name, "")
        
    return val.strip().replace("\n", "").replace("\r", "").strip('"').strip("'")

def generate_smart_algorithmic_deck(input_text, slide_count):
    """
    Bulletproof algorithmic fallback that dynamically weaves the user's 
    exact topic/keywords into a high-converting direct-response framework.
    Guaranteed 100% uptime with zero dependency on external network status.
    """
    clean_topic = input_text.strip() if input_text else "Core Strategy"
    
    blueprint = [
        {"category": "HOOK", "title": f"The Hard Truth About {clean_topic}", "content": f"Most creators struggle with {clean_topic} because they lack a systematic, friction-free execution framework."},
        {"category": "PROBLEM", "title": "Why Standard Approaches Fail", "content": f"Relying on guesswork and disjointed advice for {clean_topic} leads to high friction, burnout, and zero momentum."},
        {"category": "AGITATION", "title": "The True Cost of Inaction", "content": f"Every day you delay optimizing your approach to {clean_topic} wastes valuable time, energy, and prospective revenue."},
        {"category": "SOLUTION", "title": "The Proven Solution", "content": f"A streamlined, zero-friction blueprint designed specifically to cut through the noise around {clean_topic} and deliver predictable results."},
        {"category": "STEP 1", "title": "Phase One: Streamline & Simplify", "content": "Isolate your primary operational bottlenecks and strip away unnecessary complexity from your daily workflow."},
        {"category": "STEP 2", "title": "Phase Two: Deploy & Scale", "content": "Implement structured protocols consistently to turn strategy into tangible, high-value outcomes."},
        {"category": "PROOF", "title": "Engineered for Efficiency", "content": "Built for speed, high contrast, and direct-response impact without any unnecessary fluff."},
        {"category": "ACTION", "title": "Take Control Today", "content": "Stop guessing and start executing with a repeatable, battle-tested system."},
        {"category": "SYSTEM", "title": "The Complete Blueprint", "content": "Scale your operations seamlessly using pre-built templates and automated workflows."},
        {"category": "CTA", "title": "Secure Your Access Now", "content": "Comment below or check the link in bio to unlock the complete execution toolkit."}
    ]

    selected_deck = []
    for i in range(slide_count):
        if i == 0:
            selected_deck.append(blueprint[0])
        elif i == slide_count - 1:
            selected_deck.append(blueprint[-1])
        else:
            idx = ((i - 1) % (len(blueprint) - 2)) + 1
            item = blueprint[idx].copy()
            item["category"] = f"STEP {i}"
            selected_deck.append(item)
            
    return json.dumps(selected_deck[:slide_count])

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot"):
    # 1. Try Groq First (Fastest, cleanest open endpoint)
    groq_key = get_clean_secret("GROQ_API_KEY")
    if groq_key:
        groq_url = "https://api.groq.com/openai/v1/chat/completions"
        groq_headers = {
            "Authorization": f"Bearer {groq_key}",
            "Content-Type": "application/json"
        }
        
        system_prompt = f"""You are an expert direct-response social media strategist. 
Generate EXACTLY {slide_count} carousel slides for the topic: "{input_text}". 
Return ONLY a valid JSON array of objects with no extra text, markdown formatting, or backticks. 
Each object in the array must have these exact keys: "category", "title", "content"."""

        groq_payload = {
            "model": "llama-3.1-8b-instant",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input_text}
            ],
            "temperature": 0.7
        }
        
        try:
            g_response = requests.post(groq_url, headers=groq_headers, json=groq_payload, timeout=10)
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
                    return json.dumps(parsed_g), "⚡ Groq Lightning Engine Active"
        except Exception:
            pass

    # 2. Try Gemini Second (Sanitized key prevents connection adapter crashes)
    gemini_key = get_clean_secret("GEMINI_API_KEY") or get_clean_secret("GOOGLE_API_KEY")
    if gemini_key:
        url = f"[https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=](https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=){gemini_key}"
        system_instruction = f"""Turn this topic into a high-converting carousel deck of EXACTLY {slide_count} slides: {input_text}.
Return ONLY a valid JSON array of objects with keys "category", "title", "content":
[
  {{"category": "HOOK", "title": "Title", "content": "Body"}}
]"""
        payload = {
            "contents": [{"parts": [{"text": system_instruction}]}],
            "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}
        }
        headers = {"Content-Type": "application/json"}

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                res_json = response.json()
                raw_text = res_json["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = raw_text.strip().replace("```json", "").replace("```", "")
                parsed = json.loads(cleaned)
                if isinstance(parsed, list) and len(parsed) > 0:
                    if len(parsed) < slide_count:
                        while len(parsed) < slide_count:
                            parsed.insert(-1, {"category": f"STEP {len(parsed)}", "title": "Execution Phase", "content": "Apply tactical focus to accelerate momentum."})
                    elif len(parsed) > slide_count:
                        parsed = parsed[:slide_count]
                    return json.dumps(parsed), "✨ Gemini AI Engine Active"
        except Exception:
            pass

    # 3. Bulletproof Algorithmic Fallback (Never crashes, instantly custom-tailored)
    return generate_smart_algorithmic_deck(input_text, slide_count), "🚀 Smart Algorithmic Engine Active (100% Uptime Guarantee)"