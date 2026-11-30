# -*- coding: utf-8 -*-
"""Step 6: interactive evidence gap map (Figure 5 as HTML, protocol v1.0 Section 21) for the
repository. Self-contained page: fault class x FO location, layer-P included studies (INCLUDE)."""
import json
from common import *

P = load_p()
inc = included(P, comp=False)
data = [{'id': s['id'], 'a': s['first_author'], 'y': s['year'], 'doi': s['doi'], 'sys': s['system'], 'e': s['evidence_level'],
         'fc': split(s['fault_class']), 'loc': split(s['fo_location']), 'ct': s['comp_type'], 'cond': s['comp_condition'],
         'dir': s['direction']} for s in inc]
html = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Evidence gap map: fault-tolerant control with fractional-order operators</title>
<style>
body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;color:#222;max-width:1100px}
h1{font-size:20px;margin:0 0 4px}p{font-size:13px;line-height:1.45}
.ctl{display:flex;gap:16px;flex-wrap:wrap;margin:12px 0;font-size:13px}select{font-size:13px;padding:2px 4px}
table{border-collapse:collapse;font-size:12px}th,td{border:1px solid #fff;padding:0;text-align:center}
th{background:#fafafa;padding:6px 8px;font-weight:600}td.c{width:96px;height:46px;cursor:pointer}
td.c:hover{outline:2px solid #d9822b}.lg span{display:inline-block;width:14px;height:14px;vertical-align:middle;margin:0 4px 0 10px;border:1px solid #ccc}
#list{margin-top:16px;font-size:12px}#list table{width:100%}#list td,#list th{border:1px solid #e3e3e3;padding:3px 6px;text-align:left}
</style></head><body>
<h1>Evidence gap map: fault class &times; location of the fractional-order (FO) element</h1>
<p>Included studies with full-text extraction (layer P, n = __N__). Cell colour: highest evidence level (E0 analysis only, E1 simulation of the design model, E2 richer simulation, E3 bench, E4 physical system). Number: studies; in brackets, studies with a fair FO&ndash;integer pair under the same fault. Click a cell to list its studies. Counts are unweighted; design weights are given in the data files of the repository.</p>
<div class="ctl"><label>System <select id="sys"><option value="">all</option></select></label>
<label>Minimum evidence <select id="emin"><option>E0</option><option>E1</option><option>E2</option><option>E3</option><option>E4</option></select></label>
<label>Comparison <select id="cmp"><option value="">all</option><option value="PAIR">FO&ndash;integer pair (fair, partial or unfair)</option><option value="PAIR_FAIR">fair pair only</option><option value="IO_OTHER">different integer-order controller</option><option value="NONE">no integer-order comparison</option></select></label></div>
<div id="map"></div><div class="lg">__LEG__</div><div id="list"></div>
<script>
const D=__DATA__;
const FC=[["F1","loss of effectiveness"],["F2","bias or drift"],["F3","reduced bound"],["F4","stuck or locked"],["F5","float or total loss"],["F6","intermittent or time-varying"],["F7","other physical component"],["F8","sensor"],["F0","named without a model"]];
const LOC=[["PLANT","Plant"],["LAW","Control law"],["SURF","Sliding surface"],["OBS","Observer"],["FILT","Filter"],["ADAPT","Adaptation law"]];
const EV=["E0","E1","E2","E3","E4"],COL=["#e3eef8","#b6d3ec","#6fa8d8","#2b6ca3","#0b3d6b"];
const SYS={"SYS-ROB":"Robot","SYS-AIR":"Aircraft or UAV","SYS-SPC":"Spacecraft","SYS-VEH":"Ground or marine vehicle","SYS-DRV":"Motor or drive","SYS-ENE":"Energy","SYS-GEN":"Generic FO system","SYS-OTH":"Other process"};
const sel=document.getElementById("sys");Object.entries(SYS).forEach(([k,v])=>{const o=document.createElement("option");o.value=k;o.textContent=v;sel.appendChild(o)});
function filt(){const s=sel.value,e=EV.indexOf(document.getElementById("emin").value),c=document.getElementById("cmp").value;
 return D.filter(d=>(!s||d.sys===s)&&EV.indexOf(d.e)>=e&&(!c||(c==="PAIR"?d.ct.startsWith("PAIR"):d.ct===c)));}
function draw(){const F=filt();let h="<table><tr><th></th>"+LOC.map(l=>"<th>"+l[1]+"</th>").join("")+"</tr>";
 FC.forEach(f=>{h+="<tr><th style='text-align:left'>"+f[0]+" "+f[1]+"</th>";LOC.forEach(l=>{const v=F.filter(d=>d.fc.includes(f[0])&&d.loc.includes(l[0]));
  const m=v.length?Math.max(...v.map(d=>EV.indexOf(d.e))):-1,fr=v.filter(d=>d.ct==="PAIR_FAIR").length;
  h+="<td class='c' data-f='"+f[0]+"' data-l='"+l[0]+"' style='background:"+(m<0?"#f4f4f4":COL[m])+";color:"+(m>=3?"#fff":"#222")+"'>"+(v.length||"")+(fr?"<br>("+fr+" fair)":"")+"</td>";});h+="</tr>";});
 document.getElementById("map").innerHTML=h+"</table>";
 document.querySelectorAll("td.c").forEach(td=>td.onclick=()=>show(td.dataset.f,td.dataset.l));document.getElementById("list").innerHTML="";}
function show(f,l){const v=filt().filter(d=>d.fc.includes(f)&&d.loc.includes(l)).sort((a,b)=>a.id<b.id?-1:1);
 let h="<b>"+f+" &times; "+l+": "+v.length+" studies</b><table><tr><th>ID</th><th>First author</th><th>Year</th><th>System</th><th>Evidence</th><th>Comparison</th><th>Direction</th><th>DOI</th></tr>";
 v.forEach(d=>{h+="<tr><td>"+d.id+"</td><td>"+d.a+"</td><td>"+d.y+"</td><td>"+(SYS[d.sys]||d.sys)+"</td><td>"+d.e+"</td><td>"+d.ct+"</td><td>"+(d.dir||"")+"</td><td><a href='https://doi.org/"+d.doi+"' target='_blank' rel='noopener'>"+d.doi+"</a></td></tr>"});
 document.getElementById("list").innerHTML=h+"</table>";}
["sys","emin","cmp"].forEach(i=>document.getElementById(i).onchange=draw);draw();
</script></body></html>'''
leg = 'Highest evidence:' + ''.join('<span style="background:%s"></span>%s' % (c, e) for c, e in zip(['#e3eef8', '#b6d3ec', '#6fa8d8', '#2b6ca3', '#0b3d6b'], ['E0', 'E1', 'E2', 'E3', 'E4']))
html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__N__', str(len(inc))).replace('__LEG__', leg)
open(out('figures/evidence_gap_map.html'), 'w', encoding='utf-8').write(html)
print('gap map:', len(inc), 'studies')
