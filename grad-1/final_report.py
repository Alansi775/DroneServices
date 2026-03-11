import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, 
    PageBreak, PageTemplate, Frame, KeepTogether
)
from PIL import Image as PilImage
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics import renderPDF

# ------------------------------------------------------------------
# CONFIGURATION & THEME
# ------------------------------------------------------------------
FILE_NAME = "YShop_Final_Report.pdf"
PAGE_WIDTH, PAGE_HEIGHT = A4

# Colors
COLOR_BG = colors.HexColor("#111215")       # Dark Background
COLOR_TEXT = colors.HexColor('#FFFFFF')     # White Text
COLOR_ACCENT = colors.HexColor("#4F80B0")   # Blue Accent (dimmed)
COLOR_GRAY = colors.HexColor('#2C2F36')     # Card/Table Background
COLOR_SUBTITLE = colors.HexColor('#A0A0A0') # Dimmed Text
COLOR_YELLOW = colors.HexColor('#FFD24A')   # Highlight / Subtitle Yellow

# Student & Project Info
STUDENT_NAME = "Mohammed Saleh"
STUDENT_ID = "B2280.060137"
PROFESSOR = "Prof. Dr. ALI OKATAN"
COURSE_NAME = "GRADUATION PROJECT-I"
COURSE_CODE = "UYG409"
PROJECT_NAME = "YShop"
DATE = "07 January 2026"

# ------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------

class SectionDivider(Drawing):
    """Draws a stylish accent line"""
    def __init__(self, width=400, height=10):
        super().__init__(width, height)
        self.add(Line(0, 5, width, 5, strokeColor=COLOR_ACCENT, strokeWidth=2))

def create_placeholder_image(text, width=400, height=200):
    """Creates a placeholder drawing if image is missing"""
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=COLOR_GRAY, strokeColor=COLOR_ACCENT, strokeWidth=1))
    d.add(String(width/2, height/2, text, textAnchor='middle', fillColor=COLOR_ACCENT, fontSize=14))
    return d

def create_vector_logo(width=400, height=120):
    """Create a simple vector logo using ReportLab drawing primitives.
    This ensures a clean logo appears even when SVG libraries are missing.
    """
    d = Drawing(width, height)
    # Font sizes tuned to the drawing height
    fs_large = int(height * 0.6)
    fs_small = int(height * 0.55)

    # Positions
    y = height * 0.25
    x_ys = 20
    x_hop = int(width * 0.45)

    # YS in accent color
    d.add(String(x_ys, y, 'YS', textAnchor='start', fillColor=COLOR_ACCENT, fontSize=fs_large, fontName='Helvetica-Bold'))

    # HOP in dim color (keeps elegant contrast)
    d.add(String(x_hop, y, 'HOP', textAnchor='start', fillColor=COLOR_SUBTITLE, fontSize=fs_large, fontName='Helvetica-Bold'))

    return d

def create_shimmer_title(text, width=450, height=60, fontSize=28):
    """Create a centered title drawing with a gray base and a subtle blue shimmer overlay."""
    d = Drawing(width, height)
    x = width / 2

    # Split into two lines if needed
    if '\n' in text:
        lines = text.splitlines()
    elif ' & ' in text:
        idx = text.find(' & ')
        # put the ampersand at the start of second line for balance
        lines = [text[:idx].strip(), text[idx+1:].strip()]
    else:
        # fallback: split near middle at nearest space
        mid = len(text) // 2
        left = text.rfind(' ', 0, mid)
        if left == -1:
            left = mid
        lines = [text[:left].strip(), text[left:].strip()]

    # Smaller font for two-line title
    fs = int(fontSize)
    line_sep = fs * 1.1
    # vertical center
    cy = height / 2
    y_top = cy + (line_sep / 2)
    y_bot = cy - (line_sep / 2)

    # Base (mostly gray)
    d.add(String(x, y_top, lines[0], textAnchor='middle', fillColor=COLOR_SUBTITLE, fontSize=fs, fontName='Helvetica-Bold'))
    d.add(String(x, y_bot, lines[1], textAnchor='middle', fillColor=COLOR_SUBTITLE, fontSize=fs, fontName='Helvetica-Bold'))

    # Shimmer overlay: accent color with low alpha
    try:
        sh_color = colors.Color(COLOR_ACCENT.red, COLOR_ACCENT.green, COLOR_ACCENT.blue, alpha=0.28)
    except Exception:
        sh_color = COLOR_ACCENT
    d.add(String(x, y_top, lines[0], textAnchor='middle', fillColor=sh_color, fontSize=fs, fontName='Helvetica-Bold'))
    d.add(String(x, y_bot, lines[1], textAnchor='middle', fillColor=sh_color, fontSize=fs, fontName='Helvetica-Bold'))

    return d


