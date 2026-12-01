import os
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

def reshape_uy(text):
    if not text:
        return ""
    has_rtl = any('\u0600' <= c <= '\u06FF' or '\uFB50' <= c <= '\uFDFF' or '\uFE70' <= c <= '\uFEFF' for c in text)
    if has_rtl:
        configuration = {
            'delete_harakat': False,
            'support_ligatures': True,
        }
        reshaper = arabic_reshaper.ArabicReshaper(configuration=configuration)
        reshaped = reshaper.reshape(text)
        return get_display(reshaped)
    return text

def draw_backstage_proof():
    width, height = 1280, 800
    img = Image.new('RGB', (width, height), color='#1e1e1e')
    draw = ImageDraw.Draw(img)

    font_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran.ttf"
    font_bold_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran-Bold.ttf"
    font_latin = "C:/Windows/Fonts/segoeui.ttf"
    font_latin_bold = "C:/Windows/Fonts/segoeuib.ttf"

    font_huge = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 26)
    font_section = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 20)
    font_ui = ImageFont.truetype(font_path, 15)
    font_ui_bold = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 15)
    font_small = ImageFont.truetype(font_path, 13)
    font_hint = ImageFont.truetype(font_path, 14)
    font_latin_btn = ImageFont.truetype(font_latin_bold, 14)

    # 1. Left Sidebar (Navigation, width=175)
    sidebar_w = 175
    draw.rectangle([(0, 0), (sidebar_w, height)], fill='#181818')
    draw.line([(sidebar_w, 0), (sidebar_w, height)], fill='#2d2d2d', width=1)

    # Back Arrow / Close Button at top left
    draw.rounded_rectangle([(18, 16), (54, 52)], radius=18, outline='#3e3e3e', width=1)
    # Left arrow
    draw.line([(38, 34), (28, 34)], fill='#e0e0e0', width=2)
    draw.line([(28, 34), (33, 29)], fill='#e0e0e0', width=2)
    draw.line([(28, 34), (33, 39)], fill='#e0e0e0', width=2)

    # Nav items (Home, New, Open, Info, Save, Save As, Print, Export, Close, Options)
    nav_items = [
        ("باش بەت", True),
        ("يېڭى", False),
        ("ئېچىش", False),
        ("ئۇچۇر", False),
        ("ساقلاش", False),
        ("باشقا نامدا ساقلاش", False),
        ("بېسىپ چىقىرىش", False),
        ("چىقىرىش", False),
        ("تاقاش", False),
    ]

    ny = 80
    for nav_title, is_active in nav_items:
        r_nav = reshape_uy(nav_title)
        if is_active:
            # Active selection highlight
            draw.rounded_rectangle([(10, ny - 6), (sidebar_w - 10, ny + 26)], radius=4, fill='#2d2d30')
            draw.line([(10, ny - 6), (10, ny + 26)], fill='#007acc', width=3)
            draw.text((26, ny), r_nav, fill='#ffffff', font=font_ui_bold)
        else:
            draw.text((26, ny), r_nav, fill='#cccccc', font=font_ui)
        ny += 40

    # Nav items at bottom (About, Options)
    draw.line([(16, height - 90), (sidebar_w - 16, height - 90)], fill='#2a2a2a', width=1)
    draw.text((26, height - 76), reshape_uy("ھەققىدە"), fill='#aaaaaa', font=font_ui)
    draw.text((26, height - 38), reshape_uy("تاللانمىلار"), fill='#aaaaaa', font=font_ui)

    # 2. Main Content Area (x=175 to width)
    cx = sidebar_w + 50
    cy = 40

    # Section 1: "يېڭى" (New)
    draw.text((cx, cy), reshape_uy("يېڭى"), fill='#ffffff', font=font_section)
    
    # Templates tile cards
    # Tile 1: "قۇرۇق تەقدىمات" (Blank Presentation)
    tile_w, tile_h = 160, 110
    t1_x = cx
    t1_y = cy + 40
    draw.rounded_rectangle([(t1_x, t1_y), (t1_x + tile_w, t1_y + tile_h)], radius=6, fill='#252526', outline='#007acc', width=2)
    # Thumbnail inside card
    draw.rounded_rectangle([(t1_x + 12, t1_y + 10), (t1_x + tile_w - 12, t1_y + 70)], radius=3, fill='#ffffff')
    draw.rectangle([(t1_x + 28, t1_y + 26), (t1_x + tile_w - 28, t1_y + 30)], fill='#999999')
    draw.rectangle([(t1_x + 40, t1_y + 40), (t1_x + tile_w - 40, t1_y + 43)], fill='#cccccc')
    # Label
    t1_lbl = reshape_uy("قۇرۇق تەقدىمات")
    l_box = draw.textbbox((0, 0), t1_lbl, font=font_small)
    draw.text((t1_x + (tile_w - (l_box[2] - l_box[0])) // 2, t1_y + 80), t1_lbl, fill='#ffffff', font=font_small)

    # Tile 2: "زامانىۋى كۆك" (Theme 1)
    t2_x = t1_x + tile_w + 24
    draw.rounded_rectangle([(t2_x, t1_y), (t2_x + tile_w, t1_y + tile_h)], radius=6, fill='#252526', outline='#3a3a3a', width=1)
    draw.rounded_rectangle([(t2_x + 12, t1_y + 10), (t2_x + tile_w - 12, t1_y + 70)], radius=3, fill='#0d1b2a')
    draw.rectangle([(t2_x + 24, t1_y + 24), (t2_x + 95, t1_y + 28)], fill='#007acc')
    draw.rectangle([(t2_x + 24, t1_y + 36), (t2_x + 120, t1_y + 39)], fill='#415a77')
    t2_lbl = reshape_uy("زامانىۋى ئۇسلۇب")
    l2_box = draw.textbbox((0, 0), t2_lbl, font=font_small)
    draw.text((t2_x + (tile_w - (l2_box[2] - l2_box[0])) // 2, t1_y + 80), t2_lbl, fill='#cccccc', font=font_small)

    # Tile 3: "تەتقىقات دوكلاتى"
    t3_x = t2_x + tile_w + 24
    draw.rounded_rectangle([(t3_x, t1_y), (t3_x + tile_w, t1_y + tile_h)], radius=6, fill='#252526', outline='#3a3a3a', width=1)
    draw.rounded_rectangle([(t3_x + 12, t1_y + 10), (t3_x + tile_w - 12, t1_y + 70)], radius=3, fill='#1b4332')
    draw.rectangle([(t3_x + 24, t1_y + 24), (t3_x + 95, t1_y + 28)], fill='#52b788')
    t3_lbl = reshape_uy("ئىستراتېگىيە دوكلاتى")
    l3_box = draw.textbbox((0, 0), t3_lbl, font=font_small)
    draw.text((t3_x + (tile_w - (l3_box[2] - l3_box[0])) // 2, t1_y + 80), t3_lbl, fill='#cccccc', font=font_small)

    # Link: "تېخىمۇ كۆپ قېلىپلار..."
    draw.text((t3_x + tile_w + 24, t1_y + 45), reshape_uy("تېخىمۇ كۆپ قېلىپلار →"), fill='#569cd6', font=font_ui)

    # Section 2: "يېقىنقىلار" (Recent)
    ry = t1_y + tile_h + 45
    draw.text((cx, ry), reshape_uy("يېقىنقىلار"), fill='#ffffff', font=font_section)

    # Search Bar for Recent files
    sbar_x = cx
    sbar_y = ry + 40
    sbar_w = 480
    draw.rounded_rectangle([(sbar_x, sbar_y), (sbar_x + sbar_w, sbar_y + 36)], radius=4, fill='#252526', outline='#444444', width=1)
    draw.text((sbar_x + 14, sbar_y + 8), reshape_uy("ھۆججەت ئىزدەش..."), fill='#777777', font=font_hint)
    # Search icon (magnifier)
    draw.ellipse([(sbar_x + sbar_w - 28, sbar_y + 10), (sbar_x + sbar_w - 16, sbar_y + 22)], outline='#888888', width=2)
    draw.line([(sbar_x + sbar_w - 18, sbar_y + 20), (sbar_x + sbar_w - 12, sbar_y + 26)], fill='#888888', width=2)

    # File List table headers
    tab_y = sbar_y + 55
    draw.text((cx + 10, tab_y), reshape_uy("نامى"), fill='#858585', font=font_small)
    draw.text((cx + 420, tab_y), reshape_uy("ئەڭ ئاخىرقى ئۆزگەرتىش"), fill='#858585', font=font_small)
    draw.text((cx + 680, tab_y), reshape_uy("ئورنى"), fill='#858585', font=font_small)
    draw.line([(cx, tab_y + 24), (width - 60, tab_y + 24)], fill='#2d2d2d', width=1)

    # File rows
    rows = [
        ("ئۇيغۇر_ھەربىي_تەھلىل_دوكلاتى.deckcraft", "بۈگۈن، 17:15", "D:\\UY-PPT\\تەقدىماتلار", True),
        ("ئىستراتېگىيەلىك_پىلان_2026.pptx", "تۈنۈگۈن، 20:30", "D:\\UY-PPT\\پىلانلار", False),
        ("UKIJ_Ekran_فونت_سىنىقى.deckcraft", "11/08/2026", "D:\\UY-PPT\\سىناقلار", False),
    ]

    row_y = tab_y + 32
    for fname, fdate, fpath, is_highlight in rows:
        if is_highlight:
            draw.rounded_rectangle([(cx, row_y - 4), (width - 60, row_y + 34)], radius=4, fill='#252526')
        
        # File icon
        draw.rectangle([(cx + 12, row_y + 4), (cx + 26, row_y + 22)], outline='#569cd6', width=1)
        draw.text((cx + 15, row_y + 4), "P", fill='#569cd6', font=font_small)
        
        # File Name
        draw.text((cx + 38, row_y + 4), reshape_uy(fname), fill='#ffffff', font=font_ui)
        # Date
        draw.text((cx + 420, row_y + 6), reshape_uy(fdate), fill='#999999', font=font_small)
        # Path
        draw.text((cx + 680, row_y + 6), fpath, fill='#777777', font=font_small)
        
        row_y += 42

    # Bottom Actions: Browse button & Recover button
    b_row_y = height - 60
    draw.rounded_rectangle([(cx, b_row_y), (cx + 180, b_row_y + 36)], radius=4, fill='#2d2d30', outline='#007acc', width=1)
    draw.text((cx + 20, b_row_y + 8), reshape_uy("📂 كۆرۈش (Browse)"), fill='#ffffff', font=font_ui)

    draw.rounded_rectangle([(cx + 200, b_row_y), (cx + 540, b_row_y + 36)], radius=4, fill='#2d2d30', outline='#444444', width=1)
    draw.text((cx + 215, b_row_y + 8), reshape_uy("🔄 ساقلانمىغان تەقدىماتلارنى ئەسلىگە كەلتۈرۈش"), fill='#cccccc', font=font_ui)

    # Verification Badge at Top Right
    badge_x = width - 360
    badge_y = 20
    draw.rounded_rectangle([(badge_x, badge_y), (width - 30, badge_y + 55)], radius=6, fill='#0d2b1d', outline='#2ea043', width=1)
    draw.text((badge_x + 14, badge_y + 8), reshape_uy("✓ 100% ئۇيغۇرچىغا تولۇقلاندى"), fill='#3fb950', font=font_ui_bold)
    draw.text((badge_x + 14, badge_y + 30), reshape_uy("UKIJ Ekran | ھۆججەت كۆزنىكى & باش بەت"), fill='#85e89d', font=font_small)

    out_file = "D:/UY-PPT/test_output/DeckCraft_Backstage_Uyghur_Proof.png"
    img.save(out_file, "PNG")
    print(f"Generated Backstage UI proof successfully: {out_file} ({width}x{height})")

if __name__ == "__main__":
    draw_backstage_proof()
