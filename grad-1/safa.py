import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Configuration
FILENAME = "Future_Humanitarian_ME_2026_2030.pptx"
COLOR_BG = RGBColor(17, 18, 21)
COLOR_TEXT = RGBColor(255, 255, 255)
COLOR_ACCENT = RGBColor(79, 128, 176)
COLOR_GRAY = RGBColor(160, 160, 160)
COLOR_SUBTITLE = RGBColor(160, 160, 160)

# Presenter Info
PRESENTER_NAME = "أدهم أبو سلمية"
PROJECT_TITLE = "مستقبل العمل الخيري والإنساني في الشرق الأوسط (2026–2030)"
PROJECT_SUBTITLE = "تحوّلات البنية، اتجاهات التمويل، نحو نموذج “إقليمي–محلي” مستقل"

FONT_AR = 'Tajawal'

def apply_font_to_paragraph(p, size_pt=None, color=None, bold=None):
    # Ensure every run uses the requested Arabic font (python-pptx often needs run-level changes)
    for r in p.runs:
        if size_pt is not None:
            r.font.size = Pt(size_pt)
        r.font.name = FONT_AR
        if color is not None:
            r.font.color.rgb = color
        if bold is not None:
            r.font.bold = bold
    try:
        p.alignment = PP_ALIGN.RIGHT
    except Exception:
        pass

