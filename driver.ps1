# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Drives the CPS through its windows only; never reads or loads its program files.
# UI Automation picks menu items; dialogs are handled with Win32 calls that can't block. Only touches the instance it started.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public class Ctl { public IntPtr H; public int Id; public string Class; public string Text; }
public class W {
  public delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr h, P p, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern int GetDlgCtrlID(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  static Ctl C(IntPtr h){ var c=new StringBuilder(256); GetClassName(h,c,256); var t=new StringBuilder(1024); IntPtr r; SendMessageTimeout(h,0xD,(IntPtr)1024,t,2,300,out r); return new Ctl{H=h,Id=GetDlgCtrlID(h),Class=c.ToString(),Text=t.ToString()}; }
  public static List<Ctl> Dialogs(uint pid){ var o=new List<Ctl>(); EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(p==pid&&IsWindowVisible(h)){ var c=C(h); if(c.Class=="#32770") o.Add(c);} return true; },IntPtr.Zero); return o; }
  public static List<Ctl> Kids(IntPtr w){ var o=new List<Ctl>(); EnumChildWindows(w,(h,l)=>{ if(IsWindowVisible(h)) o.Add(C(h)); return true; },IntPtr.Zero); return o; }
  // replaces the text by typing: with file extensions hidden, the Save dialog ignores text that is only set
  public static void TypeText(IntPtr h,string s){ IntPtr r; SendMessageTimeout(h,0xB1,IntPtr.Zero,(IntPtr)(-1),2,2000,out r); foreach(char c in s) SendMessageTimeout(h,0x102,(IntPtr)c,(IntPtr)1,2,2000,out r); }
  public static void Post(IntPtr h,uint m,int w){ PostMessage(h,m,(IntPtr)w,IntPtr.Zero); }
  public static void PostL(IntPtr h,uint m,IntPtr w,int l){ PostMessage(h,m,w,(IntPtr)l); }
  public static void Command(IntPtr dlg,int id,IntPtr btn){ PostMessage(dlg,0x111,(IntPtr)id,btn); }
}
"@
Add-Type -ReferencedAssemblies Accessibility @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using Accessibility;
public class Tree {
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  [DllImport("oleacc.dll")] static extern int AccessibleObjectFromWindow(IntPtr h, uint id, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IAccessible o);
  static IntPtr M(IntPtr h,uint m,long w,IntPtr l){ IntPtr r; SendMessageTimeout(h,m,(IntPtr)w,l,2,5000,out r); return r; }
  public static IntPtr Root(IntPtr h){ return M(h,0x110A,0,IntPtr.Zero); }
  public static void Expand(IntPtr h,IntPtr i){ M(h,0x1102,2,i); }
  public static void Select(IntPtr h,IntPtr i){ M(h,0x110B,9,i); }
  public static List<IntPtr> Kids(IntPtr h,IntPtr i){ var o=new List<IntPtr>(); var c=M(h,0x110A,4,i); while(c!=IntPtr.Zero && o.Count<2000){ o.Add(c); c=M(h,0x110A,1,c); } return o; }
  public static string Name(IntPtr h,IntPtr i){ var g=new Guid("618736E0-3C3D-11CF-810C-00AA00389B71"); IAccessible a; if(AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out a)!=0) return null; int id=(int)M(h,0x112A,i.ToInt64(),IntPtr.Zero); int id2=(int)M(h,0x112B,i.ToInt64(),IntPtr.Zero); try{ return a.get_accName(id2!=0?id2:id); }catch{ return null; } }
}
"@
if(-not $RunName){ $RunName='g77-gen' }
$Out=Join-Path $env:USERPROFILE "$RunName-files"
# Provenance: one line for every file made, with the steps since the last New or Open
$script:Steps=@(); $script:Radio='not set'; $script:Inputs=@()
function AddStep($t){ $script:Steps+=$t }
function FolderHash($dir){ $l=(Get-ChildItem $dir -Filter *.csv | Sort-Object Name | %{ "$($_.Name) $((Get-FileHash $_.FullName).Hash)`n" }) -join ''; $b=[Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($l)); ([BitConverter]::ToString($b) -replace '-','') }
function AddProvenance($path,$name){
  if(-not $script:ExeHash){ $script:ExeHash=(Get-FileHash 'C:\Program Files (x86)\OpenGD77CPS\OpenGD77CPS.exe').Hash }
  [pscustomobject][ordered]@{ File=$name; 'SHA-256'=(Get-FileHash $path).Hash; Bytes=(Get-Item $path).Length
    'CPS version'=$(if("$($CpsProc.MainWindowTitle)" -match 'Version: ([^)]+)'){ $Matches[1] }else{ 'unknown' }); 'CPS SHA-256'=$ExeHash
    'Installer SHA-256'=$(if($env:CPS_INSTALLER_SHA256){ $env:CPS_INSTALLER_SHA256 }else{ 'not recorded' }); 'Radio type'=$Radio; Locale=(Get-Culture).Name
    'Input settings'=$Steps -join '; '; 'Input SHA-256'=$Inputs -join '; '
    Commit=$(if($env:GITHUB_SHA){ $env:GITHUB_SHA }else{ 'local' }); Run=$(if($env:GITHUB_RUN_ID){ "$env:GITHUB_RUN_ID attempt $env:GITHUB_RUN_ATTEMPT" }else{ 'local' }) } | Export-Csv "$Out\provenance.csv" -Append -NoTypeInformation -Encoding UTF8 }
