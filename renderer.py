import io
import re
from PIL import Image, ImageDraw, ImageFont

def render_slide_to_image(
    slide_data,
    slide_num,
    total_slides,
    bg_color,
    text_color,
    body_color,
    tag_color,
    border_style,
    bg_url="",
    watermark_html=""
):
    """
    Renders pristine 1080x1350 Instagram carousel slide PNG images using PIL (Pillow)
    with zero external browser dependencies, ensuring 100% reliability on Streamlit Cloud.
    """
    width, height = 1080, 1350
    image = Image.new("RGB", (width, height), color=bg_color if not bg_url else "#1a120b")
    draw = ImageDraw.Draw(image)

    # Parse content
    tag = str(slide_data.get("category", f"STEP {slide_num}")).upper()
    title = slide_data.get("title", f"Slide {slide_num}")
    body = slide_data.get("content", "")

    # Draw border if specified
    if "solid" in border_style or "2px" in border_style:
        draw.rectangle([40, 40, width - 40, height - 40], outline=tag_color, width=4)

    # Try loading standard TrueType fonts, fallback to default if unavailable
    try:
        font_tag = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
        font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 52)
        font_body = ImageFont.truetype("DejaVuSans.ttf", 36)
        font_footer = ImageFont.truetype("DejaVuSans.ttf", 24)
    except:
        try:
            font_tag = ImageFont.load_default()
            font_title = ImageFont.load_default()
            font_body = ImageFont.load_default()
            font_footer = ImageFont.load_default()
        except:
            font_tag = None
            font_title = None
            font_body = None
            font_footer = None

    # Margins and positioning
    margin_x = 100
    current_y = 160

    # Draw Header Tag
    draw.text((margin_x, current_y), f"SLIDE {slide_num} • {tag}", fill=tag_color, font=font_tag)
    current_y += 80

    # Draw Title (with word wrapping)
    words = title.split()
    line = ""
    for word in words:
        test_line = line + word + " "
        if len(test_line) > 25:
            draw.text((margin_x, current_y), line.strip(), fill=text_color, font=font_title)
            current_y += 70
            line = word + " "
        else:
            line = test_line
    if line:
        draw.text((margin_x, current_y), line.strip(), fill=text_color, font=font_title)
        current_y += 100

    # Draw Body Content (with word wrapping)
    body_words = body.split()
    body_line = ""
    for word in body_words:
        test_line = body_line + word + " "
        if len(test_line) > 38:
            draw.text((margin_x, current_y), body_line.strip(), fill=body_color, font=font_body)
            current_y += 55
            body_line = word + " "
        else:
            body_line = test_line
    if body_line:
        draw.text((margin_x, current_y), body_line.strip(), fill=body_color, font=font_body)

    # Clean watermark text extraction and remove "Carousel Engine" if present
    clean_watermark = re.sub('<[^<]+?>', '', watermark_html).strip()
    # Remove "• Carousel Engine" or "Carousel Engine" to match live preview
    clean_watermark = clean_watermark.replace("• Carousel Engine", "").replace("Carousel Engine", "").strip()
    if not clean_watermark or clean_watermark == "•":
        clean_watermark = "Nikki's Salon"

    # Draw Watermark / Footer dynamically
    draw.text((width - 450, height - 120), clean_watermark, fill=body_color, font=font_footer)

    # Save to bytes
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return img_byte_arr.getvalue()
