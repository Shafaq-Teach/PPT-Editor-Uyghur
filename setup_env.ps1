$mingw = "C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin"
$cargo = "C:\Users\Administrator\.cargo\bin"

$current = [System.Environment]::GetEnvironmentVariable("Path", "User")
if ($current -notlike "*mingw64\bin*") {
    [System.Environment]::SetEnvironmentVariable("Path", "$mingw;$cargo;$current", "User")
}

Write-Output "User PATH updated"
& "$mingw\gcc.exe" --version | Select-Object -First 1
& "$cargo\cargo.exe" --version