function StartCps([switch]$First){
  # the CPS takes over the screen, and input meant for another program can land in it
  if(-not $env:GITHUB_ACTIONS -and $env:CPS_ON_THIS_PC -ne 'yes'){ throw 'this opens the CPS on your screen; set CPS_ON_THIS_PC=yes if you want that' }
  $exe='C:\Program Files (x86)\OpenGD77CPS\OpenGD77CPS.exe'
  $script:CpsProc=Start-Process $exe -WorkingDirectory (Split-Path $exe) -PassThru; $script:CpsPid=$CpsProc.Id
  $t=[DateTime]::Now.AddSeconds(40)
  do{ Start-Sleep -Milliseconds 500; $CpsProc.Refresh(); if($CpsProc.HasExited){ throw 'the CPS exited at start' } }
  while($CpsProc.MainWindowTitle -notlike 'OpenGD77 CPS*' -and [DateTime]::Now -lt $t)
  Start-Sleep 3; $CpsProc.Refresh()
  Log "started the CPS: '$($CpsProc.MainWindowTitle)'"
  # shown at the first start on a new PC; the person running this script agreed to it
  $notice="This software is supplied 'as is' with no warranties. You use it at your own risk to both your PC and to your DMR Radio. By pressing the Yes button you agree and understand."
  $d=WaitDialog $(if($First){25}else{2})
  if($First -and -not $d){ throw 'no first-start notice' }
  if($d -and ((Text $d) -replace '\s+',' ').Trim() -eq $notice){ Press $d 6; $d=WaitDialog 3 }
  if($d){ throw "unexpected dialog at start: '$($d.Text)' [$(Text $d)]" }
  ReadRadioType; Log "radio type: $Radio"
}
function StopCps{
  [void]$CpsProc.CloseMainWindow(); $d=WaitDialog 5
  if($d){ if((Text $d) -notlike 'Do you want to save the codeplug before exiting*'){ throw "unexpected: $(Text $d)" }; Press $d 7 }
  if(-not $CpsProc.WaitForExit(30000)){ throw 'the CPS did not close' }; Log 'closed the CPS'
}
$Allowed='File>New','File>Save','File>CSV>Export CSV','File>CSV>Import CSV','File>CSV>Append CSV','File>Open'
$SettingMenus='Boot screen','DMR ID and callsign','Band limits','DTMF Settings','APRS Configuations','Contact>DTMF','Contact>Digital Contacts','TG Lists','Zone>Zone Basic','Zone>Zone List','Channels','VFOs>VFO A','VFOs>VFO B' | %{ "Setting>$_" }
$RadioTypes='GD77/GD77S/DM1801/RD5R','MD-9600/RT-90,MD-UV380/RT-3S,DM-1701/RT-84,MD-2017/RT-82','DM32/UV008'
$Allowed+=$SettingMenus+($RadioTypes | %{ "Radio type>$_" })
function Log($m){ $l="$(Get-Date -Format 'HH:mm:ss.fff') $m"; $l; Add-Content "$Out\run.log" $l }
function Text($d){ ([W]::Kids($d.H) | ?{ $_.Class -eq 'Static' -and $_.Text } | %{ $_.Text }) -join ' / ' }
# a window can be there before its title and text are, so wait for the title that's due, or until nothing changes
function WaitDialog($sec=8,$title){ $t=[DateTime]::Now.AddSeconds($sec); $was=$null
  while([DateTime]::Now -lt $t){ $d=@([W]::Dialogs($CpsPid))[0]; if(-not $d){ $was=$null; Start-Sleep -Milliseconds 100; continue }
    $now="$($d.H) $($d.Text) $(Text $d)"; if($now -eq $was -and (-not $title -or $d.Text -eq $title)){ return $d }; $was=$now; Start-Sleep -Milliseconds 300 }
  @([W]::Dialogs($CpsPid))[0] }
