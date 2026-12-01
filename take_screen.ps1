Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bitmap = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($bounds.X, $bounds.Y, 0, 0, $bitmap.Size)
$bitmap.Save("D:\UY-PPT\screenshot_photocraft.png", [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()

Copy-Item "D:\UY-PPT\screenshot_photocraft.png" "C:\Users\Administrator\.gemini\antigravity\brain\4bbaf2d2-15b6-4e0f-a385-c047832cb22f\screenshot_photocraft.png" -Force
Write-Host "Screenshot captured and copied successfully."