def set_slide_background(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = COLOR_BG

def add_logo(slide):
    # No YShop logo; allow optional generic logo.png if provided
    logo_path = "logo.png"
    if os.path.exists(logo_path):
        try:
            slide.shapes.add_picture(logo_path, Inches(0.5), Inches(0.5), width=Inches(1.0))
        except Exception:
            pass

def style_title(shape):
    tf = shape.text_frame
    p = tf.paragraphs[0]
    p.font.color.rgb = COLOR_ACCENT
    p.font.bold = True
    p.font.name = FONT_AR
    p.alignment = PP_ALIGN.RIGHT
    apply_font_to_paragraph(p, size_pt=32, color=COLOR_ACCENT, bold=True)

def style_body(shape, font_size=18):
    tf = shape.text_frame
    for p in tf.paragraphs:
        p.font.color.rgb = COLOR_TEXT
        p.font.size = Pt(font_size)
        p.font.name = FONT_AR
        p.alignment = PP_ALIGN.RIGHT

def add_footer(slide):
    left = Inches(0.5)
    top = Inches(7.0)
    width = Inches(9.0)
    height = Inches(0.5)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"{PROJECT_TITLE} | {PRESENTER_NAME}"
    p.font.color.rgb = COLOR_GRAY
    p.font.size = Pt(10)
    p.alignment = PP_ALIGN.CENTER

def create_slide(prs, title_text, content_text=None, image_path=None):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    set_slide_background(slide)
    add_logo(slide)
    add_footer(slide)

    title = slide.shapes.title
    title.text = title_text
    style_title(title)

    if content_text:
        body = slide.placeholders[1]
        tf = body.text_frame
        tf.text = ''
        lines = [ln.rstrip() for ln in content_text.splitlines() if ln.strip()]
        first = True
        for ln in lines:
            if first:
                p = tf.paragraphs[0]
                p.text = ln
                p.level = 0
                p.font.size = Pt(18)
                p.font.color.rgb = COLOR_TEXT
                p.font.name = FONT_AR
                p.alignment = PP_ALIGN.RIGHT
                apply_font_to_paragraph(p, size_pt=18, color=COLOR_TEXT)
                first = False
            else:
                p = tf.add_paragraph()
                p.text = ln
                p.level = 0
                p.font.size = Pt(18)
                p.font.color.rgb = COLOR_TEXT
                p.font.name = FONT_AR
                p.alignment = PP_ALIGN.RIGHT
                apply_font_to_paragraph(p, size_pt=18, color=COLOR_TEXT)

        if image_path and os.path.exists(image_path):
            try:
                pic = slide.shapes.add_picture(image_path, Inches(5.5), Inches(2.0), height=Inches(4.0))
                pic_left = pic.left
                pic_top = pic.top + pic.height + Pt(6)
                caption_box = slide.shapes.add_textbox(pic_left, pic_top, pic.width, Pt(30))
                ct = caption_box.text_frame
                ct.text = ""
                cp = ct.paragraphs[0]
                cp.text = "شكل: وصف موجز"
                cp.font.size = Pt(12)
                cp.font.color.rgb = COLOR_SUBTITLE
                cp.alignment = PP_ALIGN.CENTER
            except Exception:
                pass

    elif image_path and os.path.exists(image_path):
        try:
            pic = slide.shapes.add_picture(image_path, Inches(1.5), Inches(2.0), width=Inches(7.0))
            caption_box = slide.shapes.add_textbox(pic.left, pic.top + pic.height + Pt(6), pic.width, Pt(30))
            ct = caption_box.text_frame
            ct.text = "شكل: وصف موجز"
            cp = ct.paragraphs[0]
            cp.font.size = Pt(12)
            cp.font.color.rgb = COLOR_SUBTITLE
            cp.alignment = PP_ALIGN.CENTER
        except Exception:
            pass

    return slide

def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Title Slide
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    set_slide_background(slide)
    add_logo(slide)

    title = slide.shapes.title
    title.text = PROJECT_TITLE
    title.text_frame.paragraphs[0].font.color.rgb = COLOR_ACCENT
    title.text_frame.paragraphs[0].font.size = Pt(44)
    title.text_frame.paragraphs[0].font.bold = True
    title.text_frame.paragraphs[0].font.name = FONT_AR

    subtitle = slide.placeholders[1]
    tf = subtitle.text_frame
    tf.clear() if hasattr(tf, 'clear') else None
    p = tf.paragraphs[0]
    p.text = PROJECT_SUBTITLE
    p.font.size = Pt(20)
    p.font.color.rgb = COLOR_TEXT
    p.font.name = FONT_AR
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = f"المحاضر: {PRESENTER_NAME}"
    p2.font.size = Pt(16)
    p2.font.color.rgb = COLOR_SUBTITLE
    p2.font.name = FONT_AR
    p2.alignment = PP_ALIGN.CENTER

    # Re-split long content across multiple slides for readability (keep all text intact)
    # Slide 1A: مقدمة ولماذا منعطف تاريخي
    content1a = (
        "1) لماذا نحن أمام منعطف تاريخي؟\n"
        "نقف اليوم أمام تحوّل بنيوي لا يُشبه “موجة أزمة عابرة”٬ فالسنوات الخمس القادمة (2026–2030) مرشّحة أن تكون مرحلة إعادة تشكيل للنظام الإنساني في الشرق الأوسط وشمال أفريقيا، نتيجة تقاطع أربع قِوى كبرى:"
    )
    create_slide(prs, "لماذا نحن أمام منعطف تاريخي؟ — مقدمة", content1a)

    # Slide 1B: القوى الأربع (جزء 1)
    content1b = (
        "ندرة التمويل التقليدي وتراجع المساعدات الرسمية.\n"
        "صراعات ممتدة بلا حلول سياسية قريبة."
    )
    create_slide(prs, "لماذا نحن أمام منعطف تاريخي؟ — القوى (1/2)", content1b)

    # Slide 1C: القوى الأربع (جزء 2) + التحول الرقمي
    content1c = (
        "تسارع المناخ كمضاعف للأزمات (غذاء/ماء/نزوح).\n"
        "تحول رقمي قسري: كفاءة أكبر٬ ومخاطر سيادة بيانات أعلى."
    )
    create_slide(prs, "لماذا نحن أمام منعطف تاريخي؟ — القوى (2/2)", content1c)

    # Slide 1D: الفكرة المحورية والفرصة
    content1d = (
        "الفكرة المحورية: النموذج التقليدي للمساعدات (تمويل غربي → وكالات/منظمات دولية كبرى → سلاسل تنفيذ طويلة) يتجه إلى التقليص أو الانهيار الجزئي.\n"
        "في المقابل، تبرز فرصة تاريخية لصعود نموذج إقليمي–محلي يقوده التمويل الاجتماعي الإسلامي الرقمي، والتحالفات الوطنية، والشبكات المرنة."
    )
    create_slide(prs, "لماذا نحن أمام منعطف تاريخي؟ — الفكرة المحورية", content1d)

    # Context slides (split)
    content2a = (
        "2) السياق الكلي 2026–2030: العالم الذي ستعمل فيه المنظمات\n"
        "2.1 عالم بلا قيادة: تراجع النظام متعدد الأطراف\n"
        "لم يعد النظام الدولي قادرًا على فرض حلول أو ضمان وصول المساعدات كما في السابق٬ وتتراجع “المسؤولية العالمية” لصالح أولويات داخلية لدى المانحين التقليديين (هجرة، دفاع، اقتصاد)."
    )
    create_slide(prs, "السياق الكلي — 2.1", content2a)

    content2b = (
        "2.2 اقتصاديات الندرة: التضخم، انهيار العملات، والعقوبات\n"
        "في سوريا/لبنان/اليمن٬ تتآكل القدرة الشرائية وترتفع تكلفة السلة الإغاثية، فتقلّ تغطية الميزانيات لنفس عدد المستفيدين."
    )
    create_slide(prs, "السياق الكلي — 2.2", content2b)

    content2c = (
        "2.3 “الجرف المالي”: أزمة تمويل وجودية\n"
        "المنظومة الإنسانية تدخل مرحلة عجز هيكلي: تمويل أقل، واحتياجات أعلى، ووكالات دولية مضطرة لتقليص برامج حيوية (غذاء/صحة/حماية)."
    )
    create_slide(prs, "السياق الكلي — 2.3", content2c)

    # المحركات الخمسة — تقسيم إلى عدة شرائح
    create_slide(prs, "المحركات الخمسة — مقدمة", "3) المحركات الخمسة التي ستحدد مستقبل القطاع (2026–2030)")

    content3_1 = (
        "المحرك 1: صعود التمويل الاجتماعي الإسلامي كبديل استراتيجي\n"
        "لم يعد التمويل الإسلامي (زكاة/صدقات/وقف) مجرد رافد مكمّل، بل مرشح ليكون العمود الفقري لتمويل الاستجابة في الشرق الأوسط.\n"
        "الانتقال من العشوائية إلى المأسسة والرقمنة: منتجات وقفية مستدامة، أدوات تمويل مبتكرة، وصياغة هندسة تشغيلية."
    )
    create_slide(prs, "المحرك 1: التمويل الاجتماعي الإسلامي", content3_1)

    content3_2 = (
        "المحرك 2: التكنولوجيا.. سلاح ذو حدين\n"
        "الهويات الرقمية، العملات المستقرة/البلوكشين، والذكاء الاصطناعي؛ فرص ومخاطر."
    )
    create_slide(prs, "المحرك 2: التكنولوجيا", content3_2)

    content3_3 = (
        "المحرك 3: “التوطين” لم يعد شعارًا٬ بل ضرورة بقاء\n"
        "التمويل المباشر للمحليين ضعيف؛ واقع يتطلب ائتلافات وطنية وأنظمة امتثال."
    )
    create_slide(prs, "المحرك 3: التوطين", content3_3)

    content3_4 = (
        "المحرك 4: المناخ كمضاعف للأزمات لا كملف منفصل\n"
        "دمج حلول حصاد مائي، طاقة شمسية، وزراعة متجددة ضمن المشاريع."
    )
    create_slide(prs, "المحرك 4: المناخ", content3_4)

    content3_5 = (
        "المحرك 5: انكماش الحيز الإنساني و“إزالة المخاطر” البنكية\n"
        "الحاجة لدبلوماسية مالية، حلول امتثال، وقنوات آمنة."
    )
    create_slide(prs, "المحرك 5: المخاطر البنكية", content3_5)

    # بؤر الضغط — مفصّلة
    content4a = (
        "4) أين ستكون بؤر الضغط الأكبر في المنطقة؟\n"
        "فلسطين (غزة/الضفة): خطر الانهيار الشامل\n"
    )
    create_slide(prs, "بؤر الضغط — فلسطين", content4a)

    content4b = (
        "سوريا: تعافٍ مبكر \"مجزّأ\"\n"
        "لا إعادة إعمار شاملة دون حل سياسي؛ المتوقع مشاريع صغيرة: مياه/طاقة شمسية/مخابز/سبل عيش.\n"
    )
    create_slide(prs, "بؤر الضغط — سوريا", content4b)

    content4c = (
        "اليمن: هشاشة مزمنة\n"
        "حتى مع هدوء نسبي، المياه والألغام والتشظي الإداري يبقون الأزمة مفتوحة.\n"
    )
    create_slide(prs, "بؤر الضغط — اليمن", content4c)

    # السيناريوهات
    content5a = (
        "5) السيناريوهات الثلاثة (2026–2030): كيف نستعد بدل أن نتفاجأ؟\n"
        "السيناريو 1: الانكماش والتشظي\n"
    )
    create_slide(prs, "السيناريوهات — 1", content5a)

    content5b = (
        "السيناريو 2: النهضة المحلية الرقمية\n"
        "السيناريو 3: الاستقرار المشروط\n"
        "قاعدة ذهبية: لا تبنوا استراتيجيتكم على سيناريو واحد؛ ابنوا \"محرّك بقاء\" يعمل في أسوأ الحالات."
    )
    create_slide(prs, "السيناريوهات — 2", content5b)

    # خارطة طريق 2030 — مقسمة
    content6_1 = (
        "6) خارطة طريق 2030: من “منفّذ تابع” إلى “شريك قائد”\n"
        "أولاً: السيادة المالية (Financial Sovereignty)\n"
        "مأسسة التمويل الإسلامي، بناء أوقاف/محافظ استثمارية، رقمنة الزكاة."
    )
    create_slide(prs, "خارطة طريق 2030 — السيادة المالية", content6_1)

    content6_2 = (
        "ثانياً: بنية مؤسسية رقمية (Digital Infrastructure)\n"
        "تتبع التبرعات، خطة بديلة للتحويلات، سيادة البيانات."
    )
    create_slide(prs, "خارطة طريق 2030 — البنية الرقمية", content6_2)

    content6_3 = (
        "ثالثاً: التوطين الحقيقي (Localization)\n"
        "ائتلافات وطنية، امتثال، إدارة مخاطر."
    )
    create_slide(prs, "خارطة طريق 2030 — التوطين", content6_3)

    content6_4 = (
        "رابعاً: دمج المناخ في جوهر المشاريع\n"
        "طاقة شمسية، حصاد مائي، زراعة متجددة."
    )
    create_slide(prs, "خارطة طريق 2030 — المناخ", content6_4)

    content6_5 = (
        "خامساً: الاستجابة المتكاملة والمرنة\n"
        "الانتقال من إغاثة فقط إلى تعافٍ مبكر وسبل عيش."
    )
    create_slide(prs, "خارطة طريق 2030 — الاستجابة المتكاملة", content6_5)

    # خاتمة وإضافات
    content7 = (
        "7) خاتمة: الرسالة التي يجب أن يتذكرها الجمهور\n"
        "المرحلة القادمة هي مرحلة \"البقاء للأكثر تكيفاً\".\n"
        "المنظمات التي تبني أصولًا وقفية، تمتلك بياناتها، تتبنّى التكنولوجيا بشفافية، وتؤسس تحالفات وقدرات امتثال، هي التي ستقود المشهد بحلول 2030."
    )
    create_slide(prs, "خاتمة", content7)

    content8 = (
        "8) إضافات للعرض:\n"
        "3 أسئلة نقاش\n"
        "ما الحد الأدنى من “السيادة المالية” الذي يجعل المنظمة مستقلة في قرارها؟\n"
        "كيف نوازن بين كفاءة التكنولوجيا وحق المستفيد في الخصوصية؟\n"
        "ما الذي يمنع قيام ائتلافات وطنية قوية اليوم: المنافسة أم غياب الحوكمة أم نقص الامتثال؟\n\n"
        "أدهم أبو سلمية\n"
        "المساعدات تتراجع٬ لكن موارد المنطقة الذاتية لم تُفَعَّل بعد. 2030 لن يكافئ الأكثر عاطفة، بل الأكثر قدرةً على بناء نظام تمويل وبيانات وشراكات صامدة."
    )
    create_slide(prs, "إضافات للعرض", content8)

    prs.save(FILENAME)
    print(f"Presentation saved successfully: {FILENAME}")

if __name__ == "__main__":
    main()
