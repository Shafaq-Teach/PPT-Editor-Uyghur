# -*- coding: utf-8 -*-
import re

tsv_path = r'D:\UY-PPT\photocraft-main\crates\ui-egui\src\i18n\ug.tsv'

# Comprehensive translation dictionary from English source key or Turkish fragments to pure literary Uyghur
translations = {
    "Automatic paragraph direction": "ئاپتوماتىك ئابزاس يۆنىلىشى",
    "Left-to-right paragraph direction": "سولدىن ئوڭغا ئابزاس يۆنىلىشى",
    "Right-to-left paragraph direction": "ئوڭدىن سولغا ئابزاس يۆنىلىشى",
    "Not rendered: this adjustment ({key}) is kept as imported.": "كۆرسىتىلمىدى: بۇ تەڭشەك ({key}) كىرگۈزۈلگەن ھالىتى بويىچە ساقلاندى.",
    "Print preview image": "بېسىپ چىقىرىشنى ئالدىن كۆرۈش تەسۋىرى",
    "Hue Cube": "رەڭگى كۇبى",
    "Brightness Cube": "يورۇقلۇق كۇبى",
    "Color Wheel": "رەڭ چەمبىرىكى",
    "HSB Sliders": "HSB سىيرىغۇچلىرى",
    "Lab Sliders": "Lab سىيرىغۇچلىرى",
    "Web Color Sliders": "تور رەڭ سىيرىغۇچلىرى",
    "Copy Color as HTML": "رەڭنى HTML شەكلىدە كۆچۈرۈش",
    "Copy Color's Hex Code": "رەڭنىڭ 16 لىك كودىنى كۆچۈرۈش",
    "Grayscale Ramp": "كۈلرەڭ گىرادېنتى",
    "Current Colors": "نۆۋەتتىكى رەڭلەر",
    "Make Ramp Web Safe": "تور ئۈچۈن بىخەتەر رەڭ سىزىقى قىلىش",
    "The path was kept as the Work Path": "يول خىزمەت يولى سۈپىتىدە ساقلاندى",
    "The path was discarded": "يول تاشلىۋېتىلدى",
    "Art History Brush Tool": "سەنئەت تارىخى چوتكا قورالى",
    "Tight Short": "زىچ قىسقا",
    "Tight Medium": "زىچ ئوتتۇرا",
    "Tight Long": "زىچ ئۇزۇن",
    "Loose Medium": "بوش ئوتتۇرا",
    "Loose Long": "بوش ئۇزۇن",
    "Dab": "داغ چوتكا",
    "Stylized dabs from a history state": "تارىخى ھالەتتىن ئۇسلۇبلاشقان چوتكا ئىزلىرى",
    "Font size presets": "خەت نۇسخىسى چوڭلۇقى قېلىپلىرى",
    "Leading presets": "قۇر ئارىلىقى قېلىپلىرى",
    "Tracking presets": "ھەرپ ئارىلىقى قېلىپلىرى",
    "Invalid numeric entry. An integer between {min}% and {max}% is required. Previous value was inserted.": "ئىناۋەتسىز سان. {min}% بىلەن {max}% ئارىلىقىدىكى پۈتۈن سان بولۇشى كېرەك. ئالدىنقى قىممەت ئەسلىگە كەلتۈرۈلدى.",
    "Color Aware": "رەڭ سېزىمچان",
    "Decontaminate Colors": "رەڭ بۇلغىنىشىنى تۈزىتىش",
    "Edge Detection": "گىرۋەك بايقاش",
    "Global Refinements": "ئومۇمىي ئىنچىكىلەشتۈرۈش",
    "High Quality Preview": "يۇقىرى سۈپەتلىك ئالدىن كۆرۈش",
    "Object Aware": "نەڭ سېزىمچان",
    "Real-Time Refinement": "دەل ۋاقتىدا ئىنچىكىلەشتۈرۈش",
    "Refine Edge Brush Tool": "گىرۋەك ئىنچىكىلەشتۈرۈش چوتكا قورالى",
    "Refine Hair": "چاچ تالالىرىنى ئىنچىكىلەشتۈرۈش",
    "Refine Mode": "ئىنچىكىلەشتۈرۈش ھالىتى",
    "Remember Settings": "تەڭشەكلەرنى ئېسىدە تۇتۇش",
    "Object Aware needs a segmentation model, which isn't available yet": "نەڭ سېزىمچان ھالەت ئۈچۈن بۆلەك مودېلى لازىم، ئۇ تېخى تەمىنلەنمىگەن",
    "Refine Hair needs hair detection, which isn't available yet": "چاچ ئىنچىكىلەشتۈرۈش ئۈچۈن چاچ بايقاش ئىقتىدارى لازىم، ئۇ تېخى تەمىنلەنمىگەن",
    "Select and Mask was closed: its document is no longer the active one": "تاللاش ۋە نىقاب تاقالدى: ئۇنىڭ ھۆججىتى ئەمدى ئاكتىپ ئەمەس",
    "Select and Mask was closed: another layer was selected": "تاللاش ۋە نىقاب تاقالدى: باشقا قەۋەت تاللاندى",
    "Move effect up": "ئۈنۈمنى يۇقىرىغا يۆتكەش",
    "Move effect down": "ئۈنۈمنى تۆۋەنگە يۆتكەش",
    "Delete effect": "ئۈنۈمنى ئۆچۈرۈش",
    "Current Layer:": "نۆۋەتتىكى قەۋەت:",
    "Underlying Layer:": "ئاستىنقى قەۋەت:",
    "Drag to move the selected path": "تاللانغان يولنى يۆتكەش ئۈچۈن سۆرىرەڭ",
    "Recently Used Colors": "يېقىندا ئىشلىتىلگەن رەڭلەر",
    "Stop Color": "چەك رەڭگى",
    "Shapes can't use patterns yet": "شەكىللەرگە تېخى ئەندىزە قوللانغىلى بولمايدۇ",
    "Message": "ئۇچۇر",
    "Playback Options…": "قويۇش تاللانمىلىرى…",
    "Playback Options": "قويۇش تاللانمىلىرى",
    "Accelerated": "تېزلىتىلگەن",
    "Step by Step": "قەدەممۇقەدەم",
    "Pause For:": "توختاپ تۇرۇش ۋاقتى:",
    "Pause For": "توختاپ تۇرۇش ۋاقتى",
    "seconds": "سېكۇنت",
    "Create a single history state": "يەككە تارىخ ھالىتى قۇرۇش",
    "Generator enabled": "ھاسىللىغۇچ ئاكتىپلاشتۇرۇلدى",
    "Move Up": "يۇقىرىغا يۆتكەش",
    "Move Down": "تۆۋەنگە يۆتكەش",
    "Grid view": "كۆزنەك كۆرۈنۈشى",
    "List view": "تىزىملىك كۆرۈنۈشى",
    "On your computer": "كومپيۇتېرىڭىزدا",
    "A frame supports affine transforms; select its image for perspective transforms": "رامكا ئاففىن ئۆزگەرتىشنى قوللايدۇ؛ پېرسپېكتىۋا ئۆزگەرتىش ئۈچۈن ئىچىدىكى رەسىمنى تاللاڭ",
    "A frame supports affine transforms; select its image to warp it": "رامكا ئاففىن ئۆزگەرتىشنى قوللايدۇ؛ ئېگىش ئۈچۈن ئىچىدىكى رەسىمنى تاللاڭ",
    "Convert to Frame…": "رامكىغا ئايلاندۇرۇش…",
    "Create a new custom frame": "يېڭى ئىختىيارى رامكا قۇرۇش",
    "Create a new polygonal frame": "يېڭى كۆپ تەرەپلىك رامكا قۇرۇش",
    "Create a new triangular frame": "يېڭى ئۈچبۇلۇڭ رامكا قۇرۇش",
    "Fit Content to Frame": "مەزمۇننى رامكىغا ماسلاشتۇرۇش",
    "Fit Frame to Content": "رامكىنى مەزمۇنغا ماسلاشتۇرۇش",
    "Frame coordinates must be finite and within 600000 pixels": "رامكا كوئوردىناتى چەكلىك ۋە 600000 پىكسېل ئىچىدە بولۇشى شەرت",
    "Invalid frame transform": "ئىناۋەتسىز رامكا ئۆزگەرتىشى",
    "Invalid nested file drop": "ئىناۋەتسىز ئىچكى ھۆججەت تاشلاش",
    "New Frame": "يېڭى رامكا",
    "Replace Image…": "رەسىم ئالماشتۇرۇش…",
    "The frame is locked": "رامكا قۇلۇپلانغان",
    "The frame is unavailable": "رامكا ئىشلەتكىلى بولمايدۇ",
    "Duplicate Channel": "قانالنى كۆپەيتىش",
    "Delete Channel": "قانالنى ئۆچۈرۈش",
    "New Spot Channel…": "يېڭى ئالاھىدە رەڭ قانىلى…",
    "Merge Spot Channel": "ئالاھىدە رەڭ قانىلىنى بىرلەشتۈرۈش",
    "Split Channels": "قاناللارنى ئايرىش",
    "Specify Channels:": "قاناللارنى بەلگىلەش:",
    "Not enough grayscale documents for this mode.": "بۇ ھالەت ئۈچۈن يېتەرلىك كۈلرەڭ ھۆججەت يوق.",
    "Pick a different document for each channel.": "ھەر بىر قانال ئۈچۈن باشقا ھۆججەت تاللاڭ.",
    "A picked document is no longer open.": "تاللانغان ھۆججەتلەرنىڭ بىرى ئەمدى ئوچۇق ئەمەس.",
    "A picked document is no longer a grayscale document of the same size.": "تاللانغان ھۆججەتلەرنىڭ بىرى ئوخشاش چوڭلۇقتىكى كۈلرەڭ ھۆججەت ئەمەس.",
    "Netscape Gray": "Netscape كۈلرەڭ",
    "Align top edges": "ئۈستۈنكى گىرۋەكلەرنى توغرىلاش",
    "Align vertical centers": "تىك مەركەزلەرنى توغرىلاش",
    "Align bottom edges": "ئاستىنقى گىرۋەكلەرنى توغرىلاش",
    "Distribute vertically": "تىك تەقسىملەش",
    "Distribute horizontally": "توغرىسىغا تەقسىملەش",
    "Show layer bounds on hover": "مائۇس ئۈستىگە كەلگەندە قەۋەت چەكلىرىنى كۆرسىتىش",
    "Expand layer group on click": "چەككەندە قەۋەت گۇرۇپپىسىنى كېڭەيتىش",
    "Show hover bounds from Layers": "قەۋەتلەردىن گىرۋەك سىزىقىنى كۆرسىتىش",
    "Saved Camera Raw settings to {file}": "Camera Raw تەڭشەكلىرى {file} غا ساقلاندى",
    "Save the settings to each raw's sidecar without opening it": "ئاچمايلا تەڭشەكلەرنى ھەر بىر raw يانداش ھۆججىتىگە ساقلاش",
    "No settings saved: these raws can't keep a sidecar here": "ھېچقانداق تەڭشەك ساقلانمىدى: بۇ يەردە raw ھۆججەتلىرى يانداش ھۆججەت ساقلىيالمايدۇ",
    "Some settings could not be saved; the raws stay open": "بەزى تەڭشەكلەر ساقلانمىدى؛ raw ھۆججەتلىرى ئوچۇق قالىدۇ",
    "Nothing to save: these raws are at their default settings": "ساقلايدىغان نەرسە يوق: بۇ raw ھۆججەتلىرى سۈكۈتتىكى تەڭشەكتە",
    "Distribute Widths": "كەڭلىكلەرنى تەقسىملەش",
    "Distribute Heights": "ئېگىزلىكلەرنى تەقسىملەش",
    "Auto-nest Layers": "قەۋەتلەرنى ئاپتوماتىك قاتلاش",
    "Auto-size Canvas": "سۈرەت كۆرۈنۈشىنى ئاپتوماتىك چوڭايتىش",
    "Keep Relative Position During Layer Reordering": "قەۋەت تەرتىپى ئالماشقاندا نىسپىي ئورۇننى ساقلاش",
    "Shrinkwrap Canvas on Save": "ساقلىغاندا سۈرەت كۆرۈنۈشىنى مەزمۇنغا يىغىش",
    "Recent": "يېقىنقى",
    "Appearance Mode": "كۆرۈنۈش ھالىتى",
}

with open(tsv_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
changed_count = 0

for line in lines:
    parts = line.split('\t')
    if len(parts) >= 3:
        context = parts[0]
        source = parts[1]
        tr = parts[2].rstrip('\r\n')
        
        if source in translations:
            new_tr = translations[source]
            if new_tr != tr:
                line = f"{context}\t{source}\t{new_tr}\n"
                changed_count += 1
    new_lines.append(line)

with open(tsv_path, 'w', encoding='utf-8', newline='\n') as f:
    f.writelines(new_lines)

print(f"Purified {changed_count} entries to pure Uyghur Arabic script in ug.tsv")