def create_two_line_title(main, subtitle, width=450, height=70, fontSize=28):
    """Create a two-line title: main line with subtle shimmer, subtitle in yellow."""
    d = Drawing(width, height)
    x = width / 2

    fs_main = int(fontSize)
    fs_sub = int(fontSize * 0.8)
    line_sep = fs_main * 1.1
    cy = height / 2
    y_top = cy + (line_sep / 2)
    y_bot = cy - (line_sep / 2)

    # Main line: white base with shimmer overlay
    d.add(String(x, y_top, main, textAnchor='middle', fillColor=COLOR_TEXT, fontSize=fs_main, fontName='Helvetica-Bold'))
    try:
        sh_color = colors.Color(COLOR_ACCENT.red, COLOR_ACCENT.green, COLOR_ACCENT.blue, alpha=0.28)
    except Exception:
        sh_color = COLOR_ACCENT
    d.add(String(x, y_top, main, textAnchor='middle', fillColor=sh_color, fontSize=fs_main, fontName='Helvetica-Bold'))

    # Subtitle: use dimmed subtitle color to match document design
    d.add(String(x, y_bot, subtitle, textAnchor='middle', fillColor=COLOR_SUBTITLE, fontSize=fs_sub, fontName='Helvetica-Bold'))

    return d

def get_image_or_placeholder(filename, width=450, height=220):
    """Tries to load an image, supports SVG via svglib, falls back to placeholder"""
    if os.path.exists(filename):
        try:
            # Handle SVGs using svglib if available
            if filename.lower().endswith('.svg'):
                try:
                    from svglib.svglib import svg2rlg
                    drawing = svg2rlg(filename)
                    # Attempt to scale drawing to requested size if possible
                    dw = getattr(drawing, 'width', None)
                    dh = getattr(drawing, 'height', None)
                    if dw and dh and dw > 0 and dh > 0:
                        sx = float(width) / float(dw)
                        sy = float(height) / float(dh)
                        scale = min(sx, sy)
                        drawing.width = dw * scale
                        drawing.height = dh * scale
                        drawing.scale(scale, scale)
                    return drawing
                except ImportError:
                    # Try cairosvg to rasterize SVG to a temporary PNG file and load via ReportLab
                    try:
                        import cairosvg
                        import tempfile
                        png_bytes = cairosvg.svg2png(url=filename)
                        tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
                        tmp.write(png_bytes)
                        tmp.flush()
                        tmp.close()
                        img = Image(tmp.name, width=width, height=height)
                        img.hAlign = 'CENTER'
                        return img
                    except ImportError:
                        return create_placeholder_image(f"Missing: {filename} (svglib/cairosvg)", width, height)
                    except Exception:
                        return create_placeholder_image(f"Invalid SVG: {filename}", width, height)
                except Exception:
                    # Any parsing error -> placeholder
                    return create_placeholder_image(f"Invalid SVG: {filename}", width, height)

            # Raster image fallback — preserve aspect ratio using Pillow
            try:
                pil = PilImage.open(filename)
                iw, ih = pil.size
                pil.close()
                scale = min(float(width) / iw, float(height) / ih)
                new_w = iw * scale
                new_h = ih * scale
                img = Image(filename, width=new_w, height=new_h)
                img.hAlign = 'CENTER'
                return img
            except Exception:
                # Last resort: direct insertion (may not preserve aspect)
                img = Image(filename, width=width, height=height)
                img.hAlign = 'CENTER'
                return img
        except:
            pass
    return create_placeholder_image(f"Missing: {filename}", width, height)

# ------------------------------------------------------------------
# STYLES
# ------------------------------------------------------------------
styles = getSampleStyleSheet()

# Update Normal Style
styles['Normal'].textColor = COLOR_TEXT
styles['Normal'].fontSize = 11
styles['Normal'].leading = 16
styles['Normal'].fontName = 'Helvetica'
styles['Normal'].alignment = TA_JUSTIFY

# Custom Styles
style_title = ParagraphStyle(
    'YShopTitle',
    parent=styles['Title'],
    fontName='Helvetica-Bold',
    fontSize=32,
    textColor=COLOR_ACCENT,
    leading=40,
    alignment=TA_CENTER,
    spaceAfter=20
)

style_subtitle = ParagraphStyle(
    'YShopSubtitle',
    parent=styles['Normal'],
    fontSize=14,
    textColor=COLOR_TEXT,
    alignment=TA_CENTER,
    leading=20
)

