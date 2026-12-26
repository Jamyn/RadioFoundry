# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Which DMR IDs do the CPS's windows show or keep wrongly? Its .g77 files are only hashed, never analysed.
# -Part csv, then -Part type once for each -Window; results in pilot_id.txt
param([string]$RunName='g77-pilot-id',[string]$Part='csv',[string]$Window='id',[string[]]$Ids=@('100000','999999','1000000','1000001','1048576','1100000','2000000','3000000','9999999','10000000','10000001','12000000'))
. "$PSScriptRoot\driver.ps1"
Add-Type @"
using System; using System.Runtime.InteropServices;
public class K { [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  public static void All(IntPtr h){ IntPtr r; SendMessageTimeout(h,0xB1,IntPtr.Zero,(IntPtr)(-1),2,2000,out r); }
  public static void Char(IntPtr h,char c){ IntPtr r; SendMessageTimeout(h,0x102,(IntPtr)c,(IntPtr)1,2,2000,out r); } }
"@
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:n=0; $script:Fails=0; $Utf8=New-Object System.Text.UTF8Encoding($false)
function Say($t){ Write-Host $t; [IO.File]::AppendAllText("$Out\pilot-id.txt","$t`n",$Utf8) }
function HashOf($f){ (Get-FileHash "$Out\$f").Hash.Substring(0,12) }
function Try-It($name,$do){ try{ & $do }catch{ $script:Fails++; Say "FAIL $name : $_"; [W]::Dialogs($CpsPid) | %{ Say "  open popup: '$($_.Text)' [$(Text $_)]" }; throw } }
$ID='Setting>DMR ID and callsign'; $VFO='Setting>VFOs>VFO A'
function OpenW($w){ if($w -eq 'channel'){ OpenTreeItem 'Channels' '@1' }else{ OpenForm $w } }
function LabelOf($w){ if($w -eq $ID){ 'DMR ID' }else{ 'Override master DMR ID' } }
function ReadW($w){ $f=OpenW $w; $x=[S]::Get((FieldOf $f (LabelOf $w))); CloseForms; $x }
function ChannelIds($sub){ $o=@{}; Import-Csv "$CsvRoot\$sub\Channels.csv" | %{ $o[$_.'Channel Number']=$_.'DMR ID'.Trim() }; $o }
try{
  StartCps | Out-Null; Say "OpenGD77CPS.exe sha256 $((Get-FileHash $CpsProc.Path).Hash); radio type $Radio; locale $((Get-Culture).Name)"
  NewCodeplug | Out-Null; ExportCsv 'blank' | Out-Null
  # no typing: IDs come in by CSV, and each channel's window is only opened and closed
  if($Part -eq 'csv'){ Try-It 'csv' {
    Copy-Item "$CsvRoot\blank" "$CsvRoot\in-ids" -Recurse; $lines=Get-Content "$CsvRoot\blank\Channels.csv"; $row=$lines[1]; $k=0
    $new=@($lines[0])+@($Ids | %{ $k++; $c=$row -split ','; $c[0]="$k"; $c[1]="ID$_"; $c[10]="$_"; $c -join ',' })
    [IO.File]::WriteAllText("$CsvRoot\in-ids\Channels.csv",(($new -join "`r`n")+"`r`n"),$Utf8)
    ImportCsv 'in-ids' | Out-Null; SaveG77 'csv.g77' | Out-Null; ExportCsv 'csv-before' | Out-Null; $b=ChannelIds 'csv-before'; $shown=@{}
    for($i=1;$i -le $Ids.Count;$i++){ $f=OpenTreeItem 'Channels' "@$i"; $shown[$i]=[S]::Get((FieldOf $f 'Override master DMR ID')); CloseForms }
    ExportCsv 'csv-after' | Out-Null; $a=ChannelIds 'csv-after'
    for($i=1;$i -le $Ids.Count;$i++){ Say "CSV  $($Ids[$i-1]): exported '$($b["$i"])', channel window shows '$($shown[$i])', exported after closing the window '$($a["$i"])'" } } }
  # typing, from the same starting file each time
  if($Part -eq 'type'){ foreach($w in @{id=$ID;vfo=$VFO;ch='channel'}[$Window]){ $l=LabelOf $w; $tag=@{$ID='id';$VFO='vfo';'channel'='ch'}[$w]
    NewCodeplug | Out-Null; if($w -eq $VFO){ $f=OpenForm $w; SetField $f 'Mode' 1 'Digital'; CloseForms }; SaveG77 "$tag-base.g77" | Out-Null; Say "$w : starts with '$(ReadW $w)'"
    foreach($v in $Ids){ Try-It "$w $v" { $script:n++; OpenG77 "$tag-base.g77" | Out-Null
      $f=OpenW $w; $h=FieldOf $f $l; if($w -ne $ID){ ClickIn $h }; [K]::All($h); $tr=@(); foreach($c in $v.ToCharArray()){ [K]::Char($h,$c); Start-Sleep -Milliseconds 40; $tr+=[S]::Get($h) }
      $typed=[S]::Get($h); if($w -ne $ID){ ClickIn (FieldOf $f 'TOT [s]' 1) }; $left=[S]::Get($h); CloseForms; SaveG77 "$tag-$v.g77" | Out-Null; $again=ReadW $w; SaveG77 "$tag-$v-again.g77" | Out-Null
      if($w -eq 'channel'){ ExportCsv "$tag-$v" | Out-Null; $csv=", CSV '$((ChannelIds "$tag-$v")['1'])'" }else{ $csv='' }
      OpenG77 "$tag-$v.g77" | Out-Null; $file=ReadW $w; $odd=@(for($i=0;$i -lt $v.Length;$i++){ if($tr[$i] -ne $v.Substring(0,$i+1)){ "after $($i+1) digits '$($tr[$i])'" } }) -join ', '
      Say "TYPE $tag $v : typed '$typed'$(if($odd){" ($odd)"}), left '$left', reopened '$again', after Open '$file'$csv; file $(HashOf "$tag-$v.g77"), saved after reopening the window $(HashOf "$tag-$v-again.g77"), start $(HashOf "$tag-base.g77")" } } } }
  CloseForms; StopCps | Out-Null
}catch{ $script:Fails++; Say "FAIL: $_" }
finally{ if($CpsProc -and -not $CpsProc.HasExited){ $CpsProc.Kill() } }
Say "$(if($Fails){'FAIL'}else{'PASS'})"; [Environment]::Exit([int]($Fails -gt 0))
