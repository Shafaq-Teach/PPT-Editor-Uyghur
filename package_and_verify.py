import os
import json
import zipfile
import shutil

appdata = os.environ.get('APPDATA', r'C:\Users\Administrator\AppData\Roaming')
photocraft_appdata = os.path.join(appdata, 'Photocraft')
os.makedirs(photocraft_appdata, exist_ok=True)

pref_content = {"interface": {"language": "ug"}}

# Write preferences to APPDATA
with open(os.path.join(photocraft_appdata, 'preferences.json'), 'w', encoding='utf-8') as f:
    json.dump(pref_content, f, indent=2)
print("Updated APPDATA preferences.json")

# Write to D:\UY-PPT\PhotoCraftData
os.makedirs(r'D:\UY-PPT\PhotoCraftData', exist_ok=True)
with open(r'D:\UY-PPT\PhotoCraftData\preferences.json', 'w', encoding='utf-8') as f:
    json.dump(pref_content, f, indent=2)

with open(r'D:\UY-PPT\portable.txt', 'w', encoding='utf-8') as f:
    f.write('portable')

# Write to D:\UY-PPT\PhotoCraft-Uyghur-Arabic
os.makedirs(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\PhotoCraftData', exist_ok=True)
with open(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\PhotoCraftData\preferences.json', 'w', encoding='utf-8') as f:
    json.dump(pref_content, f, indent=2)

with open(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\portable.txt', 'w', encoding='utf-8') as f:
    f.write('portable')

print("Preferences and portable markers configured.")

# Re-package zip D:\UY-PPT\PhotoCraft-Uyghur-Arabic-Windows.zip
zip_path = r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic-Windows.zip'
print(f"Creating zip at {zip_path}...")
with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.write(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\photocraft.exe', arcname='photocraft.exe')
    z.write(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\portable.txt', arcname='portable.txt')
    z.write(r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\PhotoCraftData\preferences.json', arcname='PhotoCraftData/preferences.json')

size_mb = os.path.getsize(zip_path) / (1024 * 1024)
print(f"Successfully packaged {zip_path}: {size_mb:.2f} MB")
