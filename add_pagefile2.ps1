$signature = @"
using System;
using System.Runtime.InteropServices;
using System.Diagnostics;

public class PageFileHelper2 {
    [StructLayout(LayoutKind.Sequential)]
    public struct UNICODE_STRING {
        public ushort Length;
        public ushort MaximumLength;
        public IntPtr Buffer;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct TOKEN_PRIVILEGES {
        public int PrivilegeCount;
        public long Luid;
        public int Attributes;
    }

    [DllImport("ntdll.dll", CharSet = CharSet.Unicode)]
    public static extern int RtlInitUnicodeString(ref UNICODE_STRING DestinationString, string SourceString);

    [DllImport("ntdll.dll")]
    public static extern int NtCreatePagingFile(ref UNICODE_STRING PageFileName, ref long MinimumSize, ref long MaximumSize, int Priority);

    [DllImport("advapi32.dll", SetLastError = true)]
    public static extern bool OpenProcessToken(IntPtr ProcessHandle, int DesiredAccess, out IntPtr TokenHandle);

    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Auto)]
    public static extern bool LookupPrivilegeValue(string lpSystemName, string lpName, out long lpLuid);

    [DllImport("advapi32.dll", SetLastError = true)]
    public static extern bool AdjustTokenPrivileges(IntPtr TokenHandle, bool DisableAllPrivileges, ref TOKEN_PRIVILEGES NewState, int BufferLength, IntPtr PreviousState, IntPtr ReturnLength);

    public static int EnablePrivilegeAndCreate(string path, long minBytes, long maxBytes) {
        IntPtr hToken;
        if (OpenProcessToken(Process.GetCurrentProcess().Handle, 0x0020 | 0x0008, out hToken)) {
            TOKEN_PRIVILEGES tp = new TOKEN_PRIVILEGES();
            tp.PrivilegeCount = 1;
            tp.Attributes = 0x00000002; // SE_PRIVILEGE_ENABLED
            LookupPrivilegeValue(null, "SeCreatePagefilePrivilege", out tp.Luid);
            AdjustTokenPrivileges(hToken, false, ref tp, 0, IntPtr.Zero, IntPtr.Zero);
        }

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
$status = [PageFileHelper2]::EnablePrivilegeAndCreate($path, $min, $max)
Write-Host ("NtCreatePagingFile with privilege status: 0x{0:X8}" -f $status)
