# Patch: Linkat e dokumenteve në kartelën e artikullit (Shitjet/Blerjet) + menu e veçantë "Furnitorët" me listë, kërkim dhe kartelë 360° (Faturat e blerjes, Pagesat, Aging).
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

# 1) Kartela e artikullit: refs për faturat e shitjes
rep("clientById(i.clientId).name,i.desc||'',i.qty||0,fmt(i.amount),fmt(invTotal(i))])]};",
    "clientById(i.clientId).name,i.desc||'',i.qty||0,fmt(i.amount),fmt(invTotal(i))])],refs:S.invoices.filter(i=>i.itemId===id).map(i=>[{c:0,k:'inv',id:i.id}])};")

# 2) Kartela e artikullit: refs për faturat e blerjes
rep("clientById(p.supplierId).name,p.desc||'',p.qty||0,fmt(p.amount),fmt(p.amount+purVAT(p))])]};",
    "clientById(p.supplierId).name,p.desc||'',p.qty||0,fmt(p.amount),fmt(p.amount+purVAT(p))])],refs:S.purchases.filter(p=>p.itemId===id).map(p=>[{c:1,k:'pur',id:p.id}])};")

# 3) Menu "Furnitorët"
rep('      <button data-v="clients"><span class="ic">◎</span><span class="lb2">Klientët</span><span class="bdg" id="bdgClients"></span></button>',
    '      <button data-v="clients"><span class="ic">◎</span><span class="lb2">Klientët</span><span class="bdg" id="bdgClients"></span></button>\n      <button data-v="suppliers"><span class="ic">⇄</span><span class="lb2">Furnitorët</span><span class="bdg" id="bdgSuppliers"></span></button>')

# 4) Titulli i menusë
rep("clients:['Klientët','Regjistri i partnerëve'],sales:",
    "clients:['Klientët','Regjistri i partnerëve'],suppliers:['Furnitorët','Regjistri i furnitorëve dhe detyrimet'],sales:")

# 5) Dispeçimi i faqes
rep("clients:renderClients,sales:renderSales,",
    "clients:renderClients,suppliers:renderSuppliers,sales:renderSales,")

# 6) Seksioni HTML i furnitorëve
rep('    <!-- ===== SALES ===== -->',
'''    <!-- ===== SUPPLIERS ===== -->
    <section class="view" id="v-suppliers">
      <div class="toolbar"><div><h2 style="margin:0 0 3px">Furnitorët</h2><div class="mut small">Regjistri i furnitorëve. Kliko një furnitor për kartelën 360°: faturat e blerjes, pagesat dhe aging.</div></div><div class="sp"></div>
      <input id="supSearch" placeholder="Kërko furnitor / NIPT…" oninput="renderSuppliers()" style="width:220px">
      <button class="btn" onclick="openSupplier()">+ Furnitor i ri</button></div>
      <div class="card"><div class="bd" style="padding:0;overflow:auto"><table><thead><tr><th>Furnitori</th><th>NIPT</th><th>Kontakti</th><th class="r">Blerje gjithsej</th><th class="r">Paguar</th><th class="r">Pa paguar</th><th></th></tr></thead><tbody id="suppliersBody"></tbody></table></div></div>
    </section>

    <!-- ===== SALES ===== -->''')

