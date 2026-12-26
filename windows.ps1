# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Reads and fills in the CPS's settings windows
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
      else if(k=="BUTTON"){ x=" checked="+(Checked(h)?1:0); }
      else if(k!="STATIC"){ string g=Grid(h); if(g!=null) x=" table: "+g; else if(t=="") continue; }
      o.Add("  ("+(r.L-f.L)+","+(r.T-f.T)+") "+k+" '"+t+"'"+(IsWindowEnabled(h)?"":" disabled")+x); }
    return o; }
  // a table's rows, read through the accessibility interface
  static string Grid(IntPtr h){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)!=0||a==null) return null;
    try{ if(Convert.ToInt32(a.get_accRole(0))!=24) return null; int n=Math.Min(a.accChildCount,4),got; var v=new object[n]; AccessibleChildren(a,0,n,v,out got); var rows=new List<string>();
      for(int i=0;i<got;i++){ var row=v[i] as IAccessible; if(row==null) continue; int m=Math.Min(row.accChildCount,60),c; var w=new object[m]; AccessibleChildren(row,0,m,w,out c); var cells=new List<string>();
        for(int j=0;j<c;j++){ var ce=w[j] as IAccessible; if(ce==null) continue; string nm="",va=""; try{ nm=ce.get_accName(0); }catch{} try{ va=ce.get_accValue(0); }catch{} cells.Add(i==0||string.IsNullOrEmpty(va)?nm:va); } rows.Add("["+string.Join(" ; ",cells.ToArray())+"]"); }
      return a.accChildCount+" rows incl. header "+string.Join(" ",rows.ToArray()); }catch(Exception e){ return "unreadable: "+e.Message; } }
  [DllImport("user32.dll")] static extern int GetDlgCtrlID(IntPtr h);
  [DllImport("user32.dll")] static extern bool ScreenToClient(IntPtr h, ref R p);
  // the nth field to the right of a label, or the button with that text
  public static IntPtr Field(IntPtr form,string label,int nth){ var hs=All(form); hs.RemoveAll(h=>!IsWindowVisible(h)); R a=new R(); bool ok=false;
    foreach(var h in hs) if(Text(h)==label){ if(Cls(h)=="BUTTON") return h; if(Cls(h)=="STATIC"){ GetWindowRect(h,out a); ok=true; } }
    if(!ok) return IntPtr.Zero; var c=new List<IntPtr>();
    foreach(var h in hs){ string k=Cls(h); R r; GetWindowRect(h,out r); if((k=="EDIT"||k=="COMBOBOX"||k=="BUTTON") && r.L>a.L && Math.Abs((r.T+r.B)-(a.T+a.B))<28) c.Add(h); }
    c.Sort((x,y)=>{ R p,q; GetWindowRect(x,out p); GetWindowRect(y,out q); return p.L.CompareTo(q.L); }); return nth<=c.Count?c[nth-1]:IntPtr.Zero; }
  public static string Get(IntPtr h){ return Cls(h)=="BUTTON"?(Checked(h)?"on":"off"):Text(h); }
  // the CPS draws its own tick boxes, so BM_GETCHECK always says off
  static bool Checked(IntPtr h){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)!=0||a==null) return false; try{ return (Convert.ToInt32(a.get_accState(0))&0x10)!=0; }catch{ return false; } }
  [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  // the items of the process's open drop-down menus, with their accessibility state (0x10: marked)
  public static List<string> MenuItems(uint pid){ var o=new List<string>(); EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(p!=pid||!IsWindowVisible(h)) return true; var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)!=0||a==null) return true;
    try{ if(Convert.ToInt32(a.get_accRole(0))!=11) return true; int n=a.accChildCount,got; var v=new object[n]; AccessibleChildren(a,0,n,v,out got); for(int i=0;i<got;i++){ var c=v[i] as IAccessible; if(c!=null) o.Add(((Convert.ToInt32(c.get_accState(0))&0x10)!=0?"[x] ":"[ ] ")+c.get_accName(0)); } }catch{} return true; },IntPtr.Zero); return o; }
  static void ClickAt(IntPtr h,int sx,int sy){ var p=new R{L=sx,T=sy}; ScreenToClient(h,ref p); IntPtr l=(IntPtr)((p.T<<16)|(p.L&0xFFFF)); PostMessage(h,0x201,(IntPtr)1,l); PostMessage(h,0x202,IntPtr.Zero,l); }
  static IAccessible Acc(IntPtr h){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; return AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)==0?a:null; }
  static List<IAccessible> Parts(IAccessible a){ var o=new List<IAccessible>(); if(a==null) return o; int n=a.accChildCount,got; var v=new object[n]; AccessibleChildren(a,0,n,v,out got); for(int i=0;i<got;i++){ var c=v[i] as IAccessible; if(c!=null) o.Add(c); } return o; }
  // selects a table row by clicking its header, a list item by clicking it, and a toolbar button by its accessible name
  public static bool SelectRow(IntPtr form,int row){ foreach(var h in All(form)) if(Grid(h)!=null) foreach(var r in Parts(Acc(h))) if(r.get_accName(0)=="Row "+row){ int x=0,y=0,w=0,z=0; R q; GetWindowRect(h,out q); for(int n=0;n<60;n++){ Parts(r)[0].accLocation(out x,out y,out w,out z,0); bool below=y+z>q.B-24||z==0, above=y<q.T; if(!below&&!above) break; PostMessage(h,0x20A,(IntPtr)((above?120:-120)<<16),(IntPtr)(((q.T+40)<<16)|((q.L+40)&0xFFFF))); System.Threading.Thread.Sleep(60); } ClickAt(h,x+w/2,y+z/2); return true; } return false; }
  public static bool SelectItem(IntPtr form,int nth,int item){ var ls=All(form); ls.RemoveAll(q=>Cls(q)!="LISTBOX"||!IsWindowVisible(q)); ls.Sort((p,q)=>{ R u,v; GetWindowRect(p,out u); GetWindowRect(q,out v); return u.L.CompareTo(v.L); }); if(nth<=ls.Count){ var h=ls[nth-1]; if(item>=M(h,0x18B,0,null)) return false; M(h,0x197,item,null); long top=M(h,0x18E,0,null),z=M(h,0x1A1,0,null); R r; GetWindowRect(h,out r); ClickAt(h,r.L+12,(int)(r.T+2+(item-top)*z+z/2)); return true; } return false; }
  public static List<string> Tools(IntPtr form,string press){ var o=new List<string>(); foreach(var h in All(form)) if(Text(h).StartsWith("toolStrip")) foreach(var c in Parts(Acc(h))){ string n=c.get_accName(0); o.Add(n+((Convert.ToInt32(c.get_accState(0))&1)!=0?" (disabled)":"")); if(n!=null&&n==press){ int x,y,w,z; c.accLocation(out x,out y,out w,out z,0); ClickAt(h,x+w/2,y+z/2); } } return o; }
  // a real click on an item of the open right-click menu; only for GitHub's machines
  public static bool ClickMenu(uint pid,string name){ bool ok=false; EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(ok||p!=pid||!IsWindowVisible(h)) return true; try{ var a=Acc(h); if(a==null||Convert.ToInt32(a.get_accRole(0))!=11) return true;
    foreach(var c in Parts(a)) if(c.get_accName(0)==name){ int x,y,w,z; c.accLocation(out x,out y,out w,out z,0); SetCursorPos(x+w/2,y+z/2); mouse_event(2,0,0,0,IntPtr.Zero); mouse_event(4,0,0,0,IntPtr.Zero); ok=true; return true; } }catch{} return true; },IntPtr.Zero); return ok; }
  public static int Index(IntPtr h){ return (int)M(h,0x147,0,null)+1; }
  public static bool Enabled(IntPtr h){ return IsWindowEnabled(h); }
  public static string Kind(IntPtr h){ return Cls(h); }
  // v is a choice's text, or #n for the nth one, because some lists repeat a text
  public static bool Choose(IntPtr h,string v){ long n=M(h,0x146,0,null); for(int i=0;i<n;i++){ var b=new StringBuilder(500); M(h,0x148,i,b); if(b.ToString()==v||v=="#"+(i+1)){ M(h,0x14E,i,null); IntPtr r; SendMessageTimeout(GetParent(h),0x111,(IntPtr)((1<<16)|GetDlgCtrlID(h)),h,2,2000,out r); return true; } } return false; }
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern bool SetCursorPos(int x,int y);
  [DllImport("user32.dll")] static extern void mouse_event(uint f,int x,int y,uint d,IntPtr e);
  // double-clicks a tree item, found by its accessible position; right: a real right click, only for GitHub's machines
  public static bool OpenItem(IntPtr tree,IntPtr item,bool right=false){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(tree,0xFFFFFFFC,ref g,out a)!=0) return false; IntPtr id; SendMessageTimeout(tree,0x1114,IntPtr.Zero,item,2,2000,out id); SendMessageTimeout(tree,0x112B,item,IntPtr.Zero,2,2000,out id);
    int x,y,w,z; a.accLocation(out x,out y,out w,out z,(int)id); var p=new R{L=x+w/2,T=y+z/2}; ScreenToClient(tree,ref p); IntPtr l=(IntPtr)((p.T<<16)|(p.L&0xFFFF));
    if(right){ SetCursorPos(x+w/2,y+z/2); mouse_event(8,0,0,0,IntPtr.Zero); mouse_event(16,0,0,0,IntPtr.Zero); return true; }
    PostMessage(tree,0x201,(IntPtr)1,l); PostMessage(tree,0x202,IntPtr.Zero,l); PostMessage(tree,0x203,(IntPtr)1,l); PostMessage(tree,0x202,IntPtr.Zero,l); return true; }
}
"@

