Stop-Process -Name "deckcraft","PPT Editor" -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

$gnuBin = "C:\Users\Administrator\.rustup\toolchains\stable-x86_64-pc-windows-gnu\lib\rustlib\x86_64-pc-windows-gnu\bin"
$mingw = "C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin"
$cargo = "C:\Users\Administrator\.cargo\bin"
$env:PATH = "$mingw;$cargo;$gnuBin;$env:PATH"
$env:CARGO_BUILD_JOBS = "1"
$env:DECKCRAFT_REQUIRE_WINRES = "1"

Set-Location "D:\UY-PPT\deckcraft-main"
Write-Output "Building incremental release PPT Editor.exe..."
& "$cargo\cargo.exe" build --release -j 1 -p deckcraft
if ($LASTEXITCODE -ne 0) {
    Write-Output "BUILD_FAILED $LASTEXITCODE"
    exit $LASTEXITCODE
}
Copy-Item "target\release\deckcraft.exe" "D:\UY-PPT\DeckCraft-Uyghur-Windows\PPT Editor.exe" -Force
Copy-Item "assets\app-icon\deckcraft.ico" "D:\UY-PPT\DeckCraft-Uyghur-Windows\PPT Editor.ico" -Force
Write-Output "INCREMENTAL_BUILD_SUCCESS"