BLOCK = r"""
/* ================= FURNITORËT: LISTË, KËRKIM, KARTELA 360° ================= */
function supplierStats(id){
  const purs=S.purchases.filter(p=>p.supplierId===id);
  const tot=purs.reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  const open=purs.filter(p=>p.status!=='e_paguar').reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  return {purs:purs,tot:tot,paid:tot-open,open:open};
}
function renderSuppliers(){
  const q=($('supSearch')?($('supSearch').value||''):'').toLowerCase();
  const all=S.clients.filter(c=>c.type==='furnitor'||c.type==='te_dyja');
  const bd=$('bdgSuppliers'); if(bd) bd.textContent=all.length;
  const rows=all.filter(c=>!q||((c.name||'')+' '+(c.nipt||'')+' '+(c.email||'')+' '+(c.phone||'')).toLowerCase().includes(q));
  $('suppliersBody').innerHTML=rows.map(c=>{const t=supplierStats(c.id);
    return '<tr><td class="b">'+esc(c.name)+'<div class="mut small">'+esc(c.addr||'')+'</div></td><td>'+esc(c.nipt||'')+'</td><td>'+esc(c.email||'')+'<div class="mut small">'+esc(c.phone||'')+'</div></td><td class="r">'+fmt(t.tot)+'</td><td class="r">'+fmt(t.paid)+'</td><td class="r b" style="color:'+(t.open>0?'var(--red)':'var(--green)')+'">'+fmt(t.open)+'</td><td class="r" style="white-space:nowrap"><button class="btn ghost sm" onclick="supplierCard(\''+c.id+'\')">Kartela</button> <button class="btn ghost sm" onclick="openSupplier(\''+c.id+'\')">Ndrysho</button></td></tr>';
  }).join('')||'<tr><td colspan="7" class="mut" style="padding:20px">Nuk ka furnitorë. Krijo të parin!</td></tr>';
}
function openSupplier(id){
  const c=id?S.clients.find(x=>x.id===id):{name:'',nipt:'',type:'furnitor',email:'',phone:'',addr:'',vat:true};
  openModal(id?'Ndrysho furnitorin':'Furnitor i ri',`
    <div class="frow"><div><label>Emri *</label><input id="f_name" value="${esc(c.name)}"></div><div><label>NIPT</label><input id="f_nipt" value="${esc(c.nipt||'')}" placeholder="K12345678A"></div></div>
    <div class="frow"><div><label>Tipi</label><select id="f_type"><option value="furnitor" ${c.type!=='te_dyja'?'selected':''}>Furnitor</option><option value="te_dyja" ${c.type==='te_dyja'?'selected':''}>Klient & furnitor</option></select></div><div><label>Subjekt i TVSH-së</label><select id="f_vat"><option value="1" ${c.vat?'selected':''}>Po</option><option value="0" ${!c.vat?'selected':''}>Jo</option></select></div></div>
    <div class="frow"><div><label>Email</label><input id="f_email" value="${esc(c.email||'')}"></div><div><label>Telefoni</label><input id="f_phone" value="${esc(c.phone||'')}"></div></div>
    <div><label>Adresa</label><input id="f_addr" value="${esc(c.addr||'')}"></div>`,
    '<button class="btn ghost" onclick="closeModal()">Anulo</button><button class="btn" onclick="saveSupplier(\''+(id||'')+'\')">Ruaj</button>');
}
function saveSupplier(id){if(!canEdit('saveClient'))return;
  const name=$('f_name').value.trim(); if(!name){toast('Emri është i detyrueshëm','err');return}
  const data={name:name,nipt:$('f_nipt').value.trim(),type:$('f_type').value,email:$('f_email').value.trim(),phone:$('f_phone').value.trim(),addr:$('f_addr').value.trim(),vat:$('f_vat').value==='1'};
  if(id){Object.assign(S.clients.find(c=>c.id===id),data)}else{S.clients.unshift(Object.assign({id:uid()},data))}
  save();closeModal();renderSuppliers();toast('Furnitori u ruajt','ok');
}
function supplier360(id){
  const c=clientById(id); if(!c||!c.id)return null;
  const purs=S.purchases.filter(p=>p.supplierId===id).sort((a,b)=>String(b.date).localeCompare(String(a.date)));
  const tot=purs.reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  const paid=purs.filter(p=>p.status==='e_paguar').reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  const open=tot-paid;
  const docs=purs.map(p=>p.doc).filter(Boolean);
  const txs=(S.txs||[]).filter(t=>{const d=String(t.desc||''); return (t.ref&&docs.includes(t.ref))||docs.some(n=>d.includes(n))||(c.name&&d.includes(c.name));}).sort((a,b)=>String(b.date).localeCompare(String(a.date)));
  const b=[0,0,0,0], t0=new Date(today());
  purs.forEach(p=>{if(p.status==='e_paguar')return; const rest=p.amount+purVAT(p); const d=Math.floor((t0-new Date(p.date||today()))/86400000); if(d<=30)b[0]+=rest; else if(d<=60)b[1]+=rest; else if(d<=90)b[2]+=rest; else b[3]+=rest;});
  const kv=[['Tipi',c.type==='te_dyja'?'Klient & furnitor':'Furnitor'],['NIPT',c.nipt||'—'],['Email',c.email||'—'],['Telefoni',c.phone||'—'],['Adresa',c.addr||'—'],['Subjekt i TVSH-së',c.vat?'Po':'Jo'],['Faturat e blerjes',purs.length+' fatura'],['Blerje gjithsej',fmt(tot)+' ALL'],['Paguar',fmt(paid)+' ALL'],['Pa paguar (detyrim)',fmt(open)+' ALL']];
  const tPur={name:'Faturat e blerjes ('+purs.length+')',rows:[['Nr. dok','Data','Përshkrimi','Kategoria','Pa TVSH','TVSH','Totali','Paguar','Mbetur','Statusi'],...purs.map(p=>[p.doc||('BLERJE-'+(p.id||'').slice(0,5)),String(p.date||''),p.desc||'',p.cat||'',fmt(p.amount),fmt(purVAT(p)),fmt(p.amount+purVAT(p)),p.status==='e_paguar'?fmt(p.amount+purVAT(p)):fmt(0),p.status==='e_paguar'?fmt(0):fmt(p.amount+purVAT(p)),p.status])],refs:purs.map(p=>[{c:0,k:'pur',id:p.id}])};
  const tPay={name:'Pagesat ('+txs.length+')',rows:[['Data','Përshkrimi','Llogaria','Hyrje','Dalje','Referenca'],...txs.map(t=>[String(t.date||''),t.desc||'',t.account||'',fmt(t.inn||0),fmt(t.out||0),t.ref||''])]};
  const tAging={name:'Aging i të pagueshmeve',rows:[['0–30 ditë','31–60 ditë','61–90 ditë','90+ ditë','Gjithsej'],[fmt(b[0])+' ALL',fmt(b[1])+' ALL',fmt(b[2])+' ALL',fmt(b[3])+' ALL',fmt(b[0]+b[1]+b[2]+b[3])+' ALL']]};
  return {kind:'furnitor',id:id,name:c.name,title:'Kartela e furnitorit — '+c.name,note:c.nipt?'NIPT '+c.nipt:'',kv:kv,tables:[tPur,tPay,tAging],data:{furnitor:c,faturat_blerjes:purs,pagesat:txs,aging:{dit0_30:b[0],dit31_60:b[1],dit61_90:b[2],dit90_plus:b[3]}}};
}
function supplierCard(id){const m=supplier360(id); if(!m){toast('Furnitori nuk u gjet','err');return} cardRender(m,'<button class="btn" onclick="closeModal();show(\'purchases\');openPurchase()">+ Blerje</button>');}
function cardExport(kind,id,fmt){
  const m=kind==='klient'?client360(id):(kind==='furnitor'?supplier360(id):item360(id)); if(!m)return;
  const base=cardBase(kind,m.name);
  if(fmt==='json'){exportJSON(base,{exportedAt:new Date().toISOString(),kartela:kind,company:activeMeta().name||'',permbledhje:m.kv,tabela:m.tables.map(t=>({emri:t.name,kolonat:t.rows[0],rreshtat:t.rows.slice(1)})),te_dhena:m.data});return}
  if(fmt==='excel'){exportExcelXLS(base+'.xls',m.title,[{name:'Përmbledhje',rows:[['Fusha','Vlera'],...m.kv]},...m.tables.map(t=>({name:t.name.slice(0,31),rows:t.rows}))]);return}
  if(fmt==='pdf'){cardPdf(m.title,(activeMeta().name||'')+(m.note?' · '+m.note:''),m.kv,m.tables);}
}
"""

rep('/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */', BLOCK + '\n/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
