# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Writes the accessible names of every item in the windows of a program, as Windows tells them to screen readers.
param([int]$Process,[string]$Out)
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$A=[Windows.Automation.AutomationElement]; $walk=[Windows.Automation.TreeWalker]::ControlViewWalker; $lines=New-Object Collections.Generic.List[string]
function Tree($e,$d){ if($d -gt 9 -or $lines.Count -gt 4000){ return }; $c=$e.Current; $p=@($e.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName -replace 'PatternIdentifiers.Pattern','' }) -join ','
    $lines.Add(('  '*$d)+($c.ControlType.ProgrammaticName -replace 'ControlType.','')+' | '+$c.Name+' | '+$c.ClassName+' | '+$c.AutomationId+' | '+$p+' | '+$c.BoundingRectangle)
    if($p -match 'ExpandCollapse' -and $c.ControlType.ProgrammaticName -match 'TreeItem'){ try { $e.GetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern).Expand() } catch {} }
    $k=$walk.GetFirstChild($e); while($k){ Tree $k ($d+1); $k=$walk.GetNextSibling($k) } }
$cond=New-Object Windows.Automation.PropertyCondition($A::ProcessIdProperty,$Process)
foreach($w in $A::RootElement.FindAll([Windows.Automation.TreeScope]::Children,$cond)){ try { Tree $w 0 } catch { $lines.Add("failed: $($_.Exception.GetType().Name)") } }
$lines | Set-Content -Encoding UTF8 $Out; "lines in the window tree: $($lines.Count)"
