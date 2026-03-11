import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Configuration
FILENAME = "YShop_Presentation.pptx"
COLOR_BG = RGBColor(17, 18, 21)       # #111215 (match report)
COLOR_TEXT = RGBColor(255, 255, 255)  # #FFFFFF
COLOR_ACCENT = RGBColor(79, 128, 176) # #4F80B0 (match report)
COLOR_GRAY = RGBColor(160, 160, 160)
COLOR_SUBTITLE = RGBColor(160, 160, 160) # dim subtitle

# Student Info
STUDENT_NAME = "Mohammed Saleh"
STUDENT_ID = "B2280.060137"
PROJECT_TITLE = "YShop"
PROJECT_SUBTITLE = "Smart E-Commerce & AI-powered Delivery Ecosystem"

def set_slide_background(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = COLOR_BG

def add_logo(slide):
    # python-pptx does not natively support SVG well, usually requires conversion.
    # We try to add it; if it fails (because it's SVG), we skip to avoid crash.
    logo_path = "yshop_logo.svg"
    # Convert SVG to a cached PNG (yshop_logo.png) and reuse it across slides
    png_cache = "yshop_logo.png"
    if os.path.exists(logo_path):
        try:
            # If cached PNG exists, use it
            if os.path.exists(png_cache):
                slide.shapes.add_picture(png_cache, Inches(0.5), Inches(0.5), width=Inches(1.0))
                return

            # Try to rasterize SVG to PNG (requires cairosvg)
            import cairosvg
            cairosvg.svg2png(url=logo_path, write_to=png_cache)
            if os.path.exists(png_cache):
                slide.shapes.add_picture(png_cache, Inches(0.5), Inches(0.5), width=Inches(1.0))
                return
        except Exception:
            # If anything fails, silently skip (we'll keep textual title/footer)
            return

def style_title(shape):
    shape.text_frame.paragraphs[0].font.color.rgb = COLOR_ACCENT
    shape.text_frame.paragraphs[0].font.bold = True
    shape.text_frame.paragraphs[0].font.name = 'Arial'

def style_body(shape, font_size=18):
    tf = shape.text_frame
    for p in tf.paragraphs:
        p.font.color.rgb = COLOR_TEXT
        p.font.size = Pt(font_size)
        p.font.name = 'Arial'

def add_footer(slide):
    # Add custom footer text
    left = Inches(0.5)
    top = Inches(7.0)
    width = Inches(9.0)
    height = Inches(0.5)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"{PROJECT_TITLE} | {STUDENT_NAME} ({STUDENT_ID})"
    p.font.color.rgb = COLOR_GRAY
    p.font.size = Pt(10)
    p.alignment = PP_ALIGN.CENTER

    # Add logo to footer as well if needed, or stick to top
    # The prompt asked for header/footer, we put logo in header (top-left) via add_logo

def create_slide(prs, title_text, content_text=None, image_path=None):
    slide_layout = prs.slide_layouts[1] # Title and Content
    slide = prs.slides.add_slide(slide_layout)
    set_slide_background(slide)
    add_logo(slide)
    add_footer(slide)

    # Title
    title = slide.shapes.title
    title.text = title_text
    style_title(title)

    # Content: use paragraphs (no manual bullet characters) to avoid double bullets
    if content_text:
        body = slide.placeholders[1]
        tf = body.text_frame
        # Clear any initial text
        tf.text = ''
        lines = [ln.strip() for ln in content_text.splitlines() if ln.strip()]
        first = True
        for ln in lines:
            if first:
                p = tf.paragraphs[0]
                p.text = ln
                p.level = 0
                p.font.size = Pt(18)
                p.font.color.rgb = COLOR_TEXT
                p.font.name = 'Arial'
                p.bullet = True
                first = False
            else:
                p = tf.add_paragraph()
                p.text = ln
                p.level = 0
                p.font.size = Pt(18)
                p.font.color.rgb = COLOR_TEXT
                p.font.name = 'Arial'
                p.bullet = True

        # If image exists, place it to the right and add a small caption below it
        if image_path and os.path.exists(image_path):
            body.width = Inches(5.0)
            try:
                pic = slide.shapes.add_picture(image_path, Inches(5.5), Inches(2.0), height=Inches(4.0))
                # caption box under picture
                pic_left = pic.left
                pic_top = pic.top + pic.height + Pt(6)
                caption_box = slide.shapes.add_textbox(pic_left, pic_top, pic.width, Pt(30))
                ct = caption_box.text_frame
                ct.text = ""
                cp = ct.paragraphs[0]
                cp.text = "Figure: Brief description"
                cp.font.size = Pt(12)
                cp.font.color.rgb = COLOR_SUBTITLE
                cp.alignment = PP_ALIGN.CENTER
            except Exception as e:
                print(f"Could not load image {image_path}: {e}")

    elif image_path and os.path.exists(image_path):
        # Image only slide (or custom layout) — center image and add caption
        try:
            pic = slide.shapes.add_picture(image_path, Inches(1.5), Inches(2.0), width=Inches(7.0))
            caption_box = slide.shapes.add_textbox(pic.left, pic.top + pic.height + Pt(6), pic.width, Pt(30))
            ct = caption_box.text_frame
            ct.text = "Figure: Brief description"
            cp = ct.paragraphs[0]
            cp.font.size = Pt(12)
            cp.font.color.rgb = COLOR_SUBTITLE
            cp.alignment = PP_ALIGN.CENTER
        except Exception:
            pass
            
    return slide

def main():
    prs = Presentation()
    
    # Set 16:9 Aspect Ratio
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # --- SLIDE 1: Title Slide ---
    slide_layout = prs.slide_layouts[0] # Title Slide
    slide = prs.slides.add_slide(slide_layout)
    set_slide_background(slide)
    add_logo(slide)
    
    # Use logo (large, centered) instead of plain title text on the title slide
    # Try to get cached PNG created by add_logo earlier
    png_cache = "yshop_logo.png"
    if os.path.exists(png_cache):
        # center the logo on the slide as main visual
        slide.shapes.add_picture(png_cache, Inches(4.0), Inches(1.5), width=Inches(5.0))
    else:
        # fallback to text if logo absent
        title = slide.shapes.title
        title.text = PROJECT_TITLE
        title.text_frame.paragraphs[0].font.color.rgb = COLOR_ACCENT
        title.text_frame.paragraphs[0].font.size = Pt(60)
        title.text_frame.paragraphs[0].font.bold = True

    # Subtitle area: create centered paragraphs with controlled bullets/formatting
    subtitle = slide.placeholders[1]
    tf = subtitle.text_frame
    tf.clear() if hasattr(tf, 'clear') else None
    # split PROJECT_SUBTITLE into main/sub if possible
    main_line = PROJECT_SUBTITLE
    sub_line = ''
    if ' & ' in PROJECT_SUBTITLE:
        idx = PROJECT_SUBTITLE.find(' & ')
        main_line = PROJECT_SUBTITLE[:idx].strip()
        sub_line = PROJECT_SUBTITLE[idx+1:].strip()

    p = tf.paragraphs[0]
    p.text = main_line
    p.font.size = Pt(32)
    p.font.color.rgb = COLOR_TEXT
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    if sub_line:
        p2 = tf.add_paragraph()
        p2.text = sub_line
        p2.font.size = Pt(24)
        p2.font.color.rgb = COLOR_SUBTITLE
        p2.font.bold = True
        p2.alignment = PP_ALIGN.CENTER

    p3 = tf.add_paragraph()
    p3.text = 'Graduation Project 1'
    p3.font.size = Pt(18)
    p3.font.color.rgb = COLOR_SUBTITLE
    p3.alignment = PP_ALIGN.CENTER

    p4 = tf.add_paragraph()
    p4.text = f"{STUDENT_NAME} | {STUDENT_ID}"
    p4.font.size = Pt(16)
    p4.font.color.rgb = COLOR_SUBTITLE
    p4.alignment = PP_ALIGN.CENTER

    # --- SLIDE 2: Problem Statement ---
    content = (
        "• Fragmented Systems: Disconnected logistics and sales channels.\n"
        "• Generic Support: Chatbots lack context and personalization.\n"
        "• Last-Mile Inefficiency: High cost and slow delivery times.\n"
        "• Operational Silos: Merchants struggle with manual task management."
    )
    create_slide(prs, "Problem Statement", content)

    # --- SLIDE 3: Project Objectives ---
    content = (
        "• Unified Ecosystem: Integrate App, Dashboard, and Drone Delivery.\n"
        "• AI-First Approach: Use LLMs for reasoning, not just scripted replies.\n"
        "• Autonomous Delivery: Pathfinding algorithms for drone logistics.\n"
        "• Scalability: Microservices architecture."
    )
    create_slide(prs, "Project Objectives", content)

    # --- SLIDE 4: System Architecture ---
    content = (
        "• Microservices Architecture\n"
        "• Backend: Python (FastAPI) & Go\n"
        "• Frontend: Flutter (Mobile) & React (Web)\n"
        "• Database: PostgreSQL & Redis"
    )
    create_slide(prs, "System Architecture", content, "system_architecture.png")

    # --- SLIDE 5: AI LLM Module (Core) ---
    content = (
        "• Base Model: 1.5 Billion Parameters\n"
        "• Model Adaptation: LoRA (Low-Rank Adaptation)\n"
        "• Observed Loss (example): 1.556 ➜ 1.140\n"
        "• Capabilities: Multilingual (EN/TR/AR), Context Retention.\n"
        "• Hardware: GPU-optimized infrastructure"
    )
    # Use generated ANN visualization on this slide (illustrative)
    create_slide(prs, "AI LLM Module", content, "custom_ann_architecture.png")

    # --- SLIDE 6: AI for Customers ---
    content = (
        "• Personalized Recommendations based on history.\n"
        "• Natural Language Search.\n"
        "• 24/7 Intelligent Shopping Assistant."
    )
    create_slide(prs, "AI for Customers", content, "ai_recommendation.png")

    # --- SLIDE 7: AI for Merchants ---
    content = (
        "• Automated Task Management.\n"
        "• Employee Workload Optimization.\n"
        "• Inventory Predictions & Insights."
    )
    create_slide(prs, "AI for Merchants & Employees", content, "task_management.png")

    # --- SLIDE 8: Product & Order Flow ---
    content = (
        "1. Merchant uploads product (AI Auto-tagging).\n"
        "2. Customer places order via App.\n"
        "3. System assigns priority & logistics method.\n"
        "4. Warehouse prepares package.\n"
        "5. Drone/Courier assigned for delivery."
    )
    create_slide(prs, "Product & Order Flow", content)

    # --- SLIDE 9: Drone Delivery System ---
    content = (
        "• Pathfinding: A* & Dijkstra Algorithms.\n"
        "• Constraints: Battery, Payload (2.5kg), Weather.\n"
        "• Simulation: Real-time tracking overlay.\n"
        "• Safety: Obstacle avoidance logic."
    )
    create_slide(prs, "Drone Delivery System", content, "drone_delivery.png")

    # --- SLIDE 10: Current Implementation ---
    content = (
        "✔ Mobile App UI/UX Completed.\n"
        "✔ 1.5B LLM Fine-tuned & Deployed.\n"
        "✔ Backend API (Auth, Products, Orders) Live.\n"
        "✔ Drone Simulation Environment Operational."
    )
    create_slide(prs, "Current Implementation", content)

    # --- SLIDE 11: Future Work ---
    content = (
        "• Integration of Real Payment Gateways.\n"
        "• Edge AI Deployment (On-device processing).\n"
        "• Multi-drone Swarm Logic.\n"
        "• Beta Testing with real users."
    )
    create_slide(prs, "Future Work (Graduation Project 2)", content)

    # --- SLIDE 12: Conclusion ---
    content = (
        "YShop bridges the gap between traditional e-commerce and autonomous logistics.\n\n"
        "By leveraging a custom 1.5B LLM, we provide a smarter, more efficient experience for both buyers and merchants."
    )
    create_slide(prs, "Conclusion", content)

    # Save
    prs.save(FILENAME)
    print(f"Presentation saved successfully: {FILENAME}")

if __name__ == "__main__":
    main()