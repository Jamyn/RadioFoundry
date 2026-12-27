# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Writes what a window tells screen readers (IAccessible): the children of the window, and what is found at points of a grid over it.
param([long]$Window,[string]$Out)
Add-Type -ReferencedAssemblies Accessibility -TypeDefinition @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using Accessibility;
public static class A {
  [DllImport("oleacc.dll")] static extern int AccessibleObjectFromWindow(IntPtr h, uint id, ref Guid g, [MarshalAs(UnmanagedType.Interface)] out object o);
  [DllImport("oleacc.dll")] static extern int AccessibleChildren(IAccessible p, int s, int n, [Out] object[] c, out int got);
  [StructLayout(LayoutKind.Sequential)] public struct P { public int X, Y; }
  [DllImport("oleacc.dll")] static extern int AccessibleObjectFromPoint(P p, out IAccessible a, [MarshalAs(UnmanagedType.Struct)] out object c);
  [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r); struct R { public int L, T, Rr, B; }
  static string S(Func<object> f){ try { return (""+f()).Replace("\r","\\r").Replace("\n","\\n"); } catch(Exception e){ return "!"+e.GetType().Name; } }
  static string Line(IAccessible a, object c){ string where=S(()=>{ int x,y,w,h; a.accLocation(out x,out y,out w,out h,c); return x+","+y+","+w+","+h; });
    return S(()=>a.get_accRole(c))+" | "+S(()=>a.get_accName(c))+" | "+S(()=>a.get_accValue(c))+" | "+S(()=>a.get_accState(c))+" | "+where; }
  static void Walk(IAccessible a, int d, List<string> o){ if(d>12||o.Count>3000) return; o.Add(new string(' ',2*d)+Line(a,0)); int n=0; try { n=a.accChildCount; } catch {} if(n<1) return;
    var k=new object[n]; int got; if(AccessibleChildren(a,0,n,k,out got)!=0&&got==0) return; for(int i=0;i<got;i++){ var s=k[i] as IAccessible; if(s!=null) Walk(s,d+1,o); else o.Add(new string(' ',2*d+2)+"#"+k[i]+" "+Line(a,k[i])); } }
  public static List<string> All(long w){ var o=new List<string>(); var h=(IntPtr)w; var g=new Guid("618736e0-3c3d-11cf-810c-00aa00389b71"); object r; int e=AccessibleObjectFromWindow(h,0xFFFFFFFC,ref g,out r); if(r is IAccessible) Walk((IAccessible)r,0,o); else o.Add("client: "+e);
    o.Add("== points"); R q; GetWindowRect(h,out q); var seen=new HashSet<string>(); for(int y=q.T+6;y<q.B;y+=12) for(int x=q.L+20;x<q.Rr;x+=30){ IAccessible a; object c; if(AccessibleObjectFromPoint(new P{X=x,Y=y},out a,out c)!=0||a==null) continue; string t=Line(a,c); if(seen.Add(t)) o.Add(x+","+y+": "+t); } return o; }
}
'@
$l=[A]::All($Window); [IO.File]::WriteAllLines($Out,$l); "accessible lines: $($l.Count)"
