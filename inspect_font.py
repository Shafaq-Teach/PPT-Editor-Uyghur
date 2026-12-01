from fontTools.ttLib import TTFont

font = TTFont(r'C:\Windows\Fonts\UKIJEkran.ttf')
print('Tables:', list(font.keys()))
if 'GSUB' in font:
    gsub = font['GSUB'].table
    for sr in gsub.ScriptList.ScriptRecord:
        lang_tags = [l.LangSysTag for l in sr.Script.LangSysRecord]
        print(f'Script {sr.ScriptTag}: DefaultLangSys={sr.Script.DefaultLangSys is not None}, LangSys={lang_tags}')
        if sr.Script.DefaultLangSys:
            feature_indices = sr.Script.DefaultLangSys.FeatureIndex
            feature_tags = [gsub.FeatureList.FeatureRecord[i].FeatureTag for i in feature_indices]
            print(f'  Default features: {feature_tags}')
else:
    print('No GSUB table!')

cmap = font.getBestCmap()
sample_chars = ['ئ', 'ا', 'ب', 'ت', 'ك', 'ل', 'م', 'ن', 'ھ', 'و', 'ۇ', 'ۆ', 'ۈ', 'ې', 'ى', 'ي']
print('Cmap check for Uyghur chars:')
for c in sample_chars:
    print(f'Char {c} (U+{ord(c):04X}): in cmap={ord(c) in cmap}')
