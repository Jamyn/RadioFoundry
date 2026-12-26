# Lists every settings window of the CPS: fields, choices, limits, defaults and table columns.
param([string]$RunName='g77-survey',[switch]$FirstStart,[switch]$AllRadioTypes)
. "$PSScriptRoot\driver.ps1"
if(Test-Path $Out){ throw "already exists: $Out" }; New-Item -ItemType Directory $Out | Out-Null
Add-Type -ReferencedAssemblies Accessibility @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices; using Accessibility;
public class S {
  delegate bool P(IntPtr h, IntPtr l); [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rt,B; }
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr h, P p, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern bool IsWindowEnabled(IntPtr h);
  [DllImport("user32.dll")] static extern IntPtr GetParent(IntPtr h);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("oleacc.dll")] static extern int AccessibleObjectFromWindow(IntPtr h, uint id, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IAccessible o);
  [DllImport("oleacc.dll")] static extern int AccessibleChildren(IAccessible a, int s, int n, [Out] object[] v, out int got);
  static long M(IntPtr h,uint m,int w,StringBuilder s){ IntPtr r; SendMessageTimeout(h,m,(IntPtr)w,s,2,1000,out r); return r.ToInt64(); }
  static string Cls(IntPtr h){ var c=new StringBuilder(256); GetClassName(h,c,256); var s=c.ToString(); return s.Contains(".")?s.Split('.')[1]:s; }
  public static string Text(IntPtr h){ var t=new StringBuilder(500); M(h,0xD,500,t); return t.ToString(); }
  static List<IntPtr> All(IntPtr w){ var o=new List<IntPtr>(); EnumChildWindows(w,(h,l)=>{ o.Add(h); return true; },IntPtr.Zero); return o; }
  public static List<IntPtr> Forms(IntPtr main){ var o=new List<IntPtr>(); foreach(var m in All(main)) if(Cls(m)=="MDICLIENT") foreach(var h in All(m)) if(GetParent(h)==m && IsWindowVisible(h)) o.Add(h); return o; }
  public static void Close(IntPtr h){ PostMessage(h,0x10,IntPtr.Zero,IntPtr.Zero); }
  public static IntPtr Button(IntPtr form,string text){ foreach(var h in All(form)) if(Cls(h)=="BUTTON" && Text(h)==text) return h; return IntPtr.Zero; }
  public static void Click(IntPtr h){ PostMessage(h,0xF5,IntPtr.Zero,IntPtr.Zero); }
  public static List<string> Dump(IntPtr form){ var o=new List<string>(); R f; GetWindowRect(form,out f);
    var hs=All(form); hs.RemoveAll(h=>!IsWindowVisible(h));
    hs.Sort((a,b)=>{ R x,y; GetWindowRect(a,out x); GetWindowRect(b,out y); return x.T/6!=y.T/6?(x.T/6).CompareTo(y.T/6):x.L.CompareTo(y.L); });
    foreach(var h in hs){ string k=Cls(h), t=Text(h), x=""; R r; GetWindowRect(h,out r);
      if(k=="COMBOBOX"){ long n=M(h,0x146,0,null); var l=new List<string>(); for(int i=0;i<n;i++){ var b=new StringBuilder(500); M(h,0x148,i,b); l.Add(b.ToString()); } x=" "+n+" choices: "+string.Join(" | ",l.ToArray()); }
      else if(k=="LISTBOX"){ long n=M(h,0x18B,0,null); var l=new List<string>(); for(int i=0;i<n;i++){ var b=new StringBuilder(500); M(h,0x189,i,b); l.Add(b.ToString()); } x=" "+n+" items: "+string.Join(" | ",l.ToArray()); }
      else if(k=="EDIT") x=" max length "+M(h,0xD5,0,null);
      else if(k=="BUTTON"){ x=" checked="+M(h,0xF0,0,null); }
      else if(k!="STATIC"){ string g=Grid(h); if(g!=null) x=" table: "+g; else if(t=="") continue; }
      o.Add("  ("+(r.L-f.L)+","+(r.T-f.T)+") "+k+" '"+t+"'"+(IsWindowEnabled(h)?"":" disabled")+x); }
    return o; }
  // a table's rows, read through the accessibility interface
  static string Grid(IntPtr h){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)!=0||a==null) return null;
    try{ if(Convert.ToInt32(a.get_accRole(0))!=24) return null; int n=Math.Min(a.accChildCount,4),got; var v=new object[n]; AccessibleChildren(a,0,n,v,out got); var rows=new List<string>();
      for(int i=0;i<got;i++){ var row=v[i] as IAccessible; if(row==null) continue; int m=Math.Min(row.accChildCount,60),c; var w=new object[m]; AccessibleChildren(row,0,m,w,out c); var cells=new List<string>();
        for(int j=0;j<c;j++){ var ce=w[j] as IAccessible; if(ce==null) continue; string nm="",va=""; try{ nm=ce.get_accName(0); }catch{} try{ va=ce.get_accValue(0); }catch{} cells.Add(i==0||string.IsNullOrEmpty(va)?nm:va); } rows.Add("["+string.Join(" ; ",cells.ToArray())+"]"); }
      return a.accChildCount+" rows incl. header "+string.Join(" ",rows.ToArray()); }catch(Exception e){ return "unreadable: "+e.Message; } }
}
"@
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$Utf8=New-Object System.Text.UTF8Encoding($false); $shot=0
function Say($t){ foreach($l in $t){ $l; [IO.File]::AppendAllText("$Out\survey.txt","$l`n",$Utf8) } }
function Shot($name){ if(-not $env:GITHUB_ACTIONS){ return }; $script:shot++; $b=[System.Windows.Forms.SystemInformation]::VirtualScreen; $i=New-Object System.Drawing.Bitmap($b.Width,$b.Height)
  [System.Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size); $i.Save("$Out\$('{0:d2}' -f $script:shot)-$($name -replace '[^A-Za-z0-9]+','-').png"); $i.Dispose() }
