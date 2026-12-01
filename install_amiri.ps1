$fontsDir = "$env:LOCALAPPDATA\Microsoft\Windows\Fonts"
if (-not (Test-Path $fontsDir)) {
    New-Item -ItemType Directory -Force -Path $fontsDir | Out-Null
}
Copy-Item "D:\UY-PPT\Amiri-Regular.ttf" $fontsDir -Force
Copy-Item "D:\UY-PPT\Amiri-Bold.ttf" $fontsDir -Force

$regPath = "HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts"
Set-ItemProperty -Path $regPath -Name "Amiri (TrueType)" -Value "$fontsDir\Amiri-Regular.ttf" -Force
Set-ItemProperty -Path $regPath -Name "Amiri Bold (TrueType)" -Value "$fontsDir\Amiri-Bold.ttf" -Force

Write-Output "Fonts installed and registered successfully"
