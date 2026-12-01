$mingw = "C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin"
$cargo = "C:\Users\Administrator\.cargo\bin"
$env:PATH = "$mingw;$cargo;$env:PATH"

Set-Location "D:\UY-PPT\deckcraft-main"
& "$cargo\cargo.exe" check -p deckcraft-ui-egui
