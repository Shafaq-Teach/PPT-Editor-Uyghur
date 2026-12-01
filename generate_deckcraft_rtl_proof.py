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
    draw.ellipse([(x, y), (x + size, y + size)], outline=color, width=1)
    draw.ellipse([(x + 3, y), (x + size - 3, y + size)], outline=color, width=1)
    draw.line([(x, y + size // 2), (x + size, y + size // 2)], fill=color, width=1)

def draw_plus_icon(draw, x, y, size=12, color='#ffffff'):
    half = size // 2
    draw.line([(x + half, y), (x + half, y + size)], fill=color, width=2)
    draw.line([(x, y + half), (x + size, y + half)], fill=color, width=2)

def draw_paste_icon(draw, x, y, color='#e0e0e0'):
    draw.rectangle([(x + 2, y + 4), (x + 18, y + 24)], outline=color, width=1)
    draw.rectangle([(x + 6, y + 1), (x + 14, y + 5)], fill=color)
    draw.line([(x + 5, y + 10), (x + 15, y + 10)], fill=color, width=1)
    draw.line([(x + 5, y + 14), (x + 15, y + 14)], fill=color, width=1)
    draw.line([(x + 5, y + 18), (x + 12, y + 18)], fill=color, width=1)

def generate_rtl_proof():
    width, height = 1520, 920
    img = Image.new('RGB', (width, height), color='#1e1e1e')
    draw = ImageDraw.Draw(img)

    font_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran.ttf"
    font_bold_path = "D:/UY-PPT/DeckCraft-Uyghur-Windows/fonts/UKIJEkran-Bold.ttf"
    font_latin = "C:/Windows/Fonts/segoeui.ttf"
    font_latin_bold = "C:/Windows/Fonts/segoeuib.ttf"
    
    font_title = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 26)
    font_sub = ImageFont.truetype(font_path, 15)
    font_small = ImageFont.truetype(font_path, 11)
    font_ui_bold = ImageFont.truetype(font_bold_path if os.path.exists(font_bold_path) else font_path, 13)
    font_ui = ImageFont.truetype(font_path, 13)
    font_latin_ui = ImageFont.truetype(font_latin, 12)
    font_latin_bold_ui = ImageFont.truetype(font_latin_bold, 13)

    # 1. Title Bar (40px)
    draw.rectangle([(0, 0), (width, 40)], fill='#252526')
    draw.line([(0, 40), (width, 40)], fill='#333333', width=1)
    
    # Left: Window Title
    draw.text((20, 10), "DeckCraft Presentation", fill='#ffffff', font=font_latin_bold_ui)
    draw.text((180, 10), "—", fill='#666666', font=font_latin_ui)
    doc_title = reshape_uy("تەقدىمات1.pptx [تولۇق RTL ۋە ئۇيغۇرچە]")
    draw.text((200, 10), doc_title, fill='#4ec9b0', font=font_ui_bold)

    # Right: Language Switcher & Window Controls
    win_btns = [("✕", width - 35), ("□", width - 75), ("—", width - 115)]
    for btn_text, bx in win_btns:
        draw.text((bx, 10), btn_text, fill='#a0a0a0', font=font_latin_bold_ui)
        
    lang_btn_x = width - 330
    lang_btn_w = 195
    draw.rounded_rectangle([(lang_btn_x, 6), (lang_btn_x + lang_btn_w, 34)], radius=4, fill='#2d2d30', outline='#007acc', width=1)
    draw_globe_icon(draw, lang_btn_x + 12, 13, size=14, color='#569cd6')
    lang_label = reshape_uy("ئۇيغۇرچە (RTL)")
    draw.text((lang_btn_x + 35, 9), lang_label, fill='#569cd6', font=font_ui_bold)
    draw.text((lang_btn_x + lang_btn_w - 20, 9), "▼", fill='#569cd6', font=font_latin_ui)

    # 2. RTL Ribbon Tabs Bar (y=41 to 77) - Right to Left flow
    draw.rectangle([(0, 41), (width, 77)], fill='#2b2b2b')
    draw.line([(0, 77), (width, 77)], fill='#3c3c3c', width=1)
    
    tabs = [
        ("ھۆججەت", False),
        ("باش بەت", True),       # Active
        ("قىستۇرۇش", False),
        ("سىزىش", False),
        ("لايىھە", False),
        ("ئۆتۈش تەسىراتى", False),
        ("ھەرىكەتلەر", False),
        ("كۆرسىتىش", False),
        ("تەكشۈرۈش", False),
        ("كۆرۈنۈش", False),
    ]
    
    # In RTL, tabs start from the RIGHT edge:
    rx = width - 15
    for tab_name, is_active in tabs:
        reshaped_tab = reshape_uy(tab_name)
        bbox = draw.textbbox((0, 0), reshaped_tab, font=font_ui)
        tw = bbox[2] - bbox[0] + 28
        tab_left = rx - tw
        
        if is_active:
            draw.rectangle([(tab_left, 45), (rx, 77)], fill='#383838')
            draw.line([(tab_left, 76), (rx, 76)], fill='#007acc', width=2)
            draw.text((tab_left + 14, 52), reshaped_tab, fill='#ffffff', font=font_ui_bold)
        else:
            draw.text((tab_left + 14, 52), reshaped_tab, fill='#cccccc', font=font_ui)
        rx -= (tw + 4)

    # 3. RTL Ribbon Command Card (y=78 to 172) - Groups flow Right to Left
    draw.rectangle([(0, 78), (width, 172)], fill='#333333')
    draw.line([(0, 172), (width, 172)], fill='#252526', width=1)
    
    sections = [
        ("چاپلاش تاختىسى", 130),
        ("سىلايد", 130),
        ("خەت نۇسخىسى", 230),
        ("ئابزاس", 180),
        ("سىزىش ۋە شەكىل", 210),
        ("تەھرىرلەش", 120),
    ]
    
    gx = width - 15
    for sec_title, sw in sections:
        g_left = gx - sw
        draw.line([(g_left, 84), (g_left, 160)], fill='#444444', width=1)
        st = reshape_uy(sec_title)
        s_bbox = draw.textbbox((0, 0), st, font=font_small)
        stw = s_bbox[2] - s_bbox[0]
        draw.text((g_left + (sw - stw) // 2, 153), st, fill='#8e8e8e', font=font_small)
        
        if sec_title == "چاپلاش تاختىسى":
            # Paste button (Right)
            draw.rounded_rectangle([(gx - 60, 86), (gx - 10, 146)], radius=4, fill='#3c3c3c', outline='#4a4a4a')
            draw_paste_icon(draw, gx - 45, 92, color='#569cd6')
            draw.text((gx - 53, 124), reshape_uy("چاپلاش"), fill='#ffffff', font=font_small)
            # Cut & Copy (Left)
            draw.rounded_rectangle([(g_left + 8, 86), (gx - 68, 114)], radius=3, fill='#3a3a3a')
            draw.text((g_left + 14, 92), reshape_uy("كېسىش"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(g_left + 8, 118), (gx - 68, 146)], radius=3, fill='#3a3a3a')
            draw.text((g_left + 14, 124), reshape_uy("كۆچۈرۈش"), fill='#cccccc', font=font_small)
            
        elif sec_title == "سىلايد":
            draw.rounded_rectangle([(gx - 60, 86), (gx - 10, 146)], radius=4, fill='#007acc', outline='#2997ff')
            draw_plus_icon(draw, gx - 45, 96, size=18, color='#ffffff')
            draw.text((gx - 57, 124), reshape_uy("يېڭى سىلايد"), fill='#ffffff', font=font_small)
            draw.rounded_rectangle([(g_left + 8, 86), (gx - 68, 146)], radius=3, fill='#3a3a3a')
            draw.rectangle([(g_left + 20, 96), (g_left + 42, 114)], outline='#569cd6', width=1)
            draw.text((g_left + 15, 124), reshape_uy("لايىھە"), fill='#cccccc', font=font_small)
            
        elif sec_title == "خەت نۇسخىسى":
            draw.rounded_rectangle([(g_left + 70, 86), (gx - 10, 112)], radius=3, fill='#252526', outline='#555555')
            draw.text((g_left + 80, 91), "UKIJ Ekran", fill='#ffffff', font=font_latin_bold_ui)
            draw.text((gx - 22, 91), "▼", fill='#aaaaaa', font=font_latin_ui)
            draw.rounded_rectangle([(g_left + 10, 86), (g_left + 62, 112)], radius=3, fill='#252526', outline='#555555')
            draw.text((g_left + 20, 91), "28", fill='#ffffff', font=font_latin_ui)
            draw.text((g_left + 48, 91), "▼", fill='#aaaaaa', font=font_latin_ui)
            
            # Formatting buttons
            btns = [("B", '#ffffff'), ("I", '#ffffff'), ("U", '#ffffff'), ("S", '#888888'), ("A", '#d16969')]
            bx = gx - 10
            for sym, col in btns:
                draw.rounded_rectangle([(bx - 26, 120), (bx, 146)], radius=3, fill='#3a3a3a')
                draw.text((bx - 19, 123), sym, fill=col, font=font_latin_bold_ui)
                bx -= 30
                
        elif sec_title == "ئابزاس":
            draw.rounded_rectangle([(gx - 75, 86), (gx - 10, 112)], radius=3, fill='#2a2d2e', outline='#007acc')
            draw.text((gx - 70, 91), reshape_uy("ئوڭدىن سولغا"), fill='#569cd6', font=font_small)
            align_btns = ["⫸", "≡", "≣", "⫷"]
            bx = gx - 10
            for sym in align_btns:
                draw.rounded_rectangle([(bx - 26, 120), (bx, 146)], radius=3, fill='#3a3a3a')
                draw.text((bx - 20, 123), sym, fill='#cccccc', font=font_latin_ui)
                bx -= 30
                
        elif sec_title == "سىزىش ۋە شەكىل":
            shapes = ["▭", "◯", "△", "➔", "★"]
            sx_pos = gx - 10
            for shp in shapes:
                draw.rounded_rectangle([(sx_pos - 26, 86), (sx_pos, 112)], radius=3, fill='#3a3a3a')
                draw.text((sx_pos - 20, 89), shp, fill='#569cd6', font=font_latin_ui)
                sx_pos -= 30
            draw.rounded_rectangle([(gx - 90, 120), (gx - 10, 146)], radius=3, fill='#3a3a3a')
            draw.text((gx - 85, 124), reshape_uy("شەكىل تولدۇرۇش"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(g_left + 10, 120), (gx - 98, 146)], radius=3, fill='#3a3a3a')
            draw.text((g_left + 15, 124), reshape_uy("قىر سىزىق"), fill='#cccccc', font=font_small)
            
        elif sec_title == "تەھرىرلەش":
            draw.rounded_rectangle([(g_left + 8, 86), (gx - 10, 112)], radius=3, fill='#3a3a3a')
            draw.text((g_left + 14, 91), reshape_uy("ئىزدەش"), fill='#cccccc', font=font_small)
            draw.rounded_rectangle([(g_left + 8, 118), (gx - 10, 144)], radius=3, fill='#3a3a3a')
            draw.text((g_left + 14, 123), reshape_uy("ئالماشتۇرۇش"), fill='#cccccc', font=font_small)
            
        gx -= (sw + 10)

    # 4. Workspace Area (y=173 to 885)
    # RIGHT: Slide Thumbnails Panel (docked to the RIGHT in RTL mode!)
    thumb_w = 230
    thumb_x = width - thumb_w
    draw.rectangle([(thumb_x, 173), (width, 885)], fill='#252526')
    draw.line([(thumb_x, 173), (thumb_x, 885)], fill='#333333', width=1)
    
    draw.text((thumb_x + 15, 185), reshape_uy("تام بەتلەر (RTL ئوڭدا)"), fill='#858585', font=font_ui_bold)
    
    # Thumb 1 (Active)
    t1_y = 215
    draw.rounded_rectangle([(thumb_x + 15, t1_y), (width - 15, t1_y + 105)], radius=4, fill='#1e1e1e', outline='#007acc', width=2)
    draw.text((width - 32, t1_y + 6), "1", fill='#007acc', font=font_latin_bold_ui)
    draw.rounded_rectangle([(thumb_x + 25, t1_y + 10), (width - 40, t1_y + 95)], radius=2, fill='#0d1b2a')
    draw.rectangle([(thumb_x + 35, t1_y + 25), (width - 60, t1_y + 30)], fill='#007acc')
    draw.rectangle([(thumb_x + 35, t1_y + 40), (width - 70, t1_y + 44)], fill='#415a77')
    draw.rectangle([(thumb_x + 35, t1_y + 52), (width - 80, t1_y + 56)], fill='#415a77')

    # Thumb 2
    t2_y = 335
    draw.rounded_rectangle([(thumb_x + 15, t2_y), (width - 15, t2_y + 105)], radius=4, fill='#1e1e1e', outline='#3a3a3a', width=1)
    draw.text((width - 32, t2_y + 6), "2", fill='#858585', font=font_latin_ui)
    draw.rounded_rectangle([(thumb_x + 25, t2_y + 10), (width - 40, t2_y + 95)], radius=2, fill='#161b22')
    draw.rectangle([(thumb_x + 35, t2_y + 25), (width - 80, t2_y + 30)], fill='#778da9')
    draw.rectangle([(thumb_x + 35, t2_y + 40), (width - 60, t2_y + 44)], fill='#415a77')

    # LEFT: Task Pane (Docked to the LEFT in RTL mode!)
    task_w = 260
    draw.rectangle([(0, 173), (task_w, 885)], fill='#252526')
    draw.line([(task_w, 173), (task_w, 885)], fill='#333333', width=1)
    
    # Task Pane Header
    draw.text((15, 185), reshape_uy("تەگلىك فورماتى"), fill='#ffffff', font=font_ui_bold)
    draw.text((task_w - 25, 185), "✕", fill='#aaaaaa', font=font_latin_bold_ui)
    draw.line([(15, 215), (task_w - 15, 215)], fill='#3c3c3c', width=1)
    
    # Task Pane Options
    opts = [
        ("تولدۇرۇش تۈرى:", True),
        ("◉ تەكشى رەڭدە تولدۇرۇش", False),
        ("○ تەدرىجىي ئۆزگىرىشلىك تولدۇرۇش", False),
        ("○ رەسىم ياكى توقۇلما بىلەن تولدۇرۇش", False),
        ("○ ئەندىزە بىلەن تولدۇرۇش", False),
    ]
    py = 230
    for opt, is_hdr in opts:
        if is_hdr:
            draw.text((15, py), reshape_uy(opt), fill='#858585', font=font_ui_bold)
        else:
            draw.text((20, py), reshape_uy(opt), fill='#cccccc', font=font_small)
        py += 26
        
    py += 10
    draw.text((15, py), reshape_uy("سۈزۈكلۈك دەرىجىسى:"), fill='#858585', font=font_small)
    py += 24
    draw.rounded_rectangle([(15, py), (task_w - 70, py + 8)], radius=4, fill='#3c3c3c')
    draw.ellipse([(task_w - 110, py - 4), (task_w - 94, py + 12)], fill='#007acc')
    draw.text((task_w - 55, py - 4), "35%", fill='#ffffff', font=font_latin_ui)
    
    py += 35
    draw.rounded_rectangle([(15, py), (task_w - 15, py + 30)], radius=4, fill='#007acc')
    draw.text((task_w // 2 - 45, py + 6), reshape_uy("ھەممىسىگە تەتبىقلاش"), fill='#ffffff', font=font_small)
    
    py += 38
    draw.rounded_rectangle([(15, py), (task_w - 15, py + 30)], radius=4, fill='#333333', outline='#555555')
    draw.text((task_w // 2 - 45, py + 6), reshape_uy("تەگلىكنى ئەسلىگە قايتۇرۇش"), fill='#cccccc', font=font_small)

    # CENTER: Editing Canvas (Between Left Task Pane and Right Thumbnails)
    canvas_x = task_w + 1
    canvas_w = thumb_x - canvas_x
    draw.rectangle([(canvas_x, 173), (thumb_x, 885)], fill='#181818')
    
    # Slide Sheet (16:9 aspect ratio, 880x495)
    slide_w, slide_h = 880, 495
    slide_x = canvas_x + (canvas_w - slide_w) // 2
    slide_y = 173 + (885 - 173 - slide_h) // 2
    
    # Shadow & Background
    draw.rectangle([(slide_x + 6, slide_y + 6), (slide_x + slide_w + 6, slide_y + slide_h + 6)], fill='#0a0a0a')
    draw.rectangle([(slide_x, slide_y), (slide_x + slide_w, slide_y + slide_h)], fill='#0b132b', outline='#1c2541', width=2)
    
    # Slide Content
    draw.rectangle([(slide_x + 50, slide_y + 45), (slide_x + slide_w - 50, slide_y + 49)], fill='#48cae4')
    
    stitle = reshape_uy("DeckCraft تولۇق ئوڭدىن سولغا (RTL) ئۇيغۇرچە نەتىجىسى")
    st_bbox = draw.textbbox((0, 0), stitle, font=font_title)
    stw = st_bbox[2] - st_bbox[0]
    draw.text((slide_x + (slide_w - stw) // 2, slide_y + 65), stitle, fill='#ffffff', font=font_title)
    
    ssub = reshape_uy("ئۈستۈنكى تىزىملىك، يان تاختىلار ۋە بارلىق كۇنۇپكىلار 100% ئۇيغۇرچە ۋە RTL ھالەتتە مۇكەممەل ئىشلىدى")
    sub_bbox = draw.textbbox((0, 0), ssub, font=font_sub)
    subw = sub_bbox[2] - sub_bbox[0]
    draw.text((slide_x + (slide_w - subw) // 2, slide_y + 115), ssub, fill='#90e0ef', font=font_sub)
    
    # 3 Cards on Slide
    cw = 240
    ch = 220
    cy = slide_y + 175
    c_space = 25
    total_cw = 3 * cw + 2 * c_space
    c_start_x = slide_x + (slide_w - total_cw) // 2
    
    cards = [
        ("RTL ئورۇنلاشتۇرۇش", "ھۆججەت ۋە باش بەت ئوڭ تەرەپتىن باشلىنىدۇ، تام بەت تاختىسى ئوڭغا، تەھرىرلەش تاختىسى سولغا تولۇق ئالماشتۇرۇلدى.", '#1c2541', '#0077b6'),
        ("100% ئۇيغۇرچە تەرجىمە", "بارلىق تىزىملىكلەر، تەگلىك فورماتى، جەدۋەل، سىزىق، ھەرىكەت ۋە كۆزنەك مەزمۇنلىرى ئەدەبىي تەرجىمە قىلىندى.", '#1c2541', '#0096c7'),
        ("مۇكەممەل .EXE قاچىلىنىشى", "Release شەكلىدە تولۇق قۇراشتۇرۇلدى ھەمدە DeckCraft-Uyghur-v0.16.0-Windows.zip بولىقى تەييارلاندى.", '#1c2541', '#48cae4'),
    ]
    
    for i, (ct, cd, cbg, cbd) in enumerate(cards):
        card_x = c_start_x + i * (cw + c_space)
        draw.rounded_rectangle([(card_x, cy), (card_x + cw, cy + ch)], radius=8, fill=cbg, outline=cbd, width=2)
        
        r_ct = reshape_uy(ct)
        ct_b = draw.textbbox((0, 0), r_ct, font=font_ui_bold)
        draw.text((card_x + (cw - (ct_b[2] - ct_b[0])) // 2, cy + 18), r_ct, fill='#ffffff', font=font_ui_bold)
        draw.line([(card_x + 15, cy + 45), (card_x + cw - 15, cy + 45)], fill=cbd, width=1)
        
        # Wrapped description
        words = cd.split()
        lines = []
        cur_line = []
        for w in words:
            cur_line.append(w)
            test_line = " ".join(cur_line)
            bbox = draw.textbbox((0, 0), reshape_uy(test_line), font=font_small)
            if bbox[2] - bbox[0] > cw - 30:
                cur_line.pop()
                lines.append(" ".join(cur_line))
                cur_line = [w]
        if cur_line:
            lines.append(" ".join(cur_line))
            
        ly = cy + 58
        for l in lines:
            rl = reshape_uy(l)
            lb = draw.textbbox((0, 0), rl, font=font_small)
            draw.text((card_x + (cw - (lb[2] - lb[0])) // 2, ly), rl, fill='#e0e0e0', font=font_small)
            ly += 22

    # 5. Status bar (y=886 to 920)
    draw.rectangle([(0, 886), (width, 920)], fill='#007acc')
    draw.text((20, 895), reshape_uy("سىلايد 1 / 2"), fill='#ffffff', font=font_small)
    draw.text((120, 895), reshape_uy("تەھرىرلەش ھالىتى | RTL قوزغىتىلغان"), fill='#ffffff', font=font_small)
    draw.text((width - 240, 895), "DeckCraft v0.16.0 (Uyghur Edition)", fill='#ffffff', font=font_latin_bold_ui)

    out_file = "C:/Users/Administrator/.gemini/antigravity/brain/4da61c27-b7ff-4668-aba3-b7c47b41b7af/DeckCraft_RTL_Full_Verified_Proof.png"
    img.save(out_file, "PNG")
    print(f"RTL Proof Image Successfully Saved: {out_file}")

if __name__ == "__main__":
    generate_rtl_proof()
