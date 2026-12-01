$proc = Get-Process -Id 2588 -ErrorAction SilentlyContinue
while ($proc -and -not $proc.HasExited) {
    Start-Sleep -Seconds 10
    $proc = Get-Process -Id 2588 -ErrorAction SilentlyContinue
    if ($proc) {
        Write-Output "Still compiling... Cargo CPU: $($proc.CPU)s"
    }
}
Write-Output "Cargo process 2588 finished."
if (Test-Path "D:\UY-PPT\deckcraft-main\target\release\deckcraft.exe") {
    Write-Output "SUCCESS: target\release\deckcraft.exe found!"
    Get-Item "D:\UY-PPT\deckcraft-main\target\release\deckcraft.exe" | Select-Object Name, Length, LastWriteTime
} else {
    Write-Output "Checking target\release directory:"
    Get-ChildItem "D:\UY-PPT\deckcraft-main\target\release\*.exe" -ErrorAction SilentlyContinue
}
