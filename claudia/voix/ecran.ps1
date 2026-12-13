param([Parameter(Mandatory)][string]$Sortie)
# Capture la fenetre d'Elite Dangerous seulement, et seulement si elle est au premier plan
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;using System.Runtime.InteropServices;
public class W{public struct R{public int L,T,Rr,B;} public struct P{public int X,Y;}
[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);
[DllImport("user32.dll")]public static extern bool ClientToScreen(IntPtr h,ref P p);}
'@
[void][W]::SetProcessDPIAware()
$h=[W]::GetForegroundWindow(); $id=0; [void][W]::GetWindowThreadProcessId($h,[ref]$id)
$n=(Get-Process -Id $id).ProcessName
if($n -notlike 'EliteDangerous*'){'jeu pas au premier plan, aucune capture'; exit 1}
$r=New-Object W+R; $p=New-Object W+P; [void][W]::GetClientRect($h,[ref]$r); [void][W]::ClientToScreen($h,[ref]$p)
$b=New-Object Drawing.Bitmap $r.Rr,$r.B; $g=[Drawing.Graphics]::FromImage($b); $g.CopyFromScreen($p.X,$p.Y,0,0,$b.Size)
$w=1600; $k=New-Object Drawing.Bitmap $b,$w,([int]($r.B*$w/$r.Rr))
$k.Save($Sortie,[Drawing.Imaging.ImageFormat]::Jpeg); "ok $($r.Rr)x$($r.B)"
