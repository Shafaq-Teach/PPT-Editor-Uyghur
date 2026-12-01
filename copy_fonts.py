import shutil
import os

target_dir = r"D:\UY-PPT\deckcraft-main\crates\ui-egui\fonts"
os.makedirs(target_dir, exist_ok=True)

shutil.copyfile(r"C:\Windows\Fonts\UKIJEkran.ttf", os.path.join(target_dir, "UKIJEkran.ttf"))
shutil.copyfile(r"D:\UY-PPT\Amiri-Regular.ttf", os.path.join(target_dir, "Amiri-Regular.ttf"))

print("Fonts copied to:", target_dir, os.listdir(target_dir))
