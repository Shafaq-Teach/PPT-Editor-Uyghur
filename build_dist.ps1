$dist = "D:\UY-PPT\DeckCraft-Uyghur-Windows"
New-Item -ItemType Directory -Force -Path $dist | Out-Null
New-Item -ItemType Directory -Force -Path "$dist\fonts" | Out-Null
New-Item -ItemType Directory -Force -Path "$dist\templates" | Out-Null
New-Item -ItemType Directory -Force -Path "$dist\docs" | Out-Null

# Copy binaries
Copy-Item "D:\UY-PPT\deckcraft-bin\deckcraft-0.16.0-windows-x64-portable\deckcraft.exe" $dist -Force
Copy-Item "D:\UY-PPT\deckcraft-bin\deckcraft-0.16.0-windows-x64-portable\deckcraft-cli.exe" $dist -Force

# Copy fonts
Copy-Item "C:\Windows\Fonts\UKIJEkran*.ttf" "$dist\fonts" -Force
Copy-Item "D:\UY-PPT\Amiri-*.ttf" "$dist\fonts" -Force

# Copy sample presentations
Copy-Item "D:\UY-PPT\test_output\uyghur_arabic_showcase.deckcraft" "$dist\templates\Uyghur-Arabic-Showcase.deckcraft" -Force
Copy-Item "D:\UY-PPT\test_output\uyghur_arabic_showcase.pptx" "$dist\templates\Uyghur-Arabic-Showcase.pptx" -Force
Copy-Item "D:\UY-PPT\test_output\uyghur_arabic_showcase.pdf" "$dist\templates\Uyghur-Arabic-Showcase.pdf" -Force

Write-Output "Distribution files copied successfully"
