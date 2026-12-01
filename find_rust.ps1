Get-ChildItem -Path "C:\Users" -Filter "rustup.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object FullName
Get-ChildItem -Path "C:\Program Files" -Filter "rustup.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object FullName
Get-ChildItem -Path "C:\Program Files (x86)" -Filter "rustup.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object FullName
Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*" | Where-Object { $_.DisplayName -match "Rust" } | Select-Object DisplayName, InstallLocation
Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*" | Where-Object { $_.DisplayName -match "Rust" } | Select-Object DisplayName, InstallLocation
