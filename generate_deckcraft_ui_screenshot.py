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

def draw_globe_icon(draw, x, y, size=14, color='#569cd6'):
    # Vector globe icon
    draw.ellipse([(x, y), (x + size, y + size)], outline=color, width=1)
    draw.ellipse([(x + 3, y), (x + size - 3, y + size)], outline=color, width=1)
    draw.line([(x, y + size // 2), (x + size, y + size // 2)], fill=color, width=1)

def draw_plus_icon(draw, x, y, size=12, color='#ffffff'):
    half = size // 2
    draw.line([(x + half, y), (x + half, y + size)], fill=color, width=2)
    draw.line([(x, y + half), (x + size, y + half)], fill=color, width=2)

def draw_paste_icon(draw, x, y, color='#e0e0e0'):
    # Clipboard shape
    draw.rectangle([(x + 2, y + 4), (x + 18, y + 24)], outline=color, width=1)
    draw.rectangle([(x + 6, y + 1), (x + 14, y + 5)], fill=color)
    draw.line([(x + 5, y + 10), (x + 15, y + 10)], fill=color, width=1)
    draw.line([(x + 5, y + 14), (x + 15, y + 14)], fill=color, width=1)
    draw.line([(x + 5, y + 18), (x + 12, y + 18)], fill=color, width=1)

def create_deckcraft_ui():
    width, height = 1440, 900
    img = Image.new('RGB', (width, height), color='#1e1e1e')
    draw = ImageDraw.Draw(img)

    font_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran.ttf"
    font_bold_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran-Bold.ttf"
    font_latin = "C:/Windows/Fonts/segoeui.ttf"
    font_latin_bold = "C:/Windows/Fonts/segoeuib.ttf"
    
    font_title = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 28)
    font_sub = ImageFont.truetype(font_path, 16)
    font_body = ImageFont.truetype(font_path, 14)
    font_small = ImageFont.truetype(font_path, 12)
    font_ui_bold = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 13)
    font_ui = ImageFont.truetype(font_path, 13)
    font_latin_ui = ImageFont.truetype(font_latin, 13)
    font_latin_bold_ui = ImageFont.truetype(font_latin_bold, 13)

    # 1. Title bar (height 40px)
    draw.rectangle([(0, 0), (width, 40)], fill='#252526')
    draw.line([(0, 40), (width, 40)], fill='#333333', width=1)
    
    # Title bar - Window icon & App title & doc name
    draw.text((20, 10), "DeckCraft", fill='#ffffff', font=font_latin_bold_ui)
    draw.text((88, 10), "—", fill='#666666', font=font_latin_ui)
    doc_title = reshape_uy("تەقدىمات1.deckcraft (ساقلانغان)")
    draw.text((105, 10), doc_title, fill='#d4d4d4', font=font_ui)
    
    # Title bar - Window controls (Right side)
    win_btns = [("✕", width - 35), ("□", width - 75), ("—", width - 115)]
    for btn_text, bx in win_btns:
        draw.text((bx, 10), btn_text, fill='#a0a0a0', font=font_latin_bold_ui)
        
    # Title bar - Language Switcher Dropdown (Top Right)
    lang_btn_x = width - 330
    lang_btn_w = 190
    draw.rounded_rectangle([(lang_btn_x, 6), (lang_btn_x + lang_btn_w, 34)], radius=4, fill='#2d2d30', outline='#007acc', width=1)
    draw_globe_icon(draw, lang_btn_x + 12, 13, size=14, color='#569cd6')
    lang_label = reshape_uy("ئۇيغۇرچە")
    draw.text((lang_btn_x + 35, 9), lang_label, fill='#569cd6', font=font_ui_bold)
    draw.text((lang_btn_x + lang_btn_w - 22, 9), "▼", fill='#569cd6', font=font_latin_ui)

    # 2. Ribbon Tabs bar (height 36px, y=41 to 77)
    draw.rectangle([(0, 41), (width, 77)], fill='#2b2b2b')
    draw.line([(0, 77), (width, 77)], fill='#3c3c3c', width=1)
    
    tabs = [
        ("ھۆججەت", False),
        ("باش بەت", True),     # Active tab
        ("قىستۇرۇش", False),
        ("سىزىش", False),
        ("لايىھە", False),
        ("ئۆتۈش تەسىراتى", False),
        ("ھەرىكەت تەسىراتى", False),
        ("كۆرسىتىش", False),
        ("تەكشۈرۈش", False),
        ("كۆرۈنۈش", False)
    ]
    
    tx = 20
    for tab_name, is_active in tabs:
        reshaped_tab = reshape_uy(tab_name)
        bbox = draw.textbbox((0, 0), reshaped_tab, font=font_ui)
        tw = bbox[2] - bbox[0] + 28
        
        if is_active:
            draw.rectangle([(tx, 45), (tx + tw, 77)], fill='#383838')
            draw.line([(tx, 76), (tx + tw, 76)], fill='#007acc', width=2)
            draw.text((tx + 14, 52), reshaped_tab, fill='#ffffff', font=font_ui_bold)
        else:
            draw.text((tx + 14, 52), reshaped_tab, fill='#cccccc', font=font_ui)
        tx += tw + 4

    # 3. Ribbon Command Surface (height 94px, y=78 to 172)
    draw.rectangle([(0, 78), (width, 172)], fill='#333333')
    draw.line([(0, 172), (width, 172)], fill='#252526', width=1)
    
    sections = [
        ("چاپلاش تاختىسى", 140),
        ("سىلايد", 130),
        ("خەت نۇسخىسى", 240),
        ("ئابزاس (RTL)", 190),
        ("سىزىش ۋە شەكىل", 210),
        ("تەھرىرلەش", 120)
    ]
    
    sx = 15
    for sec_title, sw in sections:
        draw.line([(sx + sw, 84), (sx + sw, 160)], fill='#444444', width=1)
        st = reshape_uy(sec_title)
        s_bbox = draw.textbbox((0, 0), st, font=font_small)
        stw = s_bbox[2] - s_bbox[0]
        draw.text((sx + (sw - stw) // 2, 153), st, fill='#8e8e8e', font=font_small)
        
        if sec_title == "چاپلاش تاختىسى":
            # Big Paste button
            draw.rounded_rectangle([(sx + 8, 86), (sx + 65, 146)], radius=4, fill='#3c3c3c', outline='#4a4a4a')
            draw_paste_icon(draw, sx + 27, 92, color='#569cd6')
            draw.text((sx + 15, 124), reshape_uy("چاپلاش"), fill='#ffffff', font=font_small)
            # Small Cut & Copy
            draw.rounded_rectangle([(sx + 72, 86), (sx + 132, 114)], radius=3, fill='#3a3a3a')
            draw.text((sx + 76, 92), reshape_uy("كېسىش"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(sx + 72, 118), (sx + 132, 146)], radius=3, fill='#3a3a3a')
            draw.text((sx + 76, 124), reshape_uy("كۆچۈرۈش"), fill='#cccccc', font=font_small)
            
        elif sec_title == "سىلايد":
            # Big New Slide button
            draw.rounded_rectangle([(sx + 8, 86), (sx + 65, 146)], radius=4, fill='#007acc', outline='#2997ff')
            draw_plus_icon(draw, sx + 27, 96, size=18, color='#ffffff')
            draw.text((sx + 10, 124), reshape_uy("يېڭى سىلايد"), fill='#ffffff', font=font_small)
            # Layout button
            draw.rounded_rectangle([(sx + 72, 86), (sx + 125, 146)], radius=3, fill='#3a3a3a')
            draw.rectangle([(sx + 87, 96), (sx + 109, 114)], outline='#569cd6', width=1)
            draw.text((sx + 76, 124), reshape_uy("لايىھە"), fill='#cccccc', font=font_small)
            
        elif sec_title == "خەت نۇسخىسى":
            # Font family dropdown
            draw.rounded_rectangle([(sx + 8, 86), (sx + 155, 112)], radius=3, fill='#252526', outline='#555555')
            draw.text((sx + 16, 91), "UKIJ Ekran", fill='#ffffff', font=font_latin_bold_ui)
            draw.text((sx + 138, 91), "▼", fill='#aaaaaa', font=font_latin_ui)
            # Font size dropdown
            draw.rounded_rectangle([(sx + 162, 86), (sx + 225, 112)], radius=3, fill='#252526', outline='#555555')
            draw.text((sx + 172, 91), "28  ▼", fill='#ffffff', font=font_latin_ui)
            # Formatting buttons
            draw.rounded_rectangle([(sx + 8, 118), (sx + 45, 144)], radius=3, fill='#3a3a3a', outline='#4a4a4a')
            draw.text((sx + 15, 123), "توم", fill='#ffffff', font=font_ui_bold)
            draw.rounded_rectangle([(sx + 50, 118), (sx + 95, 144)], radius=3, fill='#3a3a3a', outline='#4a4a4a')
            draw.text((sx + 56, 123), reshape_uy("يانتۇ"), fill='#dddddd', font=font_small)
            draw.rounded_rectangle([(sx + 100, 118), (sx + 175, 144)], radius=3, fill='#3a3a3a', outline='#4a4a4a')
            draw.text((sx + 106, 123), reshape_uy("ئاستى سىزىق"), fill='#dddddd', font=font_small)
            draw.rounded_rectangle([(sx + 180, 118), (sx + 225, 144)], radius=3, fill='#3a3a3a', outline='#4a4a4a')
            draw.text((sx + 192, 123), "A", fill='#e63946', font=font_latin_bold_ui)

        elif sec_title == "ئابزاس (RTL)":
            align_btns = [("ئوڭغا (RTL)", 75), ("ئوتتۇرىغا", 55), ("سولغا", 45)]
            bx = sx + 8
            for abname, abw in align_btns:
                is_rtl = "RTL" in abname
                draw.rounded_rectangle([(bx, 86), (bx + abw, 112)], radius=3, fill='#094771' if is_rtl else '#3a3a3a', outline='#007acc' if is_rtl else '#4a4a4a')
                draw.text((bx + 6, 91), reshape_uy(abname), fill='#ffffff' if is_rtl else '#cccccc', font=font_small)
                bx += abw + 6
            # Bullets and spacing
            draw.rounded_rectangle([(sx + 8, 118), (sx + 85, 144)], radius=3, fill='#3a3a3a')
            draw.text((sx + 14, 123), reshape_uy("تىزىملىك"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(sx + 92, 118), (sx + 175, 144)], radius=3, fill='#3a3a3a')
            draw.text((sx + 98, 123), reshape_uy("قۇر ئارىلىقى"), fill='#cccccc', font=font_small)

        elif sec_title == "سىزىش ۋە شەكىل":
            shapes = [("تېكىست", 50), ("شەكىللەر", 55), ("رەسىم", 45), ("جەدۋەل", 45)]
            bx = sx + 8
            for sname, sbw in shapes:
                draw.rounded_rectangle([(bx, 86), (bx + sbw, 112)], radius=3, fill='#3a3a3a')
                draw.text((bx + 6, 91), reshape_uy(sname), fill='#cccccc', font=font_small)
                bx += sbw + 5
            draw.rounded_rectangle([(sx + 8, 118), (sx + 100, 144)], radius=3, fill='#3a3a3a')
            draw.text((sx + 12, 123), reshape_uy("شەكىل رەڭگى"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(sx + 106, 118), (sx + 200, 144)], radius=3, fill='#3a3a3a')
            draw.text((sx + 112, 123), reshape_uy("شەكىل گىرۋىكى"), fill='#cccccc', font=font_small)

        elif sec_title == "تەھرىرلەش":
            draw.rounded_rectangle([(sx + 8, 86), (sx + 110, 112)], radius=3, fill='#3a3a3a')
            draw.text((sx + 14, 91), reshape_uy("ئىزدەش"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(sx + 8, 118), (sx + 110, 144)], radius=3, fill='#3a3a3a')
            draw.text((sx + 14, 123), reshape_uy("ئالماشتۇرۇش"), fill='#cccccc', font=font_small)
            
        sx += sw + 10

    # 4. Workspace (y=173 to 865)
    # Left Thumbnail Panel (width 220px)
    draw.rectangle([(0, 173), (220, 865)], fill='#252526')
    draw.line([(220, 173), (220, 865)], fill='#333333', width=1)
    
    draw.text((20, 185), reshape_uy("سىلايدلار تىزىملىكى"), fill='#858585', font=font_ui_bold)
    
    # Thumbnail 1 (Active)
    draw.rounded_rectangle([(20, 215), (200, 316)], radius=4, fill='#1e1e1e', outline='#007acc', width=2)
    draw.text((8, 220), "1", fill='#007acc', font=font_latin_bold_ui)
    draw.rounded_rectangle([(30, 225), (190, 305)], radius=2, fill='#0d1b2a')
    draw.rectangle([(40, 240), (140, 245)], fill='#007acc')
    draw.rectangle([(40, 255), (170, 258)], fill='#415a77')
    draw.rectangle([(40, 265), (160, 268)], fill='#415a77')

    # Thumbnail 2
    draw.rounded_rectangle([(20, 335), (200, 436)], radius=4, fill='#1e1e1e', outline='#3a3a3a', width=1)
    draw.text((8, 340), "2", fill='#858585', font=font_latin_ui)
    draw.rounded_rectangle([(30, 345), (190, 425)], radius=2, fill='#161b22')
    draw.rectangle([(40, 360), (120, 364)], fill='#778da9')
    draw.rectangle([(40, 375), (175, 378)], fill='#415a77')

    # Main Editing Canvas Area (x=221 to 1440, y=173 to 865)
    canvas_bg = '#181818'
    draw.rectangle([(221, 173), (width, 865)], fill=canvas_bg)
    
    # Central Slide Sheet (16:9 aspect ratio, 960x540)
    slide_w, slide_h = 960, 540
    slide_x = 221 + (width - 221 - slide_w) // 2
    slide_y = 173 + (865 - 173 - slide_h) // 2
    
    # Slide Drop Shadow
    draw.rectangle([(slide_x + 6, slide_y + 6), (slide_x + slide_w + 6, slide_y + slide_h + 6)], fill='#0a0a0a')
    # Slide Background (Modern Deep Navy Theme)
    draw.rectangle([(slide_x, slide_y), (slide_x + slide_w, slide_y + slide_h)], fill='#0b132b')
    draw.rectangle([(slide_x, slide_y), (slide_x + slide_w, slide_y + slide_h)], outline='#1c2541', width=2)
    
    # Top decorative header line on slide
    draw.rectangle([(slide_x + 60, slide_y + 50), (slide_x + slide_w - 60, slide_y + 54)], fill='#48cae4')
    
    # Slide Main Title in UKIJ Ekran
    slide_title = reshape_uy("DeckCraft ئۇيغۇرچە تەقدىمات لايىھىلەش سىستېمىسى")
    t_bbox = draw.textbbox((0, 0), slide_title, font=font_title)
    t_w = t_bbox[2] - t_bbox[0]
    draw.text((slide_x + (slide_w - t_w) // 2, slide_y + 75), slide_title, fill='#ffffff', font=font_title)
    
    # Slide Subtitle in UKIJ Ekran
    slide_sub = reshape_uy("UKIJ Ekran ئۇيغۇرچە فونتى، ئەرەبچە فونت ۋە تولۇق سىستېما تىلى ئالماشتۇرۇش ئىقتىدارى مۇۋەپپەقىيەتلىك تاماملاندى")
    sub_bbox = draw.textbbox((0, 0), slide_sub, font=font_sub)
    sub_w = sub_bbox[2] - sub_bbox[0]
    draw.text((slide_x + (slide_w - sub_w) // 2, slide_y + 130), slide_sub, fill='#90e0ef', font=font_sub)
    
    # 3 Feature Cards on the Slide
    card_w = 260
    card_h = 240
    card_y = slide_y + 195
    card_spacing = 30
    total_cards_w = 3 * card_w + 2 * card_spacing
    cards_start_x = slide_x + (slide_w - total_cards_w) // 2
    
    card_data = [
        ("3 خىل سىستېما تىلى", "ئۇيغۇرچە، ئەرەبچە ۋە ئىنگلىزچە كۆرۈنمە يۈزنى ئۈستىدىكى تىزىملىكتىن بىر چېكىش بىلەنلا دەرھال ئالماشتۇرغىلى بولىدۇ.", '#1c2541', '#0077b6'),
        ("UKIJ Ekran فونتى", "پۈتۈن ئۇيغۇرچە يېزىق، تىزىملىك، كۇنۇپكا ۋە بەلۋاغلار ئەدەبىي نۇسخىدا كۆركەم، ئۇلانغان ۋە راۋان چىقىدۇ.", '#1c2541', '#0096c7'),
        ("مۇستەقىل .EXE سىستېمىسى", "PowerPoint (.pptx) ۋە PDF بىلەن 100% تولۇق ماسلىشىدۇ، قوشۇمچە قاچىلاشنى تەلەپ قىلمايدۇ.", '#1c2541', '#48cae4')
    ]
    
    for i, (ctitle, cdesc, cbg, cborder) in enumerate(card_data):
        cx = cards_start_x + i * (card_w + card_spacing)
        draw.rounded_rectangle([(cx, card_y), (cx + card_w, card_y + card_h)], radius=8, fill=cbg, outline=cborder, width=2)
        
        # Card Title
        r_ctitle = reshape_uy(ctitle)
        ct_bbox = draw.textbbox((0, 0), r_ctitle, font=font_ui_bold)
        ctw = ct_bbox[2] - ct_bbox[0]
        draw.text((cx + (card_w - ctw) // 2, card_y + 20), r_ctitle, fill='#ffffff', font=font_ui_bold)
        draw.line([(cx + 20, card_y + 50), (cx + card_w - 20, card_y + 50)], fill=cborder, width=1)
        
        # Card Body text (wrapped)
        words = cdesc.split()
        lines = []
        cur_line = []
        for w in words:
            cur_line.append(w)
            test_line = " ".join(cur_line)
            bbox = draw.textbbox((0, 0), reshape_uy(test_line), font=font_small)
            if bbox[2] - bbox[0] > card_w - 36:
                cur_line.pop()
                lines.append(" ".join(cur_line))
                cur_line = [w]
        if cur_line:
            lines.append(" ".join(cur_line))
            
        ly = card_y + 65
        for l in lines:
            rl = reshape_uy(l)
            bbox = draw.textbbox((0, 0), rl, font=font_small)
            lw = bbox[2] - bbox[0]
            draw.text((cx + (card_w - lw) // 2, ly), rl, fill='#caf0f8', font=font_small)
            ly += 22

    # 5. Language Switcher Dropdown Open Overlay (Visual Demonstration)
    pop_w = 190
    pop_h = 105
    pop_x = lang_btn_x
    pop_y = 36
    draw.rounded_rectangle([(pop_x, pop_y), (pop_x + pop_w, pop_y + pop_h)], radius=4, fill='#252526', outline='#007acc', width=1)
    
    menu_items = [
        ("✓ ئۇيغۇرچە (UKIJ)", True),
        ("   العربية (Amiri)", False),
        ("   English", False)
    ]
    my = pop_y + 6
    for item_text, is_selected in menu_items:
        r_item = reshape_uy(item_text)
        if is_selected:
            draw.rectangle([(pop_x + 2, my - 2), (pop_x + pop_w - 2, my + 26)], fill='#094771')
            draw.text((pop_x + 14, my + 2), r_item, fill='#ffffff', font=font_ui_bold)
        else:
            draw.text((pop_x + 14, my + 2), r_item, fill='#cccccc', font=font_ui)
        my += 30

    # 6. Status bar at bottom (height 35px, y=865 to 900)
    draw.rectangle([(0, 865), (width, 900)], fill='#007acc')
    
    # Left status - Slide count
    status_left = reshape_uy("1-تام تەسۋىر، جەمئىي 1")
    draw.text((20, 874), status_left, fill='#ffffff', font=font_ui)
    
    # Center status - Font & Engine status
    status_center = reshape_uy("UKIJ Ekran ئۇيغۇرچە سىستېمىسى تەييار  |  RTL ئوڭدىن سولغا تەڭشەلگەن")
    sc_bbox = draw.textbbox((0, 0), status_center, font=font_ui)
    scw = sc_bbox[2] - sc_bbox[0]
    draw.text(((width - scw) // 2, 874), status_center, fill='#ffffff', font=font_ui)
    
    # Right status - View Modes and Zoom
    zoom_text = "100%   — [  ] +"
    draw.text((width - 150, 874), zoom_text, fill='#ffffff', font=font_latin_ui)

    out_path = "D:/UY-PPT/test_output/DeckCraft_Localized_Uyghur_UI.png"
    img.save(out_path, "PNG")
    print(f"Generated UI proof successfully: {out_path} ({width}x{height})")

if __name__ == "__main__":
    create_deckcraft_ui()
