import re

with open(r'D:\UY-PPT\photocraft-main\Cargo.lock', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all packages that depend on "windows"
for block in content.split('[[package]]'):
    if 'name = "windows"' in block and 'version = "0.62.2"' in block:
        print("=== windows package ===")
        print(block[:500])
    if '"windows"' in block or '"windows 0.62' in block:
        name_match = re.search(r'name = "([^"]+)"', block)
        if name_match and name_match.group(1) != "windows":
            print(f"Dependent: {name_match.group(1)}")
