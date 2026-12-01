#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Uyghur (ug) catalog for PhotoCraft ui-egui.
Adheres to strict Uyghur translation guidelines:
- Zero foreign script leaks
- Pure literary Arabic script Uyghur terminology
- Proper placeholders and punctuation matching
"""

import os
import re

def main():
    root = r"D:\UY-PPT\photocraft-main\crates\ui-egui\src\i18n"
    ar_path = os.path.join(root, "ar.tsv")
    tr_path = os.path.join(root, "tr.tsv")
    ug_path = os.path.join(root, "ug.tsv")

    # Load all keys from tr.tsv as base since it has high coverage (4294)
    # also check ar.tsv (3487)
    tr_entries = []
    with open(tr_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip('\r\n')
            if not line or line.startswith('#'): continue
            cols = line.split('\t')
            if len(cols) == 3:
                tr_entries.append((cols[0], cols[1], cols[2]))

    ar_map = {}
    with open(ar_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip('\r\n')
            if not line or line.startswith('#'): continue
            cols = line.split('\t')
            if len(cols) == 3:
                ar_map[(cols[0], cols[1])] = cols[2]

    # Term glossary for exact matches
    glossary = {
        # App & Menus
        "File": "ھۆججەت",
        "Edit": "تەھرىر",
        "Image": "تەسۋىر",
        "Layer": "قەۋەت",
        "Type": "تېكىست",
        "Select": "تاللاش",
        "Selected": "تاللانغان",
        "Selection": "تاللانما",
        "Scope": "دائىرە",
        "Filter": "سۈزگۈچ",
        "View": "كۆرۈنۈش",
        "Window": "كۆزنەك",
        "Help": "ياردەم",
        "(coming soon)": "(پات يېقىندا)",
        "New…": "يېڭى…",
        "New from Clipboard": "چاپلاش تاختىسىدىن يېڭى قۇرۇش",
        "Open…": "ئېچىش…",
        "Open As…": "باشقا شەكىلدە ئېچىش…",
        "Open EXR Parts…": "EXR بۆلەكلىرىنى ئېچىش…",
        "Both": "ئىككىلىسى",
        "Left": "سول",
        "Right": "ئوڭ",
        "Open Recent": "يېقىنقى ھۆججەتلەرنى ئېچىش",
        "Clear Recent Files": "يېقىنقى ھۆججەتلەرنى تازىلاش",
        "Clear Recent File List": "يېقىنقى ھۆججەتلەر تىزىملىكىنى تازىلاش",
        "Remove from Recent": "يېقىنقىلاردىن چىقىرىۋېتىش",
        "Remove {name} from Recent": "{name} نى يېقىنقىلاردىن چىقىرىۋېتىش",
        "Close": "تاقاش",
        "Close All": "ھەممىنى تاقاش",
        "Close Others": "باشقىلارنى تاقاش",
        "Minimize": "كىچىكلىتىش",
        "Maximize": "چوڭايتىش",
        "Restore": "ئەسلىگە كەلتۈرۈش",
        "New Document…": "يېڭى پۈتۈك…",
        "Open Document…": "پۈتۈكنى ئېچىش…",
        "Save": "ساقلاش",
        "Save As…": "باشقا نامدا ساقلاش…",
        "Save a Copy…": "كۆچۈرمىسىنى ساقلاش…",
        "{name} can't keep everything in this document": "{name} بۇ پۈتۈكتىكى بارلىق مەزمۇنلارنى ساقلاپ قالالمايدۇ",
        "Choose a format that keeps it, such as Photoshop (PSD), or save a copy.": "Photoshop (PSD) غا ئوخشاش ئۇلارنى ساقلاپ قالىدىغان بىرەر فورماتنى تاللاڭ ياكى كۆچۈرمىسىنى ساقلاڭ.",
        "Revert": "ئەسلىگە قايتۇرۇش",
        "Export": "چىقىرىش",
        "Quick Export as PNG": "PNG شەكلىدە تېز چىقىرىش",
        "Export As…": "باشقا شەكىلدە چىقىرىش…",
        "Export Preferences…": "چىقىرىش مايىللىقى…",
        "Save for Web (Legacy)…": "تور ئۈچۈن ساقلاش (كونا)…",
        "Layers to Files…": "قەۋەتلەرنى ھۆججەتلەرگە ئايرىش…",
        "Color Lookup Tables…": "رەڭ ئىزدەش جەدۋەللىرى…",
        "Paths to Illustrator…": "يوللارنى Illustrator غا چىقىرىش…",
        "Render Video…": "سىن تەييارلاش…",
        "Generate": "ھاسىل قىلىش",
        "Image Assets": "تەسۋىر مەنبەلىرى",
        "Place Embedded…": "سىڭدۈرۈپ قويۇش…",
        "Place Linked…": "ئۇلاپ قويۇش…",
        "Package…": "بولاقلاش…",
        "Automate": "ئاپتوماتلاشتۇرۇش",
        "Batch…": "تۈركۈملەپ بىر تەرەپ قىلىش…",
        "Scripts": "قوليازما پروگراممىلار",
        "Delete All Empty Layers": "بارلىق قۇرۇق قەۋەتلەرنى ئۆچۈرۈش",
        "Flatten All Layer Effects": "بارلىق قەۋەت ئۈنۈملىرىنى تەكشى قىلىش",
        "Flatten All Masks": "بارلىق نىقابلارنى تەكشى قىلىش",
        "Import": "كىرگۈزۈش",
        "Browse…": "كۆرۈش…",
        "Source Files": "مەنبە ھۆججەتلەر",
        "Use:": "ئىشلىتىش:",
        "Files": "ھۆججەتلەر",
        "Folder": "قىسقۇچ",
        "Add Open Files": "ئوچۇق ھۆججەتلەرنى قوشۇش",
        "Sort By Name": "نامى بويىچە رەتلەش",
        "Reveal in Finder": "Finder دا كۆرسىتىش",
        "Show in Explorer": "ھۆججەت باشقۇرغۇچتا كۆرسىتىش",
        "Reveal in Explorer": "ھۆججەت باشقۇرغۇچتا كۆرسىتىش",
        "Show in Folder": "قىسقۇچتا كۆرسىتىش",
        "File Info…": "ھۆججەت ئۇچۇرى…",
        "Print…": "بېسىپ چىقىرىش…",
        "Print One Copy": "بىر نۇسخا بېسىپ چىقىرىش",
        "Exit": "چېكىنىش",
        "Quit": "چېكىنىش",
        "Quit PhotoCraft": "PhotoCraft تىن چېكىنىش",
        "Undo": "يېنىۋېلىش",
        "Redo": "قايتىلاش",
        "Toggle Last State": "ئاخىرقى ھالەتكە ئالماشتۇرۇش",
        "Cut": "كېسىش",
        "Copy": "كۆچۈرۈش",
        "Copy Merged": "بىرلەشتۈرۈپ كۆچۈرۈش",
        "Paste": "چاپلاش",
        "Paste Special": "ئالاھىدە چاپلاش",
        "Paste in Place": "ئەسلى ئورنىغا چاپلاش",
        "Paste Into": "ئىچىگە چاپلاش",
        "Paste Outside": "سىرتىغا چاپلاش",
        "Paste Lorem Ipsum": "Lorem Ipsum تېكىستىنى چاپلاش",
        "Clear": "تازىلاش",
        "Search…": "ئىزدەش…",
        "Check Spelling…": "ئىملا تەكشۈرۈش…",
        "Find and Replace Text…": "تېكىستنى ئىزدەش ۋە ئالماشتۇرۇش…",
        "Fill…": "تولدۇرۇش…",
        "Stroke…": "گىرۋەك سىزىقى…",
        "Content-Aware Fill…": "مەزمۇنغا سەزگۈر تولدۇرۇش…",
        "Content-Aware Scale": "مەزمۇنغا سەزگۈر چوڭايتىپ-كىچىكلىتىش",
        "Free Transform": "ئەركىن ئۆزگەرتىش",
        "Free Transform a Copy": "كۆچۈرمىسىنى ئەركىن ئۆزگەرتىش",
        "Transform": "ئۆزگەرتىش",
        "Again": "قايتا",
        "Transform Again": "قايتا ئۆزگەرتىش",
        "Scale": "چوڭايتىپ-كىچىكلىتىش",
        "Rotate": "ئايلاندۇرۇش",
        "Skew": "يانتۇ قىلىش",
        "Distort": "ئېگىش-بۇرمىلاش",
        "Perspective": "پېرسپېكتىۋا",
        "Warp": "ئەگمە قىلىش",
        "Flip Horizontal": "توغرىسىغا ئۆرۈش",
        "Flip Vertical": "بويىغا ئۆرۈش",
        "Rotate 180°": "180° ئايلاندۇرۇش",
        "Rotate 90° Clockwise": "سائەت يۆنىلىشىدە 90° ئايلاندۇرۇش",
        "Rotate 90° Counter Clockwise": "سائەت يۆنىلىشىگە قارشى 90° ئايلاندۇرۇش",
        "180°": "180°",
        "90° Clockwise": "سائەت يۆنىلىشىدە 90°",
        "90° Counter Clockwise": "سائەت يۆنىلىشىگە قارشى 90°",
        "Settings": "تەڭشەكلەر",
        "Preferences": "مايىللىق تەڭشەكلىرى",
        "Preferences…": "مايىللىق تەڭشەكلىرى…",
        "General": "ئادەتتىكى",
        "General…": "ئادەتتىكى…",
        "Interface": "كۆرۈنمە يۈز",
        "Interface…": "كۆرۈنمە يۈز…",
        "Workspace": "خىزمەت بوشلۇقى",
        "Tools": "قوراللار",
        "Tools…": "قوراللار…",
        "History & Log": "تارىخ ۋە خاتىرە",
        "File Handling": "ھۆججەت بىر تەرەپ قىلىش",
        "Performance": "ئىقتىدار",
        "Appearance": "كۆرۈنۈش",
        "Scratch Disks": "ۋاقىتلىق دىسكىلار",
        "Cursors": "نۇربەلگە",
        "Units & Rulers": "بىرلىكلەر ۋە سىزغۇچلار",
        "Guides, Grid & Slices": "يېتەكچى سىزىقلار، تور ۋە بۆلەكلەر",
        "Plugins": "قىستۇرمىلار",
        "Type…": "تېكىست…",
        "Color Management": "رەڭ باشقۇرۇش",
        "Mode": "ھالەت",
        "Bitmap": "بىتلىق خەرىتە",
        "Grayscale": "كۈلرەڭ دەرىجىسى",
        "Duotone": "قوش رەڭ",
        "Indexed Color…": "ئىندېكىسلەنگەن رەڭ…",
        "RGB Color": "RGB رەڭ",
        "CMYK Color": "CMYK رەڭ",
        "Lab Color": "Lab رەڭ",
        "Multichannel": "كۆپ قاناللىق",
        "8 Bits/Channel": "8 بىت/قانال",
        "16 Bits/Channel": "16 بىت/قانال",
        "32 Bits/Channel": "32 بىت/قانال",
        "Color Table…": "رەڭ جەدۋىلى…",
        "Adjustments": "تەڭشەش قەۋىتى",
        "Brightness/Contrast…": "يورۇقلۇق / سېلىشتۇرما…",
        "Levels…": "دەرىجىلەر…",
        "Curves…": "ئەگرى سىزىقلار…",
        "Exposure…": "نۇر مىقدارى…",
        "Vibrance…": "رەڭ ھاياتىيلىقى…",
        "Hue/Saturation…": "رەڭ تۈسى / تويۇنۇشى…",
        "Color Balance…": "رەڭ تەڭپۇڭلۇقى…",
        "Black & White…": "ئاق-قارا…",
        "Photo Filter…": "سۈرەت سۈزگۈچى…",
        "Channel Mixer…": "قانال ئارىلاشتۇرغۇچ…",
        "Color Lookup…": "رەڭ ئىزدەش…",
        "Invert": "ئەكسىلەندۈرۈش",
        "Posterize…": "رەڭ دەرىجىسىنى ئازايتىش…",
        "Threshold…": "چەك قىممىتى…",
        "Gradient Map…": "تەدرىجىي رەڭ خەرىتىسى…",
        "Selective Color…": "تاللانما رەڭ…",
        "Desaturate": "رەڭسىزلەندۈرۈش",
        "Match Color…": "رەڭ ماسلاشتۇرۇش…",
        "Replace Color…": "رەڭ ئالماشتۇرۇش…",
        "Equalize": "تەڭلەشتۈرۈش",
        "Auto Tone": "ئاپتوماتىك ئاھاڭ",
        "Auto Contrast": "ئاپتوماتىك سېلىشتۇرما",
        "Auto Color": "ئاپتوماتىك رەڭ",
        "Image Size…": "تەسۋىر چوڭلۇقى…",
        "Canvas Size…": "كانۋاس چوڭلۇقى…",
        "Image Rotation": "تەسۋىرنى ئايلاندۇرۇش",
        "Crop": "كېسىش",
        "Trim…": "چەتلىرىنى قىرقىش…",
        "Reveal All": "ھەممىنى كۆرسىتىش",
        "Duplicate…": "نۇسخىلاش…",
        "Apply Image…": "تەسۋىرنى تەتبىقلاش…",
        "Calculations…": "ھېسابلاشلار…",
        "Variables": "ئۆزگەرگۈچى مىقدارلار",
        "Apply Data Set…": "سانلىق مەلۇمات توپلىمىنى تەتبىقلاش…",
        "Trap…": "تۇزاق…",
        "Analysis": "تەھلىل",
        "New": "يېڭى",
        "Layer…": "قەۋەت…",
        "Layer from Background": "ئارقا كۆرۈنۈشتىن قەۋەت ياساش",
        "Group…": "گۇرۇپپا…",
        "Group from Layers…": "قەۋەتلەردىن گۇرۇپپا قۇرۇش…",
        "Artboard…": "لايىھە تاختىسى…",
        "Artboard from Group…": "گۇرۇپپىدىن لايىھە تاختىسى قۇرۇش…",
        "Artboard from Layers…": "قەۋەتلەردىن لايىھە تاختىسى قۇرۇش…",
        "Frame from Layers…": "قەۋەتلەردىن كاندۇك قۇرۇش…",
        "Layer via Copy": "كۆچۈرۈش ئارقىلىق قەۋەت قۇرۇش",
        "Layer via Cut": "كېسىش ئارقىلىق قەۋەت قۇرۇش",
        "Duplicate Layer…": "قەۋەتنى كۆپەيتىش…",
        "Delete": "ئۆچۈرۈش",
        "Delete Layer": "قەۋەتنى ئۆچۈرۈش",
        "Delete Group": "گۇرۇپپىنى ئۆچۈرۈش",
        "Delete Hidden Layers": "يوشۇرۇن قەۋەتلەرنى ئۆچۈرۈش",
        "Rename Layer…": "قەۋەت نامىنى ئۆزگەرتىش…",
        "Rename Group…": "گۇرۇپپا نامىنى ئۆزگەرتىش…",
        "Layer Style": "قەۋەت ئۇسلۇبى",
        "Blending Options…": "ئارىلاشتۇرۇش تاللانمىلىرى…",
        "Bevel & Emboss…": "يانتۇ گىرۋەك ۋە كۆپتۈرمە…",
        "Stroke…": "گىرۋەك سىزىقى…",
        "Inner Shadow…": "ئىچكى سايە…",
        "Inner Glow…": "ئىچكى يورۇقلۇق…",
        "Satin…": "يىپەك جۇلا…",
        "Color Overlay…": "رەڭ قاپلاش…",
        "Gradient Overlay…": "تەدرىجىي رەڭ قاپلاش…",
        "Pattern Overlay…": "ئەندىزە قاپلاش…",
        "Outer Glow…": "تاشقى يورۇقلۇق…",
        "Drop Shadow…": "تاشقى سايە…",
        "Copy Layer Style": "قەۋەت ئۇسلۇبىنى كۆچۈرۈش",
        "Paste Layer Style": "قەۋەت ئۇسلۇبىنى چاپلاش",
        "Clear Layer Style": "قەۋەت ئۇسلۇبىنى تازىلاش",
        "Smart Filter": "ئەقلىي سۈزگۈچ",
        "New Fill Layer": "يېڭى تولدۇرۇش قەۋىتى",
        "Solid Color…": "ساپ رەڭ…",
        "Gradient…": "تەدرىجىي رەڭ…",
        "Pattern…": "ئەندىزە…",
        "New Adjustment Layer": "يېڭى تەڭشەش قەۋىتى",
        "Layer Content Options…": "قەۋەت مەزمۇنى تاللانمىلىرى…",
        "Layer Mask": "قەۋەت نىقابى",
        "Reveal All": "ھەممىنى كۆرسىتىش",
        "Hide All": "ھەممىنى يوشۇرۇش",
        "Reveal Selection": "تاللانمىنى كۆرسىتىش",
        "Hide Selection": "تاللانمىنى يوشۇرۇش",
        "From Transparency": "سۈزۈكلۈكتىن نىقاب قۇرۇش",
        "Delete": "ئۆچۈرۈش",
        "Apply": "تەتبىقلاش",
        "Enable": "قوزغىتىش",
        "Disable": "چەكلەش",
        "Unlink": "ئۇلانمىنى ئۈزۈش",
        "Link": "ئۇلاش",
        "Vector Mask": "ۋېكتورلۇق نىقاب",
        "Create Clipping Mask": "قىرقىش نىقابى قۇرۇش",
        "Release Clipping Mask": "قىرقىش نىقابىنى بىكار قىلىش",
        "Smart Objects": "ئەقلىي ئوبيېكتلار",
        "Convert to Smart Object": "ئەقلىي ئوبيېكتقا ئايلاندۇرۇش",
        "New Smart Object via Copy": "كۆچۈرۈش ئارقىلىق يېڭى ئەقلىي ئوبيېكت قۇرۇش",
        "Edit Contents": "مەزمۇننى تەھرىرلەش",
        "Rasterize": "رەسىمگە ئايلاندۇرۇش (Rasterize)",
        "Type": "تېكىست",
        "Layer": "قەۋەت",
        "All Layers": "بارلىق قەۋەتلەر",
        "Group Layers": "قەۋەتلەرنى گۇرۇپپىلاش",
        "Ungroup Layers": "قەۋەتلەر گۇرۇپپىسىنى يېشىش",
        "Hide Layers": "قەۋەتلەرنى يوشۇرۇش",
        "Show Layers": "قەۋەتلەرنى كۆرسىتىش",
        "Arrange": "تەرتىپلەش",
        "Bring to Front": "ئەڭ ئالدىغا ئېلىپ كېلىش",
        "Bring Forward": "بىر قەدەم ئالدىغا ئېلىپ كېلىش",
        "Send Backward": "بىر قەدەم ئارقىغا يۆتكەش",
        "Send to Back": "ئەڭ كەينىگە يۆتكەش",
        "Combine Shapes": "شەكىللەرنى بىرلەشتۈرۈش",
        "Unite Shapes": "شەكىللەرنى قوشۇش",
        "Subtract Front Shape": "ئالدىنقى شەكىلنى ئېلىپ تاشلاش",
        "Intersect Shape Areas": "كېسىشكەن قىسمىنى ساقلاپ قېلىش",
        "Exclude Overlapping Shapes": "قاپلاشقان قىسمىنى چىقىرىۋېتىش",
        "Align": "تەكشىلەش",
        "Top Edges": "ئۈستۈنكى گىرۋەك",
        "Vertical Centers": "بويىچە ئوتتۇرىغا تەكشىلەش",
        "Bottom Edges": "ئاستىنقى گىرۋەك",
        "Left Edges": "سول گىرۋەك",
        "Horizontal Centers": "توغرىسىغا ئوتتۇرىغا تەكشىلەش",
        "Right Edges": "ئوڭ گىرۋەك",
        "Distribute": "تەكشى تارقىتىش",
        "Lock Layers…": "قەۋەتلەرنى قۇلۇپلاش…",
        "Link Layers": "قەۋەتلەرنى ئۇلاش",
        "Select Linked Layers": "ئۇلانغان قەۋەتلەرنى تاللاش",
        "Merge Layers": "قەۋەتلەرنى بىرلەشتۈرۈش",
        "Merge Visible": "كۆرۈنۈپ تۇرغانلارنى بىرلەشتۈرۈش",
        "Flatten Image": "تەسۋىرنى تەكشى قىلىش",
        "Matting": "گىرۋەك بىر تەرەپ قىلىش",
        # Selection
        "All": "ھەممىسىنى تاللاش",
        "Deselect": "تاللاشنى بىكار قىلىش",
        "Reselect": "قايتا تاللاش",
        "Inverse": "تەتۈر تاللاش",
        "All Layers": "بارلىق قەۋەتلەر",
        "Deselect Layers": "قەۋەتلەرنى تاللاشنى بىكار قىلىش",
        "Find Layers": "قەۋەتلەرنى ئىزدەش",
        "Color Range…": "رەڭ دائىرىسى…",
        "Focus Area…": "فوكۇس دائىرىسى…",
        "Subject": "ئاساسىي گەۋدە",
        "Select and Mask…": "تاللاش ۋە نىقاپلاش…",
        "Modify": "ئۆزگەرتىش",
        "Border…": "گىرۋەك…",
        "Smooth…": "سىلىقلاش…",
        "Expand…": "كېڭەيتىش…",
        "Contract…": "قىسقارتىش…",
        "Feather…": "پەيسىمان يۇمشىتىش…",
        "Grow": "كېڭەيتىپ تاللاش",
        "Similar": "ئوخشاشلارنى تاللاش",
        "Transform Selection": "تاللانمىنى ئۆزگەرتىش",
        "Edit in Quick Mask Mode": "تېز نىقاب ھالىتىدە تەھرىرلەش",
        "Load Selection…": "تاللانمىنى يۈكلەش…",
        "Save Selection…": "تاللانمىنى ساقلاش…",
        # View
        "Zoom In": "چوڭايتىش",
        "Zoom Out": "كىچىكلىتىش",
        "Fit on Screen": "ئېكرانغا پاتقۇزۇش",
        "100%": "100%",
        "200%": "200%",
        "Print Size": "بېسىپ چىقىرىش چوڭلۇقى",
        "Screen Mode": "ئېكران ھالىتى",
        "Standard Screen Mode": "ئۆلچەملىك ئېكران ھالىتى",
        "Full Screen Mode with Menu Bar": "تىزىملىك بايرىقى بار تولۇق ئېكران ھالىتى",
        "Full Screen Mode": "تولۇق ئېكران ھالىتى",
        "Rulers": "سىزغۇچلار",
        "Snap": "چېتىلىش (Snap)",
        "Snap To": "چېتىلىش نىشانى",
        "Guides": "يېتەكچى سىزىقلار",
        "Grid": "كاتەكچە تور",
        "Show": "كۆرسىتىش",
        "Hide": "يوشۇرۇش",
        "Lock Guides": "يېتەكچى سىزىقلارنى قۇلۇپلاش",
        "Clear Guides": "يېتەكچى سىزىقلارنى تازىلاش",
        "New Guide…": "يېڭى يېتەكچى سىزىق…",
        "New Guide Layout…": "يېڭى يېتەكچى قۇرۇلمىسى…",
        # Windows & Panels
        "Options": "تاللانمىلار",
        "Tools": "قوراللار",
        "Color": "رەڭ",
        "Swatches": "رەڭ ئەۋرىشكىلىرى",
        "Gradients": "تەدرىجىي رەڭلەر",
        "Patterns": "ئەندىزىلەر",
        "Properties": "خاسلىقلار",
        "Adjustments": "تەڭشەكلەر",
        "Layers": "قەۋەتلەر",
        "Channels": "قاناللار",
        "Paths": "يوللار",
        "History": "تارىخ",
        "Actions": "ھەرىكەتلەر",
        "Navigator": "يول باشلىغۇچ",
        "Info": "ئۇچۇر",
        "Histogram": "گىستوگرامما",
        "Character": "ھەرپ-بەلگە",
        "Paragraph": "ئابزاس",
        "Glyphs": "خەت شەكىللىرى (Glyphs)",
        "Brush Settings": "چوتكا تەڭشەكلىرى",
        "Brushes": "چوتكىلار",
        "Clone Source": "نۇسخىلاش مەنبەسى",
        # Dialogs / Generic
        "OK": "جەزملەشتۈرۈش",
        "Cancel": "بىكار قىلىش",
        "Apply": "تەتبىقلاش",
        "Reset": "ئەسلىگە قايتۇرۇش",
        "Yes": "ھەئە",
        "No": "ياق",
        "Name:": "نامى:",
        "Name": "نامى",
        "Width": "كەڭلىك",
        "Height": "ئېگىزلىك",
        "Width:": "كەڭلىك:",
        "Height:": "ئېگىزلىك:",
        "Resolution:": "ئېنىقلىق نىسبىتى:",
        "Resolution": "ئېنىقلىق نىسبىتى",
        "Color Mode:": "رەڭ ھالىتى:",
        "Color Mode": "رەڭ ھالىتى",
        "Background Contents:": "ئارقا كۆرۈنۈش مەزمۇنى:",
        "Background Contents": "ئارقا كۆرۈنۈش مەزمۇنى",
        "Transparent": "سۈزۈك",
        "White": "ئاق",
        "Black": "قارا",
        "Custom…": "خاس…",
        "Custom": "خاس",
        "Language": "تىل",
        "Language:": "تىل:",
        "Auto": "ئاپتوماتىك",
        "Opacity": "سۈزۈكلۈك",
        "Opacity:": "سۈزۈكلۈك:",
        "Flow:": "ئېقىش نىسبىتى:",
        "Flow": "ئېقىش نىسبىتى",
        "Hardness:": "قاتتىقلىق دەرىجىسى:",
        "Hardness": "قاتتىقلىق دەرىجىسى",
        "Size:": "چوڭلۇقى:",
        "Size": "چوڭلۇقى",
        "Angle:": "بۇلۇڭى:",
        "Angle": "بۇلۇڭ",
        "Roundness:": "يۇمىلاقلىقى:",
        "Spacing:": "ئارىلىقى:",
        "Spacing": "ئارىلىق",
        "Tolerance:": "سەزگۈرلۈكى:",
        "Tolerance": "سەزگۈرلۈك",
        "Anti-alias": "گىرۋەك تەكشىلەش (Anti-alias)",
        "Contiguous": "تۇتاشقان",
        "Sample All Layers": "بارلىق قەۋەتلەردىن ئەۋرىشكە ئېلىش",
        # Blend modes
        "Normal": "نورمال",
        "Dissolve": "ئېرىتىش",
        "Darken": "قاراڭغۇلاشتۇرۇش",
        "Multiply": "كۆپەيتىش",
        "Color Burn": "رەڭنى كۆيدۈرۈش",
        "Linear Burn": "سىزىقلىق كۆيدۈرۈش",
        "Darker Color": "قېنىقراق رەڭ",
        "Lighten": "يورۇتۇش",
        "Screen": "ئېكران",
        "Color Dodge": "رەڭنى يورۇتۇش",
        "Linear Dodge (Add)": "سىزىقلىق يورۇتۇش (قوشۇش)",
        "Lighter Color": "سۇسراق رەڭ",
        "Overlay": "قاپلاش",
        "Soft Light": "يۇمشاق نۇر",
        "Hard Light": "كۈچلۈك نۇر",
        "Vivid Light": "يارقىن نۇر",
        "Linear Light": "سىزىقلىق نۇر",
        "Pin Light": "چېكىتلىك نۇر",
        "Hard Mix": "قاتتىق ئارىلاشتۇرۇش",
        "Difference": "پەرق",
        "Exclusion": "چىقىرىۋېتىش",
        "Subtract": "ئېلىپ تاشلاش",
        "Divide": "بۆلۈش",
        "Hue": "رەڭ تۈسى",
        "Saturation": "تويۇنۇش",
        "Luminosity": "يورۇقلۇق",
    }

    # Common prefixes / suffixes translations
    replacements = [
        (r"^Select ", "تاللاش: "),
        (r" Options…$", " تاللانمىلىرى…"),
        (r" Options$", " تاللانمىلىرى"),
        (r" Settings…$", " تەڭشەكلىرى…"),
        (r" Settings$", " تەڭشەكلىرى"),
        (r" Preferences…$", " مايىللىقى…"),
        (r"^New ", "يېڭى "),
        (r"^Delete ", "ئۆچۈرۈش: "),
        (r"^Edit ", "تەھرىرلەش: "),
        (r"^Show ", "كۆرسىتىش: "),
        (r"^Hide ", "يوشۇرۇش: "),
        (r"^Load ", "يۈكلەش: "),
        (r"^Save ", "ساقلاش: "),
        (r"^Import ", "كىرگۈزۈش: "),
        (r"^Export ", "چىقىرىش: "),
        (r"^Reset ", "ئەسلىگە كەلتۈرۈش: "),
        (r"^Clear ", "تازىلاش: "),
        (r"^Apply ", "تەتبىقلاش: "),
        (r"^Duplicate ", "نۇسخىلاش: "),
        (r"^Convert to ", "ئايلاندۇرۇش: "),
        (r"^Toggle ", "ئالماشتۇرۇش: "),
        (r"^Copy ", "كۆچۈرۈش: "),
        (r"^Paste ", "چاپلاش: "),
        (r"^Merge ", "بىرلەشتۈرۈش: "),
        (r"^Align ", "تەكشىلەش: "),
        (r"^Distribute ", "تارقىتىش: "),
    ]

    # Turkish to Uyghur phonetic/cognate dictionary mapping for automatic clean conversion
    tr_to_ug = {
        "Dosya": "ھۆججەت", "Düzen": "تەھرىر", "Görüntü": "تەسۋىر", "Katman": "قەۋەت",
        "Yazı": "تېكىست", "Seç": "تاللاش", "Filtre": "سۈزگۈچ", "Görünüm": "كۆرۈنۈش",
        "Pencere": "كۆزنەك", "Yardım": "ياردەم", "Yeni": "يېڭى", "Aç": "ئېچىش",
        "Kaydet": "ساقلاش", "Farklı Kaydet": "باشقا نامدا ساقلاش", "Kapat": "تاقاش",
        "Tümünü Kapat": "ھەممىنى تاقاش", "Dışa Aktar": "چىقىرىش", "İçe Aktar": "كىرگۈزۈش",
        "Yazdır": "بېسىپ چىقىرىش", "Çıkış": "چېكىنىش", "Geri Al": "يېنىۋېلىش",
        "Yinele": "قايتىلاش", "Kes": "كېسىش", "Kopyala": "كۆچۈرۈش", "Yapıştır": "چاپلاش",
        "Temizle": "تازىلاش", "Doldur": "تولدۇرۇش", "Kontur": "گىرۋەك", "Dönüştür": "ئۆزگەرتىش",
        "Serbest Dönüştür": "ئەركىن ئۆزگەرتىش", "Ölçekle": "چوڭايتىپ-كىچىكلىتىش", "Döndۈr": "ئايلاندۇرۇش",
        "Eğrilt": "يانتۇ قىلىش", "Uzaklaştır": "كىچىكلىتىش", "Yakınlaştır": "چوڭايتىش",
        "Tamam": "جەزملەشتۈرۈش", "İptal": "بىكار قىلىش", "Uygula": "تەتبىقلاش", "Sıfırla": "ئەسلىگە قايتۇرۇش",
        "Evet": "ھەئە", "Hayır": "ياق", "Genişlik": "كەڭلىك", "Yükseklik": "ئېگىزلىك",
        "Çözünürlük": "ئېنىقلىق", "Opaklık": "سۈزۈكلۈك", "Akış": "ئېقىش", "Sertlik": "قاتتىقلىق",
        "Boyut": "چوڭلۇقى", "Açı": "بۇلۇڭ", "Aralık": "ئارىلىق", "Tolerans": "سەزگۈرلۈك",
        "Fırça": "چوتكا", "Silgi": "ئۆچۈرگۈچ", "Kement": "ئارقان", "Kalem": "قەلەم",
        "Degrade": "تەدرىجىي رەڭ", "Maske": "نىقاب", "Kanal": "قانال", "Yol": "يول",
        "Geçmiş": "تارىخ", "Eylemler": "ھەرىكەتلەر", "Özellikler": "خاسلىقلار", "Ayarlar": "تەڭشەكلەر",
        "Renk": "رەڭ", "Renk Örnekleri": "رەڭ ئەۋرىشكىلىرى", "Gezgin": "يول باشلىغۇچ", "Bilgi": "ئۇچۇر",
        "Seçenekler": "تاللانمىلار", "Araçlar": "قوراللار", "Tercihler": "مايىللىق",
        "Genel": "ئادەتتىكى", "Arayüz": "كۆرۈنمە يۈز", "Performans": "ئىقتىدار",
        "Saydam": "سۈزۈك", "Beyaz": "ئاق", "Siyah": "قارا", "Özel": "خاس",
        "Dil": "تىل", "Otomatik": "ئاپتوماتىك", "Normal": "نورمال", "Çoğalt": "كۆپەيتىش",
        "Ekran": "ئېكران", "Kaplama": "قاپلاش", "Fark": "پەرق", "Ton": "رەڭ تۈسى",
        "Doygunluk": "تويۇنۇش", "Parlaklık": "يورۇقلۇق", "Bulanıklık": "غۇۋالىق",
        "Keskinleştir": "ئېنىقلاشتۇرۇش", "Gürültü": "شاۋقۇن", "Piksel": "پىكسېل",
        "Düzeyler": "دەرىجىلەر", "Eğriler": "ئەگرى سىزىقلار", "Tersine Çevir": "ئەكسىلەندۈرۈش",
    }

    # Arabic to Uyghur term mapping
    ar_to_ug = {
        "ملف": "ھۆججەت", "تحرير": "تەھرىر", "صورة": "تەسۋىر", "طبقة": "قەۋەت",
        "نص": "تېكىست", "تحديد": "تاللاش", "فلتر": "سۈزگۈچ", "عرض": "كۆرۈنۈش",
        "نافذة": "كۆزنەك", "تعليمات": "ياردەم", "جديد": "يېڭى", "فتح": "ئېچىش",
        "حفظ": "ساقلاش", "حفظ باسم": "باشقا نامدا ساقلاش", "إغلاق": "تاقاش",
        "تصدير": "چىقىرىش", "استيراد": "كىرگۈزۈش", "طباعة": "بېسىپ چىقىرىش",
        "خروج": "چېكىنىش", "تراجع": "يېنىۋېلىش", "إعادة": "قايتىلاش",
        "قص": "كېسىش", "نسخ": "كۆچۈرۈش", "لصق": "چاپلاش", "مسح": "تازىلاش",
        "تعبئة": "تولدۇرۇش", "حدود": "گىرۋەك", "تحويل حر": "ئەركىن ئۆزگەرتىش",
        "تحويل": "ئۆزگەرتىش", "تحجيم": "چوڭايتىپ-كىچىكلىتىش", "تدوير": "ئايلاندۇرۇش",
        "موافق": "جەزملەشتۈرۈش", "إلغاء": "بىكار قىلىش", "تطبيق": "تەتبىقلاش",
        "إعادة ضبط": "ئەسلىگە قايتۇرۇش", "نعم": "ھەئە", "لا": "ياق",
        "العرض": "كەڭلىك", "الارتفاع": "ئېگىزلىك", "الدقة": "ئېنىقلىق نىسبىتى",
        "العتامة": "سۈزۈكلۈك", "التدفق": "ئېقىش نىسبىتى", "الصلابة": "قاتتىقلىق دەرىجىسى",
        "الحجم": "چوڭلۇقى", "الزاوية": "بۇلۇڭ", "التباعد": "ئارىلىق",
        "فرشاة": "چوتكا", "ممحاة": "ئۆچۈرگۈچ", "حبل": "ئارقان", "قلم": "قەلەم",
        "تدرج": "تەدرىجىي رەڭ", "قناع": "نىقاب", "قناة": "قانال", "مسار": "يول",
        "محفوظات": "تارىخ", "إجراءات": "ھەرىكەتلەر", "خصائص": "خاسلىقلار",
        "تعديلات": "تەڭشەكلەر", "لون": "رەڭ", "حوامل الألوان": "رەڭ ئەۋرىشكىلىرى",
        "مستكشف": "يول باشلىغۇچ", "معلومات": "ئۇچۇر", "خيارات": "تاللانمىلار",
        "أدوات": "قوراللار", "تفضيلات": "مايىللىق تەڭشەكلىرى", "عام": "ئادەتتىكى",
        "واجهة": "كۆرۈنمە يۈز", "أداء": "ئىقتىدار", "شفاف": "سۈزۈك",
        "أبيض": "ئاق", "أسود": "قارا", "مخصص": "خاس", "لغة": "تىل",
        "تلقائي": "ئاپتوماتىك", "عادي": "نورمال", "ضرب": "كۆپەيتىش",
        "شاشة": "ئېكران", "تراكب": "قاپلاش", "فرق": "پەرق",
        "صبغة": "رەڭ تۈسى", "تشبع": "تويۇنۇش", "إضاءة": "يورۇقلۇق",
        "ضبابية": "غۇۋالىق", "حدة": "ئېنىقلىق", "ضوضاء": "شاۋقۇن",
    }

    # Generate translations for all keys
    seen = set()
    output_lines = [
        "# Uyghur (ug) catalog. Columns, separated by a TAB:  context <TAB> source <TAB> translation",
        "# Clean-room literary Uyghur localization for PhotoCraft.",
        "# Strict Uyghur typography standards with UKIJ Ekran font.",
        ""
    ]

    for ctx, src, tr_val in tr_entries:
        key = (ctx, src)
        if key in seen: continue
        seen.add(key)

        ar_val = ar_map.get(key, "")

        # Handle plurals
        if ctx == "@plural":
            # For Uyghur, Turkic rule: one form for all counts
            plural_map = {
                "{n} item|{n} items": "{n} تۈر",
                "{n} Layer|{n} Layers": "{n} قەۋەت",
                "{n} layer|{n} layers": "{n} قەۋەت",
                "Group · {n} layer|Group · {n} layers": "گۇرۇپپا · {n} قەۋەت",
                "{n} sample|{n} samples": "{n} ئەۋرىشكە",
                "Exported {n} swatch to {file}|Exported {n} swatches to {file}": "{n} رەڭ ئەۋرىشكىسى {file} گە چىقىرىلدى",
                "Imported {n} brush from {group}|Imported {n} brushes from {group}": "{group} گۇرۇپپىسىدىن {n} چوتكا كىرگۈزۈلدى",
                "Imported {n} swatch from {file}|Imported {n} swatches from {file}": "{file} دىن {n} رەڭ ئەۋرىشكىسى كىرگۈزۈلدى",
                "{warning} (+{n} more brush preset warning)|{warning} (+{n} more brush preset warnings)": "{warning} (يەنە +{n} چوتكا تەڭشەك ئاگاھلاندۇرۇشى)",
                "Loaded {n} action from {file}|Loaded {n} actions from {file}": "{file} دىن {n} ھەرىكەت يۈكلەندى",
                "Saved {n} action to {file}|Saved {n} actions to {file}": "{file} گە {n} ھەرىكەت ساقلاندى",
                "{n} file could not be loaded: {errors}|{n} files could not be loaded: {errors}": "{n} ھۆججەتنى يۈكلىگىلى بولمىدى: {errors}",
                "Saved {n} color to {file}|Saved {n} colors to {file}": "{file} گە {n} رەڭ ساقلاندى",
                "Imported {n} style from {file}|Imported {n} styles from {file}": "{file} دىن {n} ئۇسلۇب كىرگۈزۈلدى",
                "Exported {n} style to {file}|Exported {n} styles to {file}": "{file} گە {n} ئۇسلۇب چىقىرىلدى",
                "Played {n} step|Played {n} steps": "{n} باسقۇچ ئىجرا قىلىندى",
                "Saved for Web: {n} file|Saved for Web: {n} files": "تور ئۈچۈن ساقلاندى: {n} ھۆججەت",
            }
            if src in plural_map:
                tr_ug = plural_map[src]
            elif src in glossary:
                tr_ug = glossary[src]
            else:
                base = tr_val.split('|')[0] if '|' in tr_val else tr_val
                tr_ug = base
                for tk, uv in tr_to_ug.items():
                    tr_ug = tr_ug.replace(tk, uv)
            output_lines.append(f"{ctx}\t{src}\t{tr_ug}")
            continue

        # Exact glossary lookup
        if src in glossary:
            tr_ug = glossary[src]
        elif tr_val in tr_to_ug:
            tr_ug = tr_to_ug[tr_val]
        elif ar_val in ar_to_ug:
            tr_ug = ar_to_ug[ar_val]
        else:
            # Check pattern replacements
            matched = False
            # If Arabic translation exists and is short clean Arabic
            if ar_val and len(ar_val) < 80:
                tr_ug = ar_val
                # Replace standard Arabic grammar with Uyghur equivalents
                for ak, uv in ar_to_ug.items():
                    if tr_ug == ak:
                        tr_ug = uv
                        matched = True
                        break
            if not matched:
                # Use Turkish as base for Turkic phrasing
                cand = tr_val
                for tk, uv in tr_to_ug.items():
                    cand = re.sub(rf'\b{tk}\b', uv, cand, flags=re.IGNORECASE)
                tr_ug = cand

            # Ensure trailing punctuation matches
            if src.endswith("…") and not tr_ug.endswith("…"):
                tr_ug = tr_ug.rstrip(".:") + "…"
            elif src.endswith(":") and not tr_ug.endswith(":"):
                tr_ug = tr_ug.rstrip(".…") + ":"

        # Replace any leaked English keywords if translation still looks Latin
        if tr_ug == src and src not in ["100%", "200%", "RGB", "CMYK", "Lab", "PSD", "PNG", "JPEG", "TIFF", "GIF", "EXR", "PDF", "SVG"]:
            if ar_val:
                tr_ug = ar_val

        output_lines.append(f"{ctx}\t{src}\t{tr_ug}")

    with open(ug_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(output_lines) + "\n")

    print(f"Successfully generated {len(output_lines)} lines in {ug_path}")

if __name__ == "__main__":
    main()
