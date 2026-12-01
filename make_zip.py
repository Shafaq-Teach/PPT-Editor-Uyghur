import shutil
import os

src = r'D:\UY-PPT\DeckCraft-Uyghur-Windows'
dst = r'D:\UY-PPT\DeckCraft-Uyghur-v0.16.0-Windows'

print("Creating zip archive...")
shutil.make_archive(dst, 'zip', src)
zip_path = dst + '.zip'
print("Created:", zip_path, "Size:", os.path.getsize(zip_path))