style_h1 = ParagraphStyle(
    'YShopH1',
    parent=styles['Heading1'],
    fontName='Helvetica-Bold',
    fontSize=20,
    textColor=COLOR_ACCENT,
    spaceBefore=20,
    spaceAfter=10,
    borderPadding=10,
    borderColor=COLOR_ACCENT,
    borderWidth=0,
    borderRadius=5
)

style_h2 = ParagraphStyle(
    'YShopH2',
    parent=styles['Heading2'],
    fontName='Helvetica-Bold',
    fontSize=14,
    textColor=COLOR_TEXT,
    spaceBefore=15,
    spaceAfter=8
)

style_bullet = ParagraphStyle(
    'YShopBullet',
    parent=styles['Normal'],
    bulletIndent=10,
    leftIndent=20,
    textColor=COLOR_TEXT
)

style_caption = ParagraphStyle(
    'YShopCaption',
    parent=styles['Normal'],
    fontSize=9,
    textColor=COLOR_SUBTITLE,
    alignment=TA_CENTER,
    spaceBefore=5,
    spaceAfter=15
)

# ------------------------------------------------------------------
# PAGE TEMPLATE (BACKGROUND)
# ------------------------------------------------------------------

def on_page(canvas, doc):
    """Draws the dark background, logo, and footer on every page"""
    canvas.saveState()
    
    # 1. Background
    canvas.setFillColor(COLOR_BG)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)
    
    # 2. Header (Logo & Project Name)
    # Check for SVG Logo, else draw text
    logo_path = "yshop_logo.svg"
    has_logo = False
    if os.path.exists(logo_path):
        try:
            from svglib.svglib import svg2rlg
            drawing = svg2rlg(logo_path)
            # Scale down
            scale_factor = 0.3
            drawing.width *= scale_factor
            drawing.height *= scale_factor
            drawing.scale(scale_factor, scale_factor)
            renderPDF.draw(drawing, canvas, 30, PAGE_HEIGHT - 60)
            has_logo = True
        except ImportError:
            # Try cairosvg to rasterize SVG to a temporary PNG and draw on canvas
            try:
                import cairosvg
                import tempfile
                png_bytes = cairosvg.svg2png(url=logo_path)
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
                tmp.write(png_bytes)
                tmp.flush()
                tmp.close()
                img_w = 120
                img_h = 40
                canvas.drawImage(tmp.name, 30, PAGE_HEIGHT - 60, width=img_w, height=img_h, mask='auto')
                has_logo = True
            except Exception:
                # If cairosvg not available or fails, draw the vector logo with ReportLab primitives
                try:
                    vlogo = create_vector_logo(160, 48)
                    renderPDF.draw(vlogo, canvas, 30, PAGE_HEIGHT - 70)
                    has_logo = True
                except Exception:
                    pass
        except:
            pass # File error
            
    if not has_logo:
        # Fallback text logo
        canvas.setFillColor(COLOR_ACCENT)
        canvas.setFont("Helvetica-Bold", 16)
        canvas.drawString(40, PAGE_HEIGHT - 50, "YSHOP")

    # Header Text
    canvas.setFillColor(COLOR_TEXT)
    canvas.setFont("Helvetica", 10)
    canvas.drawRightString(PAGE_WIDTH - 40, PAGE_HEIGHT - 40, f"{COURSE_CODE} | {STUDENT_NAME}")
    canvas.setStrokeColor(COLOR_ACCENT)
    canvas.setLineWidth(1)
    canvas.line(30, PAGE_HEIGHT - 65, PAGE_WIDTH - 30, PAGE_HEIGHT - 65)

    # 3. Footer (Page Num)
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(COLOR_SUBTITLE)
    canvas.drawCentredString(PAGE_WIDTH / 2, 30, f"Page {doc.page}")
    
    canvas.restoreState()

# ------------------------------------------------------------------
# CONTENT GENERATION
# ------------------------------------------------------------------

