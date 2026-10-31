import io
import asyncio
import os
from playwright.async_api import async_playwright

def ensure_playwright_installed():
    """Ensures playwright chromium browser binaries are present."""
    try:
        import subprocess
        # Run playwright install chromium if not already installed
        subprocess.run(["playwright", "install", "chromium"], check=False, capture_output=True)
    except Exception:
        pass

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
    Renders an exact HTML/CSS slide card into a pristine 1080x1350 PNG image
    using headless Playwright.
    """
    ensure_playwright_installed()
    
    tag = str(slide_data.get("category", f"STEP {slide_num}")).upper()
    title = slide_data.get("title", f"Slide {slide_num}")
    body = slide_data.get("content", "")

    if bg_url:
        container_bg = f"background: linear-gradient(rgba(15, 10, 5, 0.82), rgba(25, 15, 8, 0.88)), url('{bg_url}'); background-size: cover; background-position: center;"
    else:
        container_bg = f"background-color: {bg_color};"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}
            body {{
                width: 1080px;
                height: 1350px;
                display: flex;
                align-items: center;
                justify-content: center;
                background-color: #0b0f19;
                font-family: 'Inter', sans-serif;
            }}
            .slide-card {{
                width: 960px;
                height: 1220px;
                {container_bg}
                color: {text_color};
                padding: 90px 80px;
                border-radius: 24px;
                border: {border_style};
                box-shadow: 0 20px 50px rgba(0,0,0,0.3);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }}
            .header-tag {{
                color: {tag_color};
                font-weight: 800;
                font-size: 24px;
                letter-spacing: 2px;
                margin-bottom: 30px;
                text-transform: uppercase;
            }}
            .title {{
                color: {text_color};
                font-size: 52px;
                font-weight: 700;
                margin-bottom: 35px;
                line-height: 1.25;
            }}
            .body {{
                color: {body_color};
                font-size: 32px;
                line-height: 1.6;
            }}
            .footer {{
                text-align: right;
                margin-top: 40px;
            }}
        </style>
    </head>
    <body>
        <div class="slide-card">
            <div>
                <div class="header-tag">SLIDE {slide_num} • {tag}</div>
                <div class="title">{title}</div>
                <div class="body">{body}</div>
            </div>
            <div class="footer">
                {watermark_html}
            </div>
        </div>
    </body>
    </html>
    """

    async def _render():
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1080, "height": 1350})
            await page.set_content(html_content, wait_until="networkidle")
            card_element = await page.query_selector(".slide-card")
            screenshot_bytes = await card_element.screenshot(type="png")
            await browser.close()
            return screenshot_bytes

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            new_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(new_loop)
            res = new_loop.run_until_complete(_render())
            new_loop.close()
            asyncio.set_event_loop(loop)
            return res
        else:
            return loop.run_until_complete(_render())
    except RuntimeError:
        return asyncio.run(_render())