function CloseForms{ foreach($g in [S]::Forms($CpsProc.MainWindowHandle)){ [S]::Close($g) }; for($n=0;$n -lt 30 -and @([S]::Forms($CpsProc.MainWindowHandle)).Count;$n++){ Start-Sleep -Milliseconds 100 }
  if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup closing a window: [$(Text $d)]" }; if(@([S]::Forms($CpsProc.MainWindowHandle)).Count){ throw 'a window did not close' } }
function WaitForm{ for($n=0;$n -lt 40;$n++){ $f=@([S]::Forms($CpsProc.MainWindowHandle)); if($f.Count){ Start-Sleep -Milliseconds 300; return @([S]::Forms($CpsProc.MainWindowHandle))[0] }; Start-Sleep -Milliseconds 100 }; throw 'no window opened' }
function OpenForm($m){ CloseForms; Menu $m | Out-Host; $f=WaitForm; AddStep "open $m"; $f }
function OpenTreeItem($folder,$name){ CloseForms; $h=([W]::Kids($CpsProc.MainWindowHandle) | ?{ $_.Class -like '*SysTreeView32*' } | Select-Object -First 1).H
  $f=[Tree]::Root($h); foreach($part in $folder -split '>'){ $f=[Tree]::Kids($h,$f) | ?{ [Tree]::Name($h,$_) -eq $part } | Select-Object -First 1; if(-not $f){ throw "no tree folder $folder" }; [Tree]::Expand($h,$f); Start-Sleep -Milliseconds 300 }
  $k=if($name -match '^@(\d+)$'){ @([Tree]::Kids($h,$f))[[int]$Matches[1]-1] }else{ [Tree]::Kids($h,$f) | ?{ [Tree]::Name($h,$_) -like $name } | Select-Object -First 1 }
  if(-not $k){ throw "no '$name' in $folder; saw: $(([Tree]::Kids($h,$f) | %{ [Tree]::Name($h,$_) }) -join ', ')" }
  [Tree]::Select($h,$k); Start-Sleep -Milliseconds 200; [void][S]::OpenItem($h,$k); $f=WaitForm; AddStep "open $folder / $([Tree]::Name($h,$k))"; $f }
function FieldOf($form,$label,$nth=1){ $h=[S]::Field($form,$label,$nth); if($h -eq [IntPtr]::Zero){ throw "no field '$label' ($nth) in '$([S]::Text($form))'" }; $h }
function ClickIn($h){ [W]::PostL($h,0x201,[IntPtr]1,0x50005); [W]::PostL($h,0x202,[IntPtr]0,0x50005); Start-Sleep -Milliseconds 250 }
function SetField($form,$label,$nth,$value){ $h=FieldOf $form $label $nth; if(-not [S]::Enabled($h)){ throw "'$label' is disabled" }
  # the CPS keeps a typed DMR ID only when the cursor leaves the field
  if($label -eq 'Override master DMR ID'){ ClickIn $h; [W]::TypeText($h,$(if($value -eq ''){ [string][char]8 }else{ $value })); ClickIn (FieldOf $form 'TOT [s]' 1); AddStep "$([S]::Text($form)) / $label = $value, then click in another field"; return }
  switch([S]::Kind($h)){ 'EDIT'{ if($value -eq ''){ [W]::TypeText($h,[string][char]8) }else{ [W]::TypeText($h,$value) } } 'COMBOBOX'{ if(-not [S]::Choose($h,$value)){ throw "no choice '$value' in '$label'" } } 'BUTTON'{ if([S]::Get($h) -ne $value){ [S]::Click($h); Start-Sleep -Milliseconds 300 } } }
  $now=[S]::Get((FieldOf $form $label $nth)); AddStep "$([S]::Text($form)) / $label$(if($nth -gt 1){" ($nth)"}) = $(if($value -like '#*'){"$now (choice $value)"}else{$now})" }
# which radio type the menu marks as selected; opens the menu and closes it again
function RadioMark{ $A=[System.Windows.Automation.AutomationElement]; $c=New-Object System.Windows.Automation.AndCondition((New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty,[System.Windows.Automation.ControlType]::MenuItem)),(New-Object System.Windows.Automation.PropertyCondition($A::NameProperty,'Radio type')))
  $x=$A::FromHandle($CpsProc.MainWindowHandle).FindFirst([System.Windows.Automation.TreeScope]::Descendants,$c).GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
  $x.Expand(); for($n=0;$n -lt 30;$n++){ Start-Sleep -Milliseconds 200; $i=@([S]::MenuItems($CpsPid)); if($i.Count -ge 3){ break } }; $x.Collapse(); Start-Sleep -Milliseconds 200; $i }
