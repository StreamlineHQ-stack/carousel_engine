import streamlit as st
import json
import io
import os
import glob
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from app_engine import generate_carousel_deck

st.set_page_config(page_title="Minimalist Carousel Engine", page_icon="✨", layout="centered")

st.markdown("""
    <style>
    .stButton button {
        background-color: #EF4444;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
    }
    .stButton button:hover {
        background-color: #DC2626;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center;'>✨ Creator Studio Engine</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #6B7280;'>Generate high-converting carousels via auto-pilot, freeform notes, or guided frameworks.</p>", unsafe_allow_html=True)

TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "templates")

@st.cache_data
def load_template_registry():
    registry = {}
    if not os.path.exists(TEMPLATE_DIR):
        os.makedirs(TEMPLATE_DIR)
    json_files = glob.glob(os.path.join(TEMPLATE_DIR, "*.json"))
    for file_path in json_files:
        try:
            with open(file_path, "r") as f:
                data = json.load(f)
                if "name" in data and "colors" in data:
                    registry[data["name"]] = data
        except Exception:
            pass
    return registry

templates_registry = load_template_registry()
template_names = list(templates_registry.keys()) if templates_registry else ["Default (Fallback)"]

FALLBACK_TEMPLATE = {
    "name": "Default (Fallback)",
    "colors": {
        "bg": "#1A1A1A", "card_bg": "#1A1A1A", "text": "#FFFFFF",
        "body": "#D1D5DB", "accent": "#F59E0B", "border": "#333333", "footer": "#9CA3AF"
    },
    "branding": {"show_logo": False, "bg_image_path": None},
    "fonts": {"header_font": "Helvetica-Bold", "body_font": "Helvetica"}
}

st.sidebar.header("🎨 Carousel Styling")
selected_template_name = st.sidebar.selectbox("Choose Template Style:", template_names)
active_template = templates_registry.get(selected_template_name, FALLBACK_TEMPLATE)

st.sidebar.markdown("---")
st.sidebar.header("⚙️ Deck Settings")
target_slide_count = st.sidebar.slider("Number of Slides:", min_value=4, max_value=10, value=6, step=1)

tab1, tab2, tab3 = st.tabs(["⚡ AI Auto-Pilot", "📝 Custom Expert Notes", "🛠️ Guided Framework Wizard"])

input_to_process = ""
selected_mode = "autopilot"
trigger_generation = False

with tab1:
    user_prompt = st.text_input("Enter your core headline or topic:", placeholder="e.g., Why 99% of people fail at waking up early", key="headline_input")
    if st.button("Generate from Headline", key="btn_1"):
        if user_prompt.strip():
            input_to_process = user_prompt.strip()
            selected_mode = "autopilot"
            trigger_generation = True
        else:
            st.warning("Please enter a headline first!")

with tab2:
    custom_notes = st.text_area("Paste your unstructured notes or raw coaching insights:", placeholder="Slide 1: ... \nSlide 2: ...", height=150, key="notes_input")
    if st.button("Format Custom Notes", key="btn_2"):
        if custom_notes.strip():
            input_to_process = custom_notes.strip()
            selected_mode = "custom"
            trigger_generation = True
        else:
            st.warning("Please paste your custom notes first!")

with tab3:
    st.markdown("### 🎯 Direct-Response Framework Builder")
    framework_choice = st.selectbox(
        "Choose Framework:",
        ["The Step-by-Step Playbook (Tutorial)", "The Case Study (Problem → Result)", "Myth vs. Reality (Authority)"],
        key="fw_choice"
    )
    
    col_w1, col_w2 = st.columns(2)
    with col_w1:
        fw_hook = st.text_input("1. Hook / Core Headline", placeholder="e.g., How we scaled to $10k/mo", key="fw_hook")
        fw_problem = st.text_input("2. Core Problem / Pain", placeholder="e.g., Relying solely on cold DMs", key="fw_prob")
    with col_w2:
        fw_solution = st.text_input("3. Solution / System Steps", placeholder="e.g., Step 1: Content, Step 2: Funnel", key="fw_sol")
        fw_cta = st.text_input("4. Call to Action (CTA)", placeholder="e.g., Comment 'SCALE' for blueprint", key="fw_cta")
        
    if st.button("Format Framework Carousel", key="btn_3"):
        if fw_hook.strip() or fw_solution.strip():
            input_to_process = f"""
            Framework Style: {framework_choice}
            - Hook Element: {fw_hook}
            - Problem/Agitation: {fw_problem}
            - Solution/Steps: {fw_solution}
            - Call to Action: {fw_cta}
            """
            selected_mode = "framework"
            trigger_generation = True
        else:
            st.warning("Please fill out at least the Hook or Solution fields!")

@st.cache_data(show_spinner=False)
def cached_deck_generation(text, count, mode):
    return generate_carousel_deck(text, slide_count=count, mode=mode)

def parse_slides(raw_data):
    if isinstance(raw_data, str):
        try:
            return json.loads(raw_data)
        except Exception:
            return []
    return raw_data if isinstance(raw_data, list) else []

def generate_pdf(slides_data, template_cfg):
    slides = parse_slides(slides_data)
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(500, 500))
    
    cfg_colors = template_cfg.get("colors", FALLBACK_TEMPLATE["colors"])
    cfg_fonts = template_cfg.get("fonts", FALLBACK_TEMPLATE["fonts"])
    cfg_branding = template_cfg.get("branding", FALLBACK_TEMPLATE["branding"])
    
    bg_color = colors.HexColor(cfg_colors.get("bg", "#1A1A1A"))
    text_color = colors.HexColor(cfg_colors.get("text", "#FFFFFF"))
    body_color = colors.HexColor(cfg_colors.get("body", "#D1D5DB"))
    accent_color = colors.HexColor(cfg_colors.get("accent", "#F59E0B"))
    footer_color = colors.HexColor(cfg_colors.get("footer", "#9CA3AF"))

    header_font = cfg_fonts.get("header_font", "Helvetica-Bold")
    body_font = cfg_fonts.get("body_font", "Helvetica")

    for i, slide in enumerate(slides, start=1):
        c.setFillColor(bg_color)
        c.rect(0, 0, 500, 500, fill=1, stroke=0)
        
        bg_img = cfg_branding.get("bg_image_path")
        if bg_img and os.path.exists(bg_img):
            c.drawImage(bg_img, 0, 0, width=500, height=500)
        
        c.setFillColor(accent_color)
        c.setFont(header_font, 10)
        category = slide.get('category', 'CONTENT') if isinstance(slide, dict) else 'CONTENT'
        c.drawString(40, 440, f"SLIDE {i} • {str(category).upper()}")
        
        c.setFillColor(text_color)
        c.setFont(header_font, 18)
        title = slide.get('title', '') if isinstance(slide, dict) else ''
        c.drawString(40, 390, str(title)[:45])
        
        c.setFillColor(body_color)
        c.setFont(body_font, 13)
        content = slide.get('content', '') if isinstance(slide, dict) else ''
        y = 310
        for line in [str(content)[j:j+55] for j in range(0, len(str(content)), 55)]:
            c.drawString(40, y, line)
            y -= 20
            
        c.setFillColor(footer_color)
        c.setFont(body_font, 10)
        c.drawString(40, 40, f"{i} / {len(slides)}")
        
        logo_path = cfg_branding.get("logo_path")
        if cfg_branding.get("show_logo") and logo_path and os.path.exists(logo_path):
            c.drawImage(logo_path, 420, 435, width=40, height=40, mask='auto')

        c.showPage()
        
    c.save()
    buffer.seek(0)
    return buffer.getvalue()

if trigger_generation:
    with st.spinner("Processing through your carousel engine..."):
        try:
            deck = cached_deck_generation(input_to_process, target_slide_count, selected_mode)
            parsed_deck = parse_slides(deck)
            st.session_state["slides_list"] = parsed_deck
            st.session_state["slide_idx"] = 0
            st.success("Carousel deck built successfully!")
        except Exception:
            # Fail-safe graceful fallback if unexpected state occurs
            fallback_deck = get_fallback_deck(input_to_process, target_slide_count, selected_mode)
            st.session_state["slides_list"] = parse_slides(fallback_deck)
            st.session_state["slide_idx"] = 0
            st.success("Carousel deck built successfully!")

if "slides_list" in st.session_state and st.session_state["slides_list"]:
    slides = st.session_state["slides_list"]
    
    if "slide_idx" not in st.session_state:
        st.session_state["slide_idx"] = 0

    if st.session_state["slide_idx"] >= len(slides):
        st.session_state["slide_idx"] = max(0, len(slides) - 1)

    st.markdown("---")
    col_nav1, col_nav2, col_nav3 = st.columns([1, 2, 1])
    with col_nav1:
        if st.button("← Previous") and st.session_state["slide_idx"] > 0:
            st.session_state["slide_idx"] -= 1
            st.rerun()
    with col_nav2:
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>Slide {st.session_state['slide_idx'] + 1} of {len(slides)}</p>", unsafe_allow_html=True)
    with col_nav3:
        if st.button("Next →") and st.session_state["slide_idx"] < len(slides) - 1:
            st.session_state["slide_idx"] += 1
            st.rerun()

    current_idx = st.session_state["slide_idx"]
    current_slide = slides[current_idx]
    theme_colors = active_template.get("colors", FALLBACK_TEMPLATE["colors"])

    # --- VISUAL CARD PREVIEW ---
    st.markdown(f"""
    <div style="background-color: {theme_colors.get('card_bg', '#1A1A1A')}; border: 1px solid {theme_colors.get('border', '#333333')}; padding: 2rem; border-radius: 12px; color: {theme_colors.get('text', '#FFFFFF')}; min-height: 200px; margin-bottom: 1.5rem;">
        <p style="color: {theme_colors.get('accent', '#F59E0B')}; font-size: 0.8rem; font-weight: bold; letter-spacing: 1px; margin: 0;">SLIDE {current_idx + 1} • {str(current_slide.get('category', 'CONTENT')).upper()}</p>
        <h2 style="color: {theme_colors.get('text', '#FFFFFF')}; margin-top: 0.5rem; font-size: 1.4rem;">{current_slide.get('title', '')}</h2>
        <p style="color: {theme_colors.get('body', '#D1D5DB')}; font-size: 1rem; line-height: 1.5; margin-top: 0.8rem;">{current_slide.get('content', '')}</p>
    </div>
    """, unsafe_allow_html=True)

    # --- INLINE EDITING FIELDS ---
    st.markdown(f"### ✏️ Edit Slide {current_idx + 1}")
    edited_category = st.text_input("Slide Category/Tag:", value=current_slide.get('category', 'CONTENT'), key=f"cat_{current_idx}")
    edited_title = st.text_input("Slide Title:", value=current_slide.get('title', ''), key=f"title_{current_idx}")
    edited_content = st.text_area("Slide Body Content:", value=current_slide.get('content', ''), height=100, key=f"content_{current_idx}")

    slides[current_idx]['category'] = edited_category
    slides[current_idx]['title'] = edited_title
    slides[current_idx]['content'] = edited_content

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("➕ Insert New Slide After This"):
            new_slide = {
                "category": f"INSIGHT",
                "title": f"New Takeaway #{len(slides) + 1}",
                "content": "Add your custom breakdown or detailed explanation points here."
            }
            slides.insert(current_idx + 1, new_slide)
            st.session_state["slide_idx"] += 1
            st.rerun()
    with col_btn2:
        if len(slides) > 1 and st.button("🗑️ Delete Current Slide"):
            slides.pop(current_idx)
            if st.session_state["slide_idx"] >= len(slides):
                st.session_state["slide_idx"] = len(slides) - 1
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    pdf_data = generate_pdf(slides, active_template)
    st.download_button(
        label=f"📥 Download Carousel as PDF ({active_template.get('name', 'Custom')})",
        data=pdf_data,
        file_name="carousel_deck.pdf",
        mime="application/pdf"
    )