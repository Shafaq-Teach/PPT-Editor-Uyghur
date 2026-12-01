$signature = @"
using System;
using System.Runtime.InteropServices;

public class PageFileHelper {
    [StructLayout(LayoutKind.Sequential)]
    public struct UNICODE_STRING {
        public ushort Length;
        public ushort MaximumLength;
        public IntPtr Buffer;
    }

    [DllImport("ntdll.dll", CharSet = CharSet.Unicode)]
    public static extern int RtlInitUnicodeString(ref UNICODE_STRING DestinationString, string SourceString);

    [DllImport("ntdll.dll")]
    public static extern int NtCreatePagingFile(ref UNICODE_STRING PageFileName, ref long MinimumSize, ref long MaximumSize, int Priority);

    public static int Create(string path, long minBytes, long maxBytes) {
        UNICODE_STRING uStr = new UNICODE_STRING();
        RtlInitUnicodeString(ref uStr, path);
        return NtCreatePagingFile(ref uStr, ref minBytes, ref maxBytes, 0);
    }
}
"@

Add-Type -TypeDefinition $signature -ErrorAction SilentlyContinue

$path = "\??\C:\pagefile.sys"
$min = 8589934592L # 8 GB
$max = 17179869184L # 16 GB
$status = [PageFileHelper]::Create($path, $min, $max)
Write-Host ("NtCreatePagingFile status: 0x{0:X8}" -f $status)