function WaitGone($d,$sec=20){ $t=[DateTime]::Now.AddSeconds($sec); while([DateTime]::Now -lt $t){ if(-not ([W]::Dialogs($CpsPid) | ?{ $_.H -eq $d.H })){ return $true }; Start-Sleep -Milliseconds 100 }; $false }
function Press($d,$id){ $b=[W]::Kids($d.H) | ?{ $_.Class -eq 'Button' -and $_.Id -eq $id } | Select-Object -First 1; if(-not $b){ throw "no button $id in '$($d.Text)'" }; Log "press '$($b.Text)' in '$($d.Text)' [$(Text $d)]"; [W]::Command($d.H,$id,$b.H); if(-not (WaitGone $d)){ throw 'dialog did not close' } }
function Menu($path){
  if($Allowed -notcontains $path){ throw "menu path not allowed: $path" }
  if([W]::Dialogs($CpsPid).Count){ throw 'a dialog is already open' }
  $A=[System.Windows.Automation.AutomationElement]; $T=[System.Windows.Automation.TreeScope]
  $mi=New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty,[System.Windows.Automation.ControlType]::MenuItem)
  $el=$A::FromHandle($CpsProc.MainWindowHandle); $scope=$T::Descendants; $parts=$path -split '>'
  for($i=0;$i -lt $parts.Count;$i++){ $f=$null
    for($n=0;$n -lt 15 -and -not $f;$n++){ $f=@($el.FindAll($scope,$mi)) | ?{ $_.Current.Name -eq $parts[$i] } | Select-Object -First 1; if(-not $f){ Start-Sleep -Milliseconds 200 } }
    if(-not $f){ throw "menu item not found: $($parts[$i])" }; $el=$f; $scope=$T::Children
    if($i -lt $parts.Count-1){ $el.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand() } }
  Log "menu $path"
  $ps=[PowerShell]::Create(); [void]$ps.AddScript('param($e) $e.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()').AddArgument($el); [void]$ps.BeginInvoke()
}
function SaveG77($name){
  $path=Join-Path $Out $name; if(Test-Path $path){ throw "exists: $path" }
  Menu 'File>Save'; $d=WaitDialog; if(-not $d){ throw 'no Save dialog' }
  $e=[W]::Kids($d.H) | ?{ $_.Class -eq 'Edit' } | Select-Object -First 1; if(-not $e){ throw 'no file name box' }
  Log "suggested name '$($e.Text)'"; for($n=0;$n -lt 10;$n++){ [W]::TypeText($e.H,$path); Start-Sleep -Milliseconds 300; $now=([W]::Kids($d.H) | ?{ $_.H -eq $e.H }).Text; if($now -eq $path){ break } }
  if($now -ne $path){ throw "file name box holds '$now'" }; Press $d 1
  $m=WaitDialog 2; if($m){ Log "message: '$($m.Text)' [$(Text $m)]"; Press $m (([W]::Kids($m.H) | ?{ $_.Class -eq 'Button' })[0].Id) }
  if(-not (Test-Path $path)){ Get-ChildItem $env:USERPROFILE -Recurse -Filter *.g77* -ErrorAction SilentlyContinue | ?{ $_.LastWriteTime -gt (Get-Date).AddMinutes(-1) } | %{ Log "found instead: $($_.FullName)" }; throw "not saved: $path" }
  AddProvenance $path $name
  Log "saved $name $((Get-Item $path).Length) bytes sha256 $((Get-FileHash $path).Hash)"
}
$CsvRoot=Join-Path $env:USERPROFILE $RunName
# Pick $CsvRoot\$sub in a Browse For Folder dialog by walking its tree
function PickFolder($d,$sub){
  New-Item -ItemType Directory -Force (Join-Path $CsvRoot $sub) | Out-Null
  $h=([W]::Kids($d.H) | ?{ $_.Class -eq 'SysTreeView32' } | Select-Object -First 1).H
  $drive=$env:USERPROFILE.Substring(0,2); $el=[Tree]::Root($h)
  foreach($s in @('This PC',"*($drive)")+($env:USERPROFILE.Substring(3) -split '\\')+@($RunName,$sub)){
    [Tree]::Expand($h,$el); $f=$null
    for($n=0;$n -lt 20 -and -not $f;$n++){ $k=@([Tree]::Kids($h,$el)); $names=@($k | %{ [Tree]::Name($h,$_) }); for($j=0;$j -lt $k.Count;$j++){ if($names[$j] -like $s){ $f=$k[$j]; break } }; if(-not $f){ Start-Sleep -Milliseconds 250 } }
    if(-not $f){ throw "folder '$s' not in tree; saw: $($names -join ', ')" }
    $el=$f }
  [Tree]::Select($h,$el); Start-Sleep -Milliseconds 400
  Log "folder selected: $([Tree]::Name($h,$el))"; Press $d 1
}
function AfterMessages{ $w=5; while($m=WaitDialog $w){ Log "message: '$($m.Text)' [$(Text $m)]"; $b=@([W]::Kids($m.H) | ?{ $_.Class -eq 'Button' }); if($b.Count -ne 1){ throw "needs a decision: $($b.Text -join ',')" }; Press $m $b[0].Id; $w=1 } }
function ExportCsv($sub){ $d=[W]::Dialogs($CpsPid) | Select-Object -First 1; if(-not $d){ Menu 'File>CSV>Export CSV'; $d=WaitDialog 15 'Browse For Folder' }; if($d.Text -ne 'Browse For Folder'){ throw "unexpected instead of the export: '$($d.Text)' [$(Text $d)] buttons $(([W]::Kids($d.H) | ?{ $_.Class -eq 'Button' } | %{ $_.Text }) -join ',')" }
  PickFolder $d $sub; AfterMessages; Get-ChildItem (Join-Path $CsvRoot $sub) | %{ Log "exported $sub\$($_.Name) $($_.Length) bytes sha256 $((Get-FileHash $_.FullName).Hash)"; AddProvenance $_.FullName "$sub/$($_.Name)" } }
