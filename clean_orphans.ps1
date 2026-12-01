$deps = "D:\UY-PPT\photocraft-main\target\release\deps"
$rmetas = Get-ChildItem "$deps\*.rmeta"
$count = 0
foreach ($r in $rmetas) {
    $rlib = $r.FullName.Substring(0, $r.FullName.Length - 6) + ".rlib"
    if (-not (Test-Path $rlib)) {
        Remove-Item $r.FullName -Force
        $count++
    }
}
Write-Host "Removed $count orphan rmeta files."
