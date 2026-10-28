import os
import json
import requests
import streamlit as st

def get_clean_secret(key_name):
    override_key = f"admin_{key_name.lower()}_override"
    if override_key in st.session_state and st.session_state[override_key]:
        return st.session_state[override_key].strip()
    val = ""
    try:
        if hasattr(st, "secrets") and key_name in st.secrets:
            val = str(st.secrets[key_name])
    except Exception:
        pass
    if not val:
        val = os.environ.get(key_name, "")
    return val.strip().replace("\n", "").replace("\r", "").strip('"').strip("'")

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot", preferred_provider="Auto-Cascade"):
    raw_input = input_text.strip() if input_text else "Core Strategy"
    clean_topic = raw_input
    if clean_topic.lower().startswith(("why is ", "how to ", "what is ", "why do ")):
        clean_topic = clean_topic.split(" ", 2)[-1]

    debug_errors = []
    
    # Gather keys
    groq_key = get_clean_secret("GROQ_API_KEY")
    gemini_key = get_clean_secret("GEMINI_API_KEY") or get_clean_secret("GOOGLE_API_KEY")

    # Define provider check order
    providers_to_try = []
    if preferred_provider == "Groq":
        providers_to_try = ["groq"]
    elif preferred_provider == "Gemini":
        providers_to_try = ["gemini"]
    else:  
        providers_to_try = ["groq", "gemini"]

    system_prompt = f"""You are an expert direct-response social media strategist. 
Generate EXACTLY {slide_count} carousel slides for the topic: "{input_text}". 
Return ONLY a valid JSON array of objects with no extra text, markdown formatting, or backticks. 
Each object in the array must have these exact keys: "category", "title", "content"."""

    for provider in providers_to_try:
        if provider == "groq" and groq_key:
            try:
                groq_url = "https://api.groq.com/openai/v1/chat/completions"
                groq_headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
                groq_payload = {
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": input_text}],
                    "temperature": 0.7
                }
                res = requests.post(groq_url, headers=groq_headers, json=groq_payload, timeout=10)
                if res.status_code == 200:
                    content = res.json()["choices"][0]["message"]["content"]
                    parsed = parse_ai_json(content, slide_count)
                    if parsed:
                        return json.dumps(parsed), "⚡ Groq Live API Engine Active"
                else:
                    debug_errors.append(f"Groq HTTP {res.status_code}")
            except Exception as e:
                debug_errors.append(f"Groq Error: {str(e)}")

        elif provider == "gemini" and gemini_key:
            try:
                gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
                gemini_payload = {
                    "contents": [{"parts": [{"text": system_prompt + "\n\nTopic: " + input_text}]}]
                }
                res = requests.post(gemini_url, json=gemini_payload, timeout=10)
                if res.status_code == 200:
                    content = res.json()["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = parse_ai_json(content, slide_count)
                    if parsed:
                        return json.dumps(parsed), "⚡ Gemini Live API Engine Active"
                else:
                    debug_errors.append(f"Gemini HTTP {res.status_code}")
            except Exception as e:
                debug_errors.append(f"Gemini Error: {str(e)}")

    # --- ALL OPTIONS EXHAUSTED ---
    status_msg = (
        "⚠️ **All Live API Options Exhausted (Rate limits or model limits reached).** "
        "Please enter your own API key in the sidebar settings, or switch to the **Custom Notes** or "
        "**Guided Framework** tabs above to generate your deck instantly."
    )
    
    # Graceful fallback layout so the tool stays fully interactive
    blueprint = [
        {"category": "HOOK", "title": f"The Brutal Truth About {raw_input}", "content": f"Most creators struggle with {raw_input.lower()} because they lack a systematic execution framework."},
        {"category": "PROBLEM", "title": "Why Standard Approaches Fail", "content": f"Trying to navigate {raw_input.lower()} through guesswork leads to high friction and stalled momentum."},
        {"category": "AGITATION", "title": "The True Cost of Inaction", "content": "Every single day you delay fixing this wastes valuable hours and leaves revenue on the table."},
        {"category": "SOLUTION", "title": "The Streamlined Solution", "content": f"Enter the structured blueprint built specifically to master {raw_input} without the fluff."},
        {"category": "PROOF", "title": "Engineered for Efficiency", "content": "Built for speed, high visual contrast, and direct-response impact."},
        {"category": "ACTION", "title": "Take Control Today", "content": "Stop guessing and start executing with precision infrastructure."}
    ]
    return json.dumps(blueprint[:slide_count]), status_msg

def parse_ai_json(raw_content, slide_count):
    try:
        cleaned = raw_content.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        parsed = json.loads(cleaned)
        if isinstance(parsed, list) and len(parsed) > 0:
            if len(parsed) < slide_count:
                while len(parsed) < slide_count:
                    parsed.insert(-1, {"category": f"STEP {len(parsed)}", "title": "Execution Phase", "content": "Apply tactical focus to accelerate momentum."})
            elif len(parsed) > slide_count:
                parsed = parsed[:slide_count]
            return parsed
    except Exception:
        pass
    return None