function TreeRoot{ $h=[W]::Kids($CpsProc.MainWindowHandle) | ?{ $_.Class -like '*SysTreeView32*' } | Select-Object -First 1; if($h){ $r=[Tree]::Root($h.H); "$([Tree]::Name($h.H,$r)): $(([Tree]::Kids($h.H,$r) | %{ [Tree]::Name($h.H,$_) }) -join ', ')" } }
$code=1
try{
  StartCps -First:$FirstStart
  Say "Radio type at start: $(TreeRoot)"
  $types=if($AllRadioTypes){ $RadioTypes }else{ @('') }
  foreach($type in $types){
    if($type){ Menu "Radio type>$type"; AfterMessages; $CpsProc.Refresh() }
    NewCodeplug
    Say '',"######## Radio type: $(if($type){$type}else{'unchanged'})","Tree: $(TreeRoot)"
    foreach($m in $SettingMenus){
      Menu $m; $f=@(); for($n=0;$n -lt 30 -and -not $f.Count;$n++){ Start-Sleep -Milliseconds 100; $f=@([S]::Forms($CpsProc.MainWindowHandle)) }; Start-Sleep -Milliseconds 300
      Say '',"== $m"
      if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup in ${m}: [$(Text $d)]" }
      if(-not $f.Count){ Say '  no window opened'; continue }
      Say "Window '$([S]::Text($f[0]))'"; Say ([S]::Dump($f[0])); Shot "$($RadioTypes.IndexOf($type)) $m"
      if($m -eq 'Setting>APRS Configuations'){ [S]::Click([S]::Button($f[0],'Add')); Start-Sleep -Milliseconds 700; Say '-- after Add'; foreach($g in [S]::Forms($CpsProc.MainWindowHandle)){ Say "Window '$([S]::Text($g))'"; Say ([S]::Dump($g)) }; Shot "$($RadioTypes.IndexOf($type)) APRS after Add" }
      foreach($g in [S]::Forms($CpsProc.MainWindowHandle)){ [S]::Close($g) }
      for($n=0;$n -lt 30 -and @([S]::Forms($CpsProc.MainWindowHandle)).Count;$n++){ Start-Sleep -Milliseconds 100 }
      if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup closing ${m}: [$(Text $d)]" }
    } }
  StopCps; Log 'PASS: survey complete'; $code=0
}catch{ Log "FAIL: $_ at line $($_.InvocationInfo.ScriptLineNumber)"; Shot 'failure'; [W]::Dialogs($CpsPid) | %{ Log "open dialog: '$($_.Text)' [$(Text $_)]" } }
if($env:GITHUB_ACTIONS){ Copy-Item $Out "$PSScriptRoot\survey-out" -Recurse }
[Environment]::Exit($code)
