import uharfbuzz as hb

blob = hb.Blob.from_file_path(r'C:\Windows\Fonts\UKIJEkran.ttf')
face = hb.Face(blob)
font = hb.Font(face)

text = "ئىستراتېگىيەلىك تەھلىل"

for lang in ["ar", "ug", None]:
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if lang:
        buf.language = lang
    buf.direction = 'rtl'
    hb.shape(font, buf)
    glyph_names = [font.glyph_to_string(info.codepoint) for info in buf.glyph_infos]
    print(f"Lang={lang}: {glyph_names}")
