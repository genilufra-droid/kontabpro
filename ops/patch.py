# Patch: Në kartelën e klientit/furnitorit (tab-et Faturat dhe Blerjet) numrat e dokumenteve bëhen link që hapin dokumentin FATURË.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

# 1) Faturat e shitjes: mbaj id-të e dokumenteve për çdo rresht
rep("fmt(Math.max(0,invTotal(i)-(i.paid||0))),i.status])]};",
    "fmt(Math.max(0,invTotal(i)-(i.paid||0))),i.status])],refs:invs.map(i=>[{c:0,k:'inv',id:i.id}])};")

# 2) Faturat e blerjes: mbaj id-të e dokumenteve për çdo rresht
rep("fmt(p.amount+purVAT(p)),p.status])]};",
    "fmt(p.amount+purVAT(p)),p.status])],refs:purs.map(p=>[{c:1,k:'pur',id:p.id}])};")

# 3) cardTableHtml: qelizat me referencë dokumenti bëhen link (openDoc)
rep("""function cardTableHtml(t){
  if(!t.rows||t.rows.length<2)return '<p class="mut small">Pa të dhëna.</p>';
  return '<div style="overflow:auto;max-height:320px"><table><thead><tr>'+t.rows[0].map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+t.rows.slice(1).map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}""",
"""function cardTableHtml(t){
  if(!t.rows||t.rows.length<2)return '<p class="mut small">Pa të dhëna.</p>';
  const refs=t.refs||[];
  const cell=(v,ri,ci)=>{
    const rf=(refs[ri]||[]).find(x=>x.c===ci);
    if(!rf)return esc(v);
    return '<a href="#" style="color:#1d4ed8;font-weight:700;text-decoration:underline" onclick="openDoc(\\''+rf.k+'\\',\\''+String(rf.id).replace(/'/g,'')+'\\');return false">'+esc(v)+'</a>';
  };
  return '<div style="overflow:auto;max-height:320px"><table><thead><tr>'+t.rows[0].map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+t.rows.slice(1).map((r,ri)=>'<tr>'+r.map((c,ci)=>'<td>'+cell(c,ri,ci)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}""")

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
