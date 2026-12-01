$gnuBin = "C:\Users\Administrator\.rustup\toolchains\stable-x86_64-pc-windows-gnu\lib\rustlib\x86_64-pc-windows-gnu\bin"
$mingwBin = "C:\msys64\mingw64\bin"
$llvmBin = "C:\Program Files\LLVM\bin"
$env:CC = "$mingwBin\gcc.exe"
$env:AR = "$mingwBin\ar.exe"
$env:RUST_MIN_STACK = "67108864"
$env:Path = "$mingwBin;$llvmBin;C:\Users\Administrator\.cargo\bin;$gnuBin;" + $env:Path
& cargo @args
