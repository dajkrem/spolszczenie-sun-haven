# Wlacza konsole tworcow w Sun Haven jednym klawiszem F8.
# Dziala tylko wtedy, gdy okno gry jest na wierzchu. Niczego nie instaluje ani nie zmienia w plikach gry.
# Koniec pracy: zamknij to okno.
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class Klawisze {
    [StructLayout(LayoutKind.Sequential)] struct KEYBDINPUT { public ushort vk; public ushort scan; public uint flags; public uint time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] struct MOUSEINPUT { public int dx; public int dy; public uint data; public uint flags; public uint time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] struct DANE { [FieldOffset(0)] public MOUSEINPUT mysz; [FieldOffset(0)] public KEYBDINPUT klaw; }
    [StructLayout(LayoutKind.Sequential)] struct INPUT { public uint type; public DANE d; }
    [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] i, int size);
    [DllImport("user32.dll")] static extern short GetAsyncKeyState(int vk);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    public static bool Wcisniety(int vk) { return (GetAsyncKeyState(vk) & 0x8000) != 0; }
    public static uint ProcesNaWierzchu() { uint p; GetWindowThreadProcessId(GetForegroundWindow(), out p); return p; }
    public static bool Klawisz(ushort scan, bool pusc) {
        INPUT[] i = new INPUT[1];
        i[0].type = 1;
        i[0].d.klaw.scan = scan;
        i[0].d.klaw.flags = pusc ? 0x000Au : 0x0008u;
        return SendInput(1, i, Marshal.SizeOf(typeof(INPUT))) == 1;
    }
}
"@
# kody klawiszy: lewy Shift, W, A, S, D, Z
$skrot = 0x2A, 0x11, 0x1E, 0x1F, 0x20, 0x2C
$F8 = 0x77
Write-Host 'Gotowe. W grze otworz ustawienia (Esc) i nacisnij F8.'
Write-Host 'Zostaw to okno otwarte. Zamknij je po testach.'
while ($true) {
    if ([Klawisze]::Wcisniety($F8)) {
        $p = Get-Process -Id ([Klawisze]::ProcesNaWierzchu()) -ErrorAction SilentlyContinue
        if ($p -and $p.ProcessName -eq 'Sun Haven') {
            try {
                foreach ($k in $skrot) { [void][Klawisze]::Klawisz($k, $false); Start-Sleep -Milliseconds 60 }
                Start-Sleep -Milliseconds 1500
            } finally {
                foreach ($k in $skrot) { [void][Klawisze]::Klawisz($k, $true) }
            }
            Write-Host ("{0:HH:mm:ss} skrot wyslany" -f (Get-Date))
        }
        while ([Klawisze]::Wcisniety($F8)) { Start-Sleep -Milliseconds 50 }
    }
    Start-Sleep -Milliseconds 50
}