def build_pdf():
    doc = SimpleDocTemplate(
        FILE_NAME, 
        pagesize=A4,
        rightMargin=40, leftMargin=40, 
        topMargin=80, bottomMargin=60
    )

    elements = []

    # --- TITLE PAGE ---
    elements.append(Spacer(1, 100))
    
    # Title Page Logo (use actual SVG file if available, else fallback)
    elements.append(get_image_or_placeholder("yshop_logo.svg", width=400, height=120))
    elements.append(Spacer(1, 30))

    elements.append(create_two_line_title("Smart E-Commerce", "AI-powered Delivery Ecosystem", width=450, height=70, fontSize=28))
    elements.append(SectionDivider(width=450))
    elements.append(Spacer(1, 30))

    # Info Table
    info_data = [
        ["Course:", f"{COURSE_NAME} ({COURSE_CODE})"],
        ["Professor:", PROFESSOR],
        ["Student Name:", STUDENT_NAME],
        ["Student ID:", STUDENT_ID],
        ["Date:", DATE]
    ]
    
    t_style = TableStyle([
        ('TEXTCOLOR', (0,0), (-1,-1), COLOR_TEXT),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (1,0), (1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 11),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TEXTCOLOR', (0,0), (0,-1), COLOR_ACCENT), # Labels in Blue
        ('BOX', (0,0), (-1,-1), 0.4, COLOR_SUBTITLE),
        ('INNERGRID', (0,0), (-1,-1), 0.3, COLOR_SUBTITLE),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ])
    
    t = Table(info_data, colWidths=[150, 300])
    t.setStyle(t_style)
    elements.append(t)
    
    elements.append(PageBreak())

    # --- 1. INTRODUCTION ---
    elements.append(Paragraph("1. Introduction", style_h1))
    elements.append(Paragraph(
        "The e-commerce landscape is rapidly evolving, demanding faster delivery times and hyper-personalized user experiences. "
        "Traditional platforms often suffer from disconnected logistics and generic recommendation engines. "
        "YShop introduces a unified ecosystem that integrates a state-of-the-art Flutter mobile application with an "
        "intelligent backend, bridging the gap between merchant operations and autonomous drone delivery.", styles['Normal']
    ))
    elements.append(Spacer(1, 15))

    # --- 2. PROBLEM STATEMENT ---
    elements.append(Paragraph("2. Problem Statement", style_h1))
    elements.append(Paragraph(
        "Current market solutions face three critical challenges:", styles['Normal']
    ))
    p_problems = [
        "<b>Fragmented Systems:</b> Order management and delivery logistics operate in silos.",
        "<b>Inefficient Support:</b> Customer service relies on static chatbots lacking context.",
        "<b>Logistical Delays:</b> Last-mile delivery is often the most expensive and slowest part of the supply chain."
    ]
    for p in p_problems:
        elements.append(Paragraph(f"• {p}", style_bullet))

    # --- 3. PROJECT OVERVIEW ---
    elements.append(Paragraph("3. Project Overview", style_h1))
    elements.append(Paragraph(
        "YShop is a Smart E-Commerce & AI-powered Delivery Ecosystem. It leverages microservices architecture "
        "to connect a customer-facing app, a merchant dashboard, and a drone delivery simulation system.", styles['Normal']
    ))
    elements.append(Spacer(1, 10))
    elements.append(get_image_or_placeholder("task_management.png"))
    elements.append(Paragraph("Figure 1: Merchant & Task Management Overview", style_caption))

    # --- 4. AI-POWERED LLM MODULE (CORE) ---
    elements.append(Paragraph("4. AI-Powered LLM Module", style_h1))
    elements.append(Paragraph(
        "The core intelligence of YShop is driven by a custom fine-tuned Large Language Model. "
        "Initially prototyped using MiniGPT (47K params), the system was migrated to a robust <b>1.5 Billion Parameter</b> model "
        "to handle complex reasoning and multilingual support.", styles['Normal']
    ))
    
    elements.append(Paragraph("Key AI Capabilities:", style_h2))
    ai_features = [
        "<b>Customer Recommendation Assistant:</b> Context-aware product suggestions based on browsing history.",
        "<b>Merchant Task Assistant:</b> Natural language processing to organize inventory tasks.",
        "<b>Employee Workload Optimization:</b> AI-driven scheduling and task prioritization.",
        "<b>Multilingual Support:</b> Full proficiency in English, Turkish, and Arabic."
    ]
    for f in ai_features:
        elements.append(Paragraph(f"• {f}", style_bullet))

    elements.append(Spacer(1, 10))
    
    # Training Stats Table
    elements.append(Paragraph("Model Specification & Adaptation:", style_h2))
    training_data = [
        ["Parameter", "Value"],
        ["Base Model Size", "1.5 Billion Parameters"],
        ["Technique", "LoRA (Low-Rank Adaptation)"],
        ["Hardware", "NVIDIA GPU"],
        ["Training Steps", "850 Steps"],
        ["Initial Loss", "1.556"],
        ["Final Loss", "1.140"]
    ]
    
    ts_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), COLOR_ACCENT),
        ('TEXTCOLOR', (0,0), (-1,0), COLOR_TEXT),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 11),
        ('BOTTOMPADDING', (0,0), (-1,0), 10),
        ('TOPPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), COLOR_GRAY),
        ('TEXTCOLOR', (0,1), (-1,-1), COLOR_TEXT),
        ('GRID', (0,0), (-1,-1), 0.5, COLOR_SUBTITLE),
        ('BOX', (0,0), (-1,-1), 0.6, COLOR_SUBTITLE),
        ('INNERGRID', (0,0), (-1,-1), 0.4, COLOR_SUBTITLE),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [None, colors.HexColor('#25282C')]),
    ])
    
    t_ai = Table(training_data, colWidths=[200, 200])
    t_ai.setStyle(ts_style)
    elements.append(t_ai)
    
    elements.append(Spacer(1, 15))
    # Insert illustrative neural architecture visualization (do not imply personal training)
    elements.append(get_image_or_placeholder("custom_ann_architecture.png"))
    elements.append(Paragraph("Figure: LLM neural architecture (illustrative, 1.5B parameters)", style_caption))

    elements.append(PageBreak())

    # --- 5. SYSTEM ARCHITECTURE ---
    elements.append(Paragraph("5. System Architecture", style_h1))
    elements.append(Paragraph(
        "The system follows a modern Microservices pattern, ensuring scalability and fault tolerance. "
        "The backend is powered by Python (FastAPI/Django) for AI services and Go/Node.js for high-concurrency order processing.", styles['Normal']
    ))
    elements.append(Spacer(1, 10))
    elements.append(get_image_or_placeholder("system_architecture.png"))
    elements.append(Paragraph("Figure 3: YShop System Architecture", style_caption))

    # --- 6. PRODUCT & ORDER MANAGEMENT ---
    elements.append(Paragraph("6. Product & Order Management", style_h1))
    elements.append(Paragraph(
        "Merchants utilize a dedicated dashboard to manage SKUs. The system utilizes the AI module to auto-tag products "
        "and suggest pricing strategies based on market trends. Orders are processed in real-time with status updates pushed via WebSockets.", styles['Normal']
    ))

    # --- 7. DRONE DELIVERY SYSTEM ---
    elements.append(Paragraph("7. Drone Delivery System", style_h1))
    elements.append(Paragraph(
        "A simulated drone delivery network calculates the optimal path using Dijkstra’s algorithm and A* search. "
        "Factors such as battery life, payload weight (max 2.5kg), and weather conditions are integrated into the pathfinding logic.", styles['Normal']
    ))
    elements.append(Spacer(1, 10))
    elements.append(get_image_or_placeholder("drone_delivery.png"))
    elements.append(Paragraph("Figure 4: Drone Navigation Interface", style_caption))

    # --- 8. CURRENT IMPLEMENTATION ---
    elements.append(Paragraph("8. Current Implementation Status", style_h1))
    elements.append(Paragraph(
        "As of the completion of Graduation Project I, the following milestones have been achieved:", styles['Normal']
    ))
    status_list = [
        "Core Flutter UI implemented for Customer and Merchant apps.",
        "1.5B LLM successfully fine-tuned (Loss 1.140) and hosted via API.",
        "Basic authentication and database schema (PostgreSQL) finalized.",
        "Drone simulation environment set up."
    ]
    for s in status_list:
        elements.append(Paragraph(f"✓ {s}", style_bullet))

    # --- 9. FUTURE WORK ---
    elements.append(Paragraph("9. Future Work (Graduation Project II)", style_h1))
    elements.append(Paragraph(
        "The next phase will focus on:", styles['Normal']
    ))
    future_list = [
        "Integration of Real-time Payment Gateways (Stripe/Iyzico).",
        "Deployment of the AI model on edge devices for lower latency.",
        "Advanced Drone Swarm logic for multi-order delivery.",
        "Full user testing and beta deployment."
    ]
    for f in future_list:
        elements.append(Paragraph(f"➜ {f}", style_bullet))

    # --- 10. CONCLUSION ---
    elements.append(Paragraph("10. Conclusion", style_h1))
    elements.append(Paragraph(
        "YShop successfully demonstrates the convergence of modern e-commerce standards with cutting-edge Artificial Intelligence. "
        "By moving from a basic MiniGPT model to a specialized 1.5B parameter LLM, the system offers genuine utility to users. "
        "This project lays a solid foundation for a fully autonomous commerce ecosystem.", styles['Normal']
    ))
    
    elements.append(Spacer(1, 40))
    elements.append(Paragraph("End of Report", style_caption))

    # --- BUILD ---
    doc.build(elements, onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF Generated Successfully: {FILE_NAME}")

if __name__ == "__main__":
    build_pdf()