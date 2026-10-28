import os
import json
import requests
import streamlit as st

def get_clean_secret(key_name):
    if "admin_groq_override" in st.session_state and st.session_state["admin_groq_override"]:
        return st.session_state["admin_groq_override"].strip()
    val = ""
    try:
        if hasattr(st, "secrets") and key_name in st.secrets:
            val = str(st.secrets[key_name])
    except Exception:
        pass
    if not val:
        val = os.environ.get(key_name, "")
    return val.strip().replace("\n", "").replace("\r", "").strip('"').strip("'")

def generate_carousel_deck(input_text, slide_count=6, mode="autopilot"):
    raw_input = input_text.strip() if input_text else "Core Strategy"
    clean_topic = raw_input
    if clean_topic.lower().startswith(("why is ", "how to ", "what is ", "why do ")):
        clean_topic = clean_topic.split(" ", 2)[-1]

    debug_error = ""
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
            "model": "llama3-70b-8192",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": input_text}
            ],
            "temperature": 0.7
        }
        
        try:
            g_response = requests.post(groq_url, headers=groq_headers, json=groq_payload, timeout=12)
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
            else:
                debug_error = f"Groq HTTP {g_response.status_code}: {g_response.text[:120]}"
        except Exception as e:
            debug_error = f"Groq Exception: {str(e)}"
    else:
        debug_error = "No Groq API Key found in Secrets or Override."

    # Fallback to Stochastic Matrix Engine if Groq fails
    blueprint = [
        {"category": "HOOK", "title": f"The Brutal Truth About {raw_input}", "content": f"Most creators struggle with {raw_input.lower()} because they lack a systematic, friction-free execution framework."},
        {"category": "PROBLEM", "title": "Why Standard Approaches Fail", "content": f"Trying to navigate {raw_input.lower()} through sheer guesswork leads to high friction, constant burnout, and stalled momentum."},
        {"category": "AGITATION", "title": "The True Cost of Inaction", "content": "Every single day you delay fixing this wastes valuable hours, drains your energy, and leaves high-value opportunities on the table."},
        {"category": "SOLUTION", "title": "The Streamlined Solution", "content": f"Enter the streamlined blueprint: a zero-friction system built specifically to master {clean_topic} without the fluff."},
        {"category": "PROOF", "title": "Engineered for Efficiency", "content": "Built for speed, high visual contrast, and direct-response impact that commands attention in a crowded feed."},
        {"category": "ACTION", "title": "Take Control Today", "content": "Stop guessing, stop spinning your wheels, and start executing with precision infrastructure."}
    ]
    
    status_msg = f"⚠️ Fallback Active — Reason: {debug_error}"
    return json.dumps(blueprint[:slide_count]), status_msg