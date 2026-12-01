import ctypes
from ctypes import wintypes
import time
import subprocess
import os

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

# Launch photocraft
exe_path = r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic\photocraft.exe'
print("Launching PhotoCraft...")
proc = subprocess.Popen([exe_path], cwd=r'D:\UY-PPT\PhotoCraft-Uyghur-Arabic')
time.sleep(4)

# Find window
hwnd = 0
def enum_windows_proc(h, extra):
    global hwnd
    length = user32.GetWindowTextLengthW(h)
    if length > 0:
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(h, buff, length + 1)
        title = buff.value
        if "PhotoCraft" in title:
            print(f"Found PhotoCraft window: hwnd={h}, title='{title}'")
            hwnd = h
            return False
    return True

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows(WNDENUMPROC(enum_windows_proc), 0)

if hwnd:
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    print(f"Window rect: {w}x{h}")
    
    hdc_window = user32.GetWindowDC(hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_window)
    hbitmap = gdi32.CreateCompatibleBitmap(hdc_window, w, h)
    gdi32.SelectObject(hdc_mem, hbitmap)
    
    # PW_RENDERFULLCONTENT = 0x00000002
    res = user32.PrintWindow(hwnd, hdc_mem, 2)
    print(f"PrintWindow result: {res}")
    
    # Save bitmap to file
    # We can save it as BMP
    class BITMAPFILEHEADER(ctypes.Structure):
        _pack_ = 1
        _fields_ = [
            ("bfType", wintypes.WORD),
            ("bfSize", wintypes.DWORD),
            ("bfReserved1", wintypes.WORD),
            ("bfReserved2", wintypes.WORD),
            ("bfOffBits", wintypes.DWORD),
        ]

    class BITMAPINFOHEADER(ctypes.Structure):
        _pack_ = 1
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h  # top-down
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0

    buf_size = w * h * 4
    buf = (ctypes.c_byte * buf_size)()
    gdi32.GetDIBits(hdc_mem, hbitmap, 0, h, ctypes.byref(buf), ctypes.byref(bmi), 0)

    bmfh = BITMAPFILEHEADER()
    bmfh.bfType = 0x4D42  # 'BM'
    bmfh.bfOffBits = ctypes.sizeof(BITMAPFILEHEADER) + ctypes.sizeof(BITMAPINFOHEADER)
    bmfh.bfSize = bmfh.bfOffBits + buf_size

    bmp_path = r'D:\UY-PPT\screenshot_photocraft.bmp'
    with open(bmp_path, 'wb') as f:
        f.write(bytes(bmfh))
        f.write(bytes(bmi))
        f.write(bytes(buf))

    print(f"Saved {bmp_path} ({os.path.getsize(bmp_path)} bytes)")

    # Convert BMP to PNG using Pillow if available or PowerShell
    subprocess.run(["powershell", "-NoProfile", "-Command", f"""
    Add-Type -AssemblyName System.Drawing
    `$img = [System.Drawing.Image]::FromFile('{bmp_path}')
    `$img.Save('D:\\UY-PPT\\screenshot_photocraft.png', [System.Drawing.Imaging.ImageFormat]::Png)
    `$img.Dispose()
    """], check=True)

    artifact_dest = r'C:\Users\Administrator\.gemini\antigravity\brain\4bbaf2d2-15b6-4e0f-a385-c047832cb22f\screenshot_photocraft.png'
    import shutil
    shutil.copyfile(r'D:\UY-PPT\screenshot_photocraft.png', artifact_dest)
    print(f"Artifact copied to: {artifact_dest}")

    gdi32.DeleteObject(hbitmap)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(hwnd, hdc_window)
else:
    print("PhotoCraft window not found!")

proc.terminate()
try:
    proc.wait(timeout=3)
except Exception:
    proc.kill()
