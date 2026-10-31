import io
import asyncio
from playwright.async_api import async_playwright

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
    Renders an exact HTML/CSS slide card into a pristine, edge-to-edge 1080x1350 PNG image
    using headless Playwright, ensuring zero unwanted outer borders or empty padding.
    """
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
                {container_bg}
                color: {text_color};
                padding: 120px 95px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                font-family: 'Inter', sans-serif;
                overflow: hidden;
                border: {border_style};
            }}
            .header-tag {{
                color: {tag_color};
                font-weight: 800;
                font-size: 26px;
                letter-spacing: 2.5px;
                margin-bottom: 35px;
                text-transform: uppercase;
            }}
            .title {{
                color: {text_color};
                font-size: 56px;
                font-weight: 700;
                margin-bottom: 40px;
                line-height: 1.22;
            }}
            .body {{
                color: {body_color};
                font-size: 34px;
                line-height: 1.62;
            }}
            .footer {{
                text-align: right;
                margin-top: 40px;
            }}
        </style>
    </head>
    <body>
        <div>
            <div class="header-tag">SLIDE {slide_num} • {tag}</div>
            <div class="title">{title}</div>
            <div class="body">{body}</div>
        </div>
        <div class="footer">
            {watermark_html}
        </div>
    </body>
    </html>
    """

    async def _render():
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1080, "height": 1350})
            await page.set_content(html_content, wait_until="networkidle")
            screenshot_bytes = await page.screenshot(type="png", full_page=False)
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