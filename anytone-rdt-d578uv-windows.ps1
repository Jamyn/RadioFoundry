# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Reads and presses windows from outside, with Windows' own messages. Load it with . and set $Out and $before first.
function Clean($t){ (("$t" -replace '&','') -replace '[<>]','').Trim() }
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using System.Text;
public static class W {
  delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr w, P p, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern IntPtr GetMenu(IntPtr h);
  [DllImport("user32.dll")] static extern IntPtr GetSubMenu(IntPtr m, int i);
  [DllImport("user32.dll")] static extern int GetMenuItemCount(IntPtr m);
  [DllImport("user32.dll")] static extern uint GetMenuItemID(IntPtr m, int i);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetMenuString(IntPtr m, uint i, StringBuilder s, int n, uint f);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  public static List<string> Menu(IntPtr h){ var a=new List<string>(); IntPtr m=GetMenu(h); if(m!=IntPtr.Zero) Walk(m,"",a,0); return a; }
  static void Walk(IntPtr m, string path, List<string> a, int d){ if(d>5) return; int n=GetMenuItemCount(m); for(int i=0;i<n;i++){ var s=new StringBuilder(256); GetMenuString(m,(uint)i,s,256,0x400);
    IntPtr sub=GetSubMenu(m,i); string t=path+"/"+s; a.Add((sub==IntPtr.Zero ? GetMenuItemID(m,i).ToString() : "sub")+"\t"+t); if(sub!=IntPtr.Zero) Walk(sub,t,a,d+1); } }
  public static List<IntPtr> Top(){ var a=new List<IntPtr>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)) a.Add(h); return true; }, IntPtr.Zero); return a; }
  public static List<IntPtr> Kids(IntPtr w){ var a=new List<IntPtr>(); EnumChildWindows(w,(h,l)=>{ if(IsWindowVisible(h)) a.Add(h); return true; }, IntPtr.Zero); return a; }
  public static string Class(IntPtr h){ var s=new StringBuilder(256); GetClassName(h,s,256); return s.ToString(); }
  public static string Text(IntPtr h){ IntPtr r; if(SendMessageTimeout(h,0x0E,IntPtr.Zero,IntPtr.Zero,2,2000,out r)==IntPtr.Zero) return ""; int n=(int)r+1;
    var s=new StringBuilder(n); SendMessageTimeout(h,0x0D,(IntPtr)n,s,2,5000,out r); return s.ToString(); }
}
'@
function Items { foreach($w in [W]::Top()){ if($before -contains $w){ continue }; foreach($h in @($w)+@([W]::Kids($w))){ [pscustomobject]@{H=$h;Window=$w;Class=[W]::Class($h);Text=[W]::Text($h);Enabled=[W]::IsWindowEnabled($h)} } } }
function Shot($name){ $b=[Windows.Forms.SystemInformation]::VirtualScreen; $p=New-Object Drawing.Bitmap $b.Width,$b.Height; $g=[Drawing.Graphics]::FromImage($p)
    $g.CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size); $p.Save("$Out\$name.png"); $g.Dispose(); $p.Dispose() }
function Keep($items,$what){ $script:n++; $f='{0:00}-{1}' -f $script:n,$what; Shot $f; $items | ForEach-Object { "[$($_.Class)] window=$($_.Window) enabled=$($_.Enabled)`r`n$($_.Text)`r`n" } | Set-Content -Encoding UTF8 "$Out\$f.txt"; "page $($script:n): $what" }
function Press($items,$pattern){ $b=@($items | Where-Object { $_.Class -match 'button' -and $_.Enabled -and (Clean $_.Text) -match $pattern })[0]; if($b){ [void][W]::PostMessage($b.H,0xF5,[IntPtr]::Zero,[IntPtr]::Zero); $true } else { $false } }
function Signature($i){ ($i | ForEach-Object { "$($_.Class)|$($_.Text)|$($_.Enabled)" }) -join "`n" }
