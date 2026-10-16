import streamlit as st
import json
from app_engine import generate_carousel_deck

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Minimalist Carousel Engine",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- TEMPLATE LIBRARY DATA (EXPANDED) ---
FRAMEWORK_LIBRARY = {
    "Pillar 1: The Diagnostic / Audit": {
        "Template 1: The Silent Conversion Killer": {
            "hook": "73% of prospects leave your offer page without buying. Here is why.",
            "problem": "Friction points and vague copy force users to think too hard.",
            "solution": "Audit your top-of-fold message, CTA clarity, and page speed.",
            "cta": "Comment 'AUDIT' to grab the full landing page checklist."
        },
        "Template 2: The Leaky Bucket": {
            "hook": "Why driving more traffic won't fix your revenue problem.",
            "problem": "High ad spend on a low-converting funnel just burns capital.",
            "solution": "Fix lead retention and follow-up sequences before scaling ads.",
            "cta": "Comment 'RETAIN' for the funnel retention blueprint."
        },
        "Template 3: The DM Drop-off Audit": {
            "hook": "The exact message where 80% of your DM sales conversations die.",
            "problem": "Pitching your offer before diagnosing the prospect's actual core bottleneck.",
            "solution": "Shift from pitching to asking targeted diagnostic questions.",
            "cta": "Comment 'DM' to get our 4-part DM closing script."
        },
        "Template 4: The Pricing Mistake": {
            "hook": "Why undercharging is actually scaring away your ideal high-ticket clients.",
            "problem": "Low prices trigger low perceived value and signal amateur execution.",
            "solution": "Repackage outcomes instead of selling hourly effort.",
            "cta": "Comment 'PRICING' to grab the high-ticket pricing roadmap."
        },
        "Template 5: The Content Fatigue Trap": {
            "hook": "Posting 3x a day and still making zero sales? Read this.",
            "problem": "Creation without strategic direct-response intent leads to audience burnout.",
            "solution": "Focus on 1 clear offer with problem-agnostic educational carousels.",
            "cta": "Comment 'FOCUS' to download our core content framework."
        }
    },
    "Pillar 2: The Step-by-Step Playbook": {
        "Template 11: 4-Step Cold Outreach System": {
            "hook": "How to book 5 qualified sales calls a week without spending $1 on ads.",
            "problem": "Generic copy-paste spam messages get ignored or blocked.",
            "solution": "Target identification -> Audit message -> Value drop -> Soft CTA.",
            "cta": "Comment 'OUTREACH' to download the cold message templates."
        },
        "Template 12: High-Converting Headline Formula": {
            "hook": "The 3-part headline structure that doubled our landing page conversion rate.",
            "problem": "Weak headlines fail to grab attention in under 3 seconds.",
            "solution": "Use End Goal + Timeframe + Objection Handling structure.",
            "cta": "Comment 'HEADLINE' to get the headline generator cheat sheet."
        },
        "Template 13: 15-Minute Carousel Creation": {
            "hook": "How to draft, design, and schedule a week of content in under an hour.",
            "problem": "Overthinking design and copy wastes hours every single week.",
            "solution": "Topic selection -> AI outline generation -> Template styling -> Batch export.",
            "cta": "Comment 'SYSTEM' to grab our 15-minute creation checklist."
        }
    },
    "Pillar 3: The Paradigm Shift": {
        "Template 21: Anti-Hustle Content Strategy": {
            "hook": "Stop posting 3x a day. Here is why high-ticket clients don't care about volume.",
            "problem": "Publishing noisy low-effort content dilutes your professional authority.",
            "solution": "Focus on 1 clear offer with high-depth direct-response carousels.",
            "cta": "Comment 'QUALITY' to get our high-ticket positioning guide."
        },
        "Template 22: The Free Value Myth": {
            "hook": "Giving away all your secret tactical steps for free isn't losing you sales.",
            "problem": "Holding back knowledge makes your free content feel weak and generic.",
            "solution": "Give away the information for free; sell the implementation and accountability.",
            "cta": "Comment 'PLAYBOOK' to grab our implementation roadmap."
        }
    },
    "Pillar 4: Case Study & Proof": {
        "Template 31: The 0-to-Hero Overhaul": {
            "hook": "How we redesigned a $1k/mo landing page into a $12k/mo conversion machine.",
            "problem": "The original page suffered from weak messaging and buried testimonials.",
            "solution": "Restructured top-of-fold, sharpened headline, and added visual proof.",
            "cta": "Comment 'CASESTUDY' to read the full breakdown."
        }
    },
    "Pillar 5: Tool & Stack Breakdown": {
        "Template 41: Minimalist Creator Stack": {
            "hook": "The exact 4 tools I use to run a 6-figure solo business for under $100/month.",
            "problem": "Bloated $500/mo software stacks create unnecessary technical complexity.",
            "solution": "Streamline into 1 landing page builder, 1 checkout processor, 1 CRM, and 1 AI engine.",
            "cta": "Comment 'STACK' for the minimalist tech stack links."
        }
    }
}