function NewCodeplug{ Menu 'File>New'; $d=WaitDialog; if(-not $d -or (Text $d) -notlike 'Do you want to load a new default codeplug*'){ throw 'unexpected prompt after New' }; Press $d 1; if($m=WaitDialog 2){ throw "unexpected after New: $(Text $m)" }; $script:Steps=@('New'); $script:Inputs=@() }
function ImportCsv($sub){
  Menu 'File>CSV>Import CSV'; $d=WaitDialog; if(-not $d -or (Text $d) -notlike 'Are You sure that you want to import the CSV files*'){ throw 'unexpected prompt after Import' }
  Press $d 1; $d=WaitDialog 15 'Browse For Folder'; if(-not $d -or $d.Text -ne 'Browse For Folder'){ throw 'no folder picker after Import' }
  PickFolder $d $sub; AfterMessages; AddStep "import $sub"; $script:Inputs+="$sub $(FolderHash (Join-Path $CsvRoot $sub))" }
function AppendCsv($sub){ Menu 'File>CSV>Append CSV'; $d=WaitDialog 15 'Browse For Folder'; if(-not $d -or $d.Text -ne 'Browse For Folder'){ throw 'no folder picker after Append' }
  PickFolder $d $sub; AfterMessages; AddStep "append $sub"; $script:Inputs+="$sub $(FolderHash (Join-Path $CsvRoot $sub))" }
function SetRadioType($t){ if(-not $env:GITHUB_ACTIONS){ throw 'the CPS remembers the radio type, so it is only changed on GitHub' }; Menu "Radio type>$t"; AfterMessages; ReadRadioType; if($Radio -ne $t){ throw "radio type is '$Radio', not '$t'" }; AddStep "radio type $t" }
function ReadRadioType{ $m=@(RadioMark | ?{ $_ -like '`[x`]*' }); if($m.Count -ne 1){ throw "can't read the radio type: $(RadioMark)" }; $script:Radio=$m[0].Substring(4) }
function OpenG77($name){ Menu 'File>Open'; $d=WaitDialog 15 'Open'; if(-not $d){ throw 'no Open dialog' }
  if($d.Text -ne 'Open'){ throw "unexpected after Open: '$($d.Text)' [$(Text $d)]" }
  $path=Join-Path $Out $name; $e=[W]::Kids($d.H) | ?{ $_.Class -eq 'Edit' } | Select-Object -First 1; if(-not $e){ throw 'no file name box' }; [W]::TypeText($e.H,$path); Start-Sleep -Milliseconds 300
  Press $d 1; AfterMessages; $CpsProc.Refresh(); if($CpsProc.MainWindowTitle -notlike "*$name*"){ throw "not opened: '$($CpsProc.MainWindowTitle)'" }; $script:Steps=@("open $name"); $script:Inputs=@("$name $((Get-FileHash $path).Hash)"); Log "opened $name" }
. "$PSScriptRoot\windows.ps1"