function Wins{ @([S]::Forms($CpsProc.MainWindowHandle)) }
function NoPopup($t){ Start-Sleep -Milliseconds 600; if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup after ${t}: '$($d.Text)' [$(Text $d)]" } }
function PressButton($f,$name){ $b=[S]::Button($f,$name); if($b -eq [IntPtr]::Zero){ throw "no button '$name'" }; if(-not [S]::Enabled($b)){ throw "'$name' is disabled" }; [S]::Click($b); NoPopup $name; AddStep "$([S]::Text($f)) / press $name" }
function PressTool($f,$name){ if([S]::Tools($f,'') -notcontains $name){ throw "'$name' is missing or disabled" }; [void][S]::Tools($f,$name); NoPopup $name; AddStep "$([S]::Text($f)) / press $name"; (Wins)[0] }
function PickRow($f,$row){ if(-not [S]::SelectRow($f,$row)){ throw "no row $row" }; Start-Sleep -Milliseconds 400; AddStep "$([S]::Text($f)) / select row $row" }
function PickItem($f,$list,$item){ if(-not [S]::SelectItem($f,$list,$item)){ throw "no item $item" }; Start-Sleep -Milliseconds 300; AddStep "$([S]::Text($f)) / select item $item of list $list" }
function TreeMenu($folder,$name,$item){ if(-not $env:GITHUB_ACTIONS){ throw 'the tree menu needs the real mouse; only on GitHub' }; CloseForms
  $h=([W]::Kids($CpsProc.MainWindowHandle) | ?{ $_.Class -like '*SysTreeView32*' } | Select-Object -First 1).H; $n=[Tree]::Kids($h,[Tree]::Root($h)) | ?{ [Tree]::Name($h,$_) -eq $folder }; [Tree]::Expand($h,$n); Start-Sleep -Milliseconds 300
  $k=if($name -match '^@(\d+)$'){ @([Tree]::Kids($h,$n))[[int]$Matches[1]-1] }else{ [Tree]::Kids($h,$n) | ?{ [Tree]::Name($h,$_) -eq $name } | Select-Object -First 1 }; if(-not $k){ throw "no '$name' in $folder" }; [void][S]::OpenItem($h,$k,$true); for($n=0;$n -lt 30 -and -not @([S]::MenuItems($CpsPid)).Count;$n++){ Start-Sleep -Milliseconds 100 }; Start-Sleep -Milliseconds 300
  if(-not [S]::ClickMenu($CpsPid,$item)){ throw "no '$item' in the menu: $([S]::MenuItems($CpsPid) -join ' | ')" }; NoPopup $item; AddStep "$folder / $name / right-click $item" }
