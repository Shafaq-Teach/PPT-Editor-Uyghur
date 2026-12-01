import ctypes
from ctypes import wintypes
import time
import subprocess
import os

user32 = ctypes.windll.user32

exe_path = r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\photocraft.exe'
print("Launching PhotoCraft...")
proc = subprocess.Popen([exe_path], cwd=r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic')

time.sleep(5)

# Find window and bring to foreground & maximize
def enum_windows_proc(h, extra):
    length = user32.GetWindowTextLengthW(h)
    if length > 0:
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(h, buff, length + 1)
        title = buff.value
        if "PhotoCraft" in title:
            print(f"Bringing window to front: hwnd={h}")
            user32.ShowWindow(h, 3) # SW_MAXIMIZE = 3
            user32.SetForegroundWindow(h)
            return False
    return True

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows(WNDENUMPROC(enum_windows_proc), 0)

time.sleep(2)

# Take screen capture
subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", r"D:\UY-PPT\take_screen.ps1"], check=True)
print("Screen capture done!")

proc.terminate()
try:
    proc.wait(timeout=3)
except Exception:
    proc.kill()
