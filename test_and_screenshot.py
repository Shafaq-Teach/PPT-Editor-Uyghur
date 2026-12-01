import subprocess
import time
import os
import shutil

# Start photocraft.exe from portable directory
exe_path = r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\photocraft.exe'
print("Launching PhotoCraft...")
proc = subprocess.Popen([exe_path], cwd=r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic')

time.sleep(5) # Allow window to open and render

# Capture screenshot via PowerShell System.Drawing
ps_cmd = """
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap $screen.Width, $screen.Height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
$bitmap.Save("D:\\UY-PPT\\screenshot_photocraft.png", [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()
"""

subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
print("Screenshot captured successfully.")

# Terminate test process
proc.terminate()
try:
    proc.wait(timeout=3)
except Exception:
    proc.kill()

# Copy screenshot to artifact directory
artifact_dir = r'C:\Users\Administrator\.gemini\antigravity\brain\4bbaf2d2-15b6-4e0f-a385-c047832cb22f'
dest = os.path.join(artifact_dir, 'screenshot_photocraft.png')
shutil.copyfile(r'D:\UY-PPT\screenshot_photocraft.png', dest)
print(f"Copied screenshot to artifact dir: {dest}")
