Stop-Process -Name "cargo","rustc","deckcraft","deckcraft-cli","PPT Editor" -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1

$gnuBin = "C:\Users\Administrator\.rustup\toolchains\stable-x86_64-pc-windows-gnu\lib\rustlib\x86_64-pc-windows-gnu\bin"
$mingw = "C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin"
$cargo = "C:\Users\Administrator\.cargo\bin"
$env:PATH = "$mingw;$cargo;$gnuBin;$env:PATH"
$env:CARGO_BUILD_JOBS = "1"
$env:DECKCRAFT_REQUIRE_WINRES = "1"

Set-Location "D:\UY-PPT\deckcraft-main"
Write-Output "Building release PPT Editor.exe (deckcraft)..."
& "$cargo\cargo.exe" build --release -j 1 -p deckcraft
if ($LASTEXITCODE -ne 0) {
    Write-Output "DECKCRAFT_BUILD_FAILED with code $LASTEXITCODE"
    exit $LASTEXITCODE
}
Copy-Item "target\release\deckcraft.exe" "D:\UY-PPT\DeckCraft-Uyghur-Windows\PPT Editor.exe" -Force
Remove-Item "D:\UY-PPT\DeckCraft-Uyghur-Windows\deckcraft.exe" -Force -ErrorAction SilentlyContinue
Remove-Item "D:\UY-PPT\DeckCraft-Uyghur-Windows\Uydeckcraft.exe" -Force -ErrorAction SilentlyContinue

Write-Output "Building release deckcraft-cli.exe..."
& "$cargo\cargo.exe" build --release -j 1 -p deckcraft-cli
if ($LASTEXITCODE -eq 0) {
    Copy-Item "target\release\deckcraft-cli.exe" "D:\UY-PPT\DeckCraft-Uyghur-Windows\deckcraft-cli.exe" -Force
    Write-Output "ALL_BUILD_SUCCESS"
} else {
    Write-Output "CLI_BUILD_FAILED with code $LASTEXITCODE"
    exit $LASTEXITCODE
}