# --- INITIALIZE SESSION STATE ---
if "deck_json" not in st.session_state:
    st.session_state["deck_json"] = None
if "current_slide" not in st.session_state:
    st.session_state["current_slide"] = 0

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.title("🎨 Carousel Styling")
    
    # Psychology-driven theme dictionary with strategic explanations
    theme_options = {
        "High-Contrast Canary": "⚡ High-Contrast Canary (Black & Yellow) — Triggers immediate alertness and tactical focus.",
        "Warning Red Alert": "🚨 Warning Red Alert (Charcoal & Crimson) — Highlights costly leaks and urgent fixes.",
        "Minimalist Clean": "💎 Minimalist Clean (White & Charcoal) — Signals structured clarity and execution.",
        "Warm Editorial": "☕ Warm Editorial (Cream & Terracotta) — Communicates sophisticated mindset reframes.",
        "Neon Cyber/Tech": "⚡ Neon Cyber/Tech (Obsidian & Cyan) — Imparts modern software and AI efficiency."
    }
    
    selected_theme_label = st.selectbox(
        "Choose Visual Theme:",
        list(theme_options.values())
    )
    
    # Map back selection to internal theme key
    style_theme = [k for k, v in theme_options.items() if v == selected_theme_label][0]
    
    st.divider()
    st.subheader("⚙️ Deck Settings")
    slide_count = st.slider("Number of Slides:", min_value=4, max_value=10, value=6)
    
    # Placeholder note for future upgrade roadmap
    st.info("🔜 *Next Upgrade:* Custom Brand Assets (Logos, Backgrounds & Hex Pickers) coming soon.")

# --- MAIN HEADER ---
st.markdown("<h1 style='text-align: center;'>✨ Creator Studio Engine</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Generate high-converting carousels via auto-pilot, freeform notes, or guided frameworks.</p>", unsafe_allow_html=True)

# --- TABS FOR GENERATION MODES ---
tab1, tab2, tab3 = st.tabs(["⚡ AI Auto-Pilot", "📝 Custom Expert Notes", "🛠️ Guided Framework Wizard"])

# TAB 1: AUTO-PILOT
with tab1:
    st.markdown("### ⚡ AI Auto-Pilot")
    topic_prompt = st.text_input("Enter your core topic or audience pain point:", "High-converting landing page optimization for online coaches")
    
    if st.button("Generate Auto-Pilot Carousel", type="primary"):
        with st.spinner("Crafting direct-response carousel deck..."):
            res = generate_carousel_deck(topic_prompt, slide_count=slide_count, mode="autopilot")
            st.session_state["deck_json"] = res
            st.session_state["current_slide"] = 0
            st.success("Carousel deck built successfully!")

# TAB 2: BRAIN DUMP / CUSTOM NOTES
with tab2:
    st.markdown("### 📝 Custom Expert Notes")
    custom_notes = st.text_area(
        "Paste your unstructured notes or raw coaching insights:",
        height=150,
        value="Hook Element: 73% of prospects leave your offer page without buying. Here is why.\nProblem/Agitation: Friction points and vague copy force users to think too hard.\nSolution/Steps: Audit your top-of-fold message, CTA clarity, and page speed.\nCall to Action: Comment 'AUDIT' to grab the full landing page checklist."
    )
    
    if st.button("Format Custom Notes", type="primary"):
        with st.spinner("Structuring raw notes into slides..."):
            res = generate_carousel_deck(custom_notes, slide_count=slide_count, mode="custom")
            st.session_state["deck_json"] = res
            st.session_state["current_slide"] = 0
            st.success("Carousel deck built successfully!")

# TAB 3: GUIDED FRAMEWORK WIZARD
with tab3:
    st.markdown("### 🎯 Direct-Response Framework Builder")
    
    col_pillar, col_template = st.columns(2)
    with col_pillar:
        selected_pillar = st.selectbox("Choose Content Pillar:", list(FRAMEWORK_LIBRARY.keys()))
    
    templates_in_pillar = FRAMEWORK_LIBRARY[selected_pillar]
    with col_template:
        selected_template_name = st.selectbox("Choose Specific Template Blueprint:", list(templates_in_pillar.keys()))
    
    template_data = templates_in_pillar[selected_template_name]
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        hook_input = st.text_input("1. Hook / Core Headline", value=template_data["hook"])
        problem_input = st.text_input("2. Core Problem / Pain", value=template_data["problem"])
    with col2:
        solution_input = st.text_input("3. Solution / System Steps", value=template_data["solution"])
        cta_input = st.text_input("4. Call to Action (CTA)", value=template_data["cta"])
        
    if st.button("Format Framework Carousel", type="primary"):
        raw_framework_text = f"Hook Element: {hook_input}\nProblem/Agitation: {problem_input}\nSolution/Steps: {solution_input}\nCall to Action: {cta_input}"
        
        with st.spinner("Building direct-response carousel deck..."):
            res = generate_carousel_deck(raw_framework_text, slide_count=slide_count, mode="framework")
            st.session_state["deck_json"] = res
            st.session_state["current_slide"] = 0
            st.success("Carousel deck built successfully!")

