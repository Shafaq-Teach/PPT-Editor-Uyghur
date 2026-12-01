$ErrorActionPreference = 'Stop'

$csc = 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$wpf = 'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\WPF'
$src = 'D:\UY-PPT\installer\PPTEditorSetup.cs'
$payload = 'D:\UY-PPT\PPT-Editor-Uyghur-v0.16.0-Windows.zip'
$ico = 'D:\UY-PPT\deckcraft-main\assets\app-icon\deckcraft.ico'
$logo = 'D:\UY-PPT\deckcraft-main\assets\app-icon\hicolor\128x128\apps\ai.storyteller.deckcraft.png'
$yuksel = 'D:\UY-PPT\installer\yuksel_logo.png'
$fontReg = 'D:\UY-PPT\DeckCraft-Uyghur-Windows\fonts\UKIJEkran.ttf'
$fontBold = 'D:\UY-PPT\DeckCraft-Uyghur-Windows\fonts\UKIJEkran-Bold.ttf'
$out = 'D:\UY-PPT\PPT-Editor-Setup-v0.16.0.exe'

foreach ($f in @($payload, $ico, $logo, $yuksel, $fontReg, $fontBold)) {
  if (-not (Test-Path $f)) { throw "Missing asset: $f" }
}

& $csc /nologo /utf8output /codepage:65001 /optimize+ /target:winexe /platform:x64 `
  /win32icon:$ico `
  /out:$out `
  /reference:"$wpf\PresentationFramework.dll" `
  /reference:"$wpf\PresentationCore.dll" `
  /reference:"$wpf\WindowsBase.dll" `
  /reference:System.Xaml.dll `
  /reference:System.Windows.Forms.dll `
  /reference:System.IO.Compression.dll `
  /reference:System.IO.Compression.FileSystem.dll `
  /resource:"$payload,PPT_EDITOR_PAYLOAD.zip" `
  /resource:"$ico,PPT_EDITOR_ICON.ico" `
  /resource:"$logo,PPT_EDITOR_LOGO.png" `
  /resource:"$yuksel,YUKSEL_LOGO.png" `
  /resource:"$fontReg,UKIJ_EKRAN.ttf" `
  /resource:"$fontBold,UKIJ_EKRAN_BOLD.ttf" `
  $src

if ($LASTEXITCODE -ne 0) { throw "csc failed with $LASTEXITCODE" }

Get-Item $out | Select-Object FullName, Length, LastWriteTime | Format-List