# --- CAROUSEL RENDERER & SLIDE VIEWER (DEFENSIVE PARSING & UNIFIED COUNTER SYNC) ---
if st.session_state["deck_json"]:
    st.divider()
    deck_data = st.session_state["deck_json"]
    
    # Defensive slide extraction to prevent AttributeError on fallback strings/lists
    slides = []
    if isinstance(deck_data, dict):
        slides = deck_data.get("slides", [])
    elif isinstance(deck_data, str):
        try:
            parsed = json.loads(deck_data)
            if isinstance(parsed, dict):
                slides = parsed.get("slides", [])
            elif isinstance(parsed, list):
                slides = parsed
        except Exception:
            slides = []
    elif isinstance(deck_data, list):
        slides = deck_data
        
    total_slides = len(slides)
    
    if total_slides > 0:
        # Navigation controls
        col_prev, col_status, col_next = st.columns([1, 2, 1])
        
        with col_prev:
            if st.button("← Previous", use_container_width=True) and st.session_state["current_slide"] > 0:
                st.session_state["current_slide"] -= 1
                
        with col_status:
            st.markdown(f"<h4 style='text-align: center;'>Slide {st.session_state['current_slide'] + 1} of {total_slides}</h4>", unsafe_allow_html=True)
            
        with col_next:
            if st.button("Next →", use_container_width=True) and st.session_state["current_slide"] < total_slides - 1:
                st.session_state["current_slide"] += 1
                
        # Current Slide Display with Unified 1-Based Numbering
        current_idx = min(st.session_state["current_slide"], total_slides - 1)
        display_slide_num = current_idx + 1
        slide = slides[current_idx]
        
        # Robust tag, title, and body extraction with intelligent fallback labeling
        if isinstance(slide, dict):
            raw_tag = slide.get("tag") or slide.get("category") or slide.get("type")
            if not raw_tag or raw_tag.upper() == "SLIDE":
                # Assign smart sequential tags if fallback generic tag is detected
                if current_idx == 0:
                    raw_tag = "HOOK"
                elif current_idx == total_slides - 1:
                    raw_tag = "CTA"
                else:
                    raw_tag = f"STEP {current_idx}"
            tag = str(raw_tag).upper()
            title = slide.get("title") or slide.get("headline") or ""
            body = slide.get("body") or slide.get("content") or ""
        else:
            tag = f"STEP {display_slide_num}"
            title = str(slide)
            body = ""
        
        # --- ENHANCED COLOR PSYCHOLOGY THEME STYLING ---
        if style_theme == "Warning Red Alert":
            bg_color = "#181212"
            text_color = "#ffffff"
            body_color = "#e5cdc5"
            tag_color = "#ef4444"
            border_style = "1px solid #3d2222"
        elif style_theme == "Minimalist Clean":
            bg_color = "#ffffff"
            text_color = "#111111"
            body_color = "#444444"
            tag_color = "#0066cc"
            border_style = "1px solid #e0e0e0"
        elif style_theme == "Warm Editorial":
            bg_color = "#fbf9f5"
            text_color = "#2c221e"
            body_color = "#5c4e47"
            tag_color = "#a85732"
            border_style = "1px solid #e6dfd3"
        elif style_theme == "Neon Cyber/Tech":
            bg_color = "#0b0f19"
            text_color = "#f8fafc"
            body_color = "#94a3b8"
            tag_color = "#06b6d4"
            border_style = "1px solid #1e293b"
        else: # High-Contrast Canary (Default)
            bg_color = "#1a1a1a"
            text_color = "#ffffff"
            body_color = "#d1d1d1"
            tag_color = "#ffcc00"
            border_style = "none"

        # Render Slide Preview Box with fully synchronized numbering and tags
        st.markdown(
            f"""
            <div style="
                background-color: {bg_color};
                color: {text_color};
                padding: 40px;
                border-radius: 16px;
                min-height: 260px;
                border: {border_style};
                box-shadow: 0 10px 25px rgba(0,0,0,0.15);
                font-family: 'Inter', sans-serif;
                margin-top: 15px;
                margin-bottom: 25px;
            ">
                <p style="color: {tag_color}; font-weight: 800; font-size: 13px; letter-spacing: 1.5px; margin-bottom: 15px;">SLIDE {display_slide_num} • {tag}</p>
                <h2 style="color: {text_color}; font-size: 26px; font-weight: 700; margin-bottom: 15px; line-height: 1.3;">{title}</h2>
                <p style="color: {body_color}; font-size: 16px; line-height: 1.6;">{body}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Slide Content Editor
        with st.expander(f"✏️ Edit Slide {display_slide_num} Content"):
            new_tag = st.text_input("Slide Category/Tag:", value=tag, key=f"tag_{current_idx}")
            new_title = st.text_input("Slide Title:", value=title, key=f"title_{current_idx}")
            new_body = st.text_area("Slide Body Content:", value=body, key=f"body_{current_idx}")
            
            if isinstance(slides[current_idx], dict):
                slides[current_idx]["tag"] = new_tag
                slides[current_idx]["title"] = new_title
                slides[current_idx]["body"] = new_body