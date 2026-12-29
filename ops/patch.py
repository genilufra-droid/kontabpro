# Patch: Kartela e furnitorit — analitikë e thjeshtë (blerjet sipas muajve, kategoria kryesore, pagesat e fundit) dhe tab Pagesat me shumën e paguar.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

BLOCK = r"""
/* ================= FURNITORI: ANALITIKË + TAB PAGESAT ME SHUMËN E PAGUAR ================= */
function cardRender(m,extraFoot){
  const secs=[{label:'Info',html:'<dl class="kv" style="margin-bottom:4px">'+m.kv.map(r=>'<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>').join('')+'</dl>'}];
  if(m.secs&&m.secs.length){m.secs.forEach(s=>secs.push(s));}
  else{(m.tables||[]).forEach(t=>secs.push({label:cardTabLabel(t.name)+' ('+Math.max(0,t.rows.length-1)+')',html:cardTableHtml(t)}));}
  const bar='<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">'+secs.map((s,i)=>'<button class="btn sm cardtab'+(i?' ghost':'')+'" onclick="cardTab('+i+')">'+esc(s.label)+'</button>').join('')+'</div>';
  const body=bar+secs.map((s,i)=>'<div class="cardsec" style="'+(i?'display:none':'')+'">'+s.html+'</div>').join('');
  const k=m.kind,id=m.id;
  openModal(m.title,body,'<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'pdf\')">PDF</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'excel\')">Excel</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'json\')">JSON</button>'+(extraFoot||''));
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
  const mm={};
  purs.forEach(p=>{const m=String(p.date||'').slice(0,7)||'—'; if(!mm[m])mm[m]={n:0,base:0,vat:0,tot:0}; mm[m].n++; mm[m].base+=Number(p.amount)||0; mm[m].vat+=purVAT(p); mm[m].tot+=p.amount+purVAT(p);});
  const mrows=Object.keys(mm).sort().reverse();
  const tMonth={name:'Blerjet sipas muajve ('+mrows.length+')',rows:[['Muaji','Nr. blerjesh','Pa TVSH','TVSH','Totali'],...mrows.map(m=>[m,String(mm[m].n),fmt(mm[m].base),fmt(mm[m].vat),fmt(mm[m].tot)])]};
  const cc={};
  purs.forEach(p=>{const k=p.cat||'Pa kategori'; cc[k]=(cc[k]||0)+(p.amount+purVAT(p));});
  let topCat=null; Object.keys(cc).forEach(k=>{if(!topCat||cc[k]>topCat.sum)topCat={name:k,sum:cc[k]};});
  const topCatPct=tot>0&&topCat?Math.round(topCat.sum/tot*100):0;
  const paidPct=tot>0?Math.round(paid/tot*100):0;
  const recent=txs.slice(0,5);
  const kv=[['Tipi',c.type==='te_dyja'?'Klient & furnitor':'Furnitor'],['NIPT',c.nipt||'—'],['Email',c.email||'—'],['Telefoni',c.phone||'—'],['Adresa',c.addr||'—'],['Subjekt i TVSH-së',c.vat?'Po':'Jo'],['Faturat e blerjes',purs.length+' fatura'],['Blerje gjithsej',fmt(tot)+' ALL'],['Paguar',fmt(paid)+' ALL'],['Pa paguar (detyrim)',fmt(open)+' ALL'],['Kategoria kryesore',topCat?(topCat.name+' ('+topCatPct+'% e blerjeve)'):'—'],['Blerjet sipas muajve',mrows.length?(mrows[0]+' — '+fmt(mm[mrows[0]].tot)+' ALL'):'—'],['Pagesat e fundit',recent.length?(recent[0].date+' — '+fmt(recent[0].out||recent[0].inn||0)+' ALL'):'Asnjë']];
  const tPur={name:'Faturat e blerjes ('+purs.length+')',rows:[['Nr. dok','Data','Përshkrimi','Kategoria','Pa TVSH','TVSH','Totali','Paguar','Mbetur','Statusi'],...purs.map(p=>[p.doc||('BLERJE-'+(p.id||'').slice(0,5)),String(p.date||''),p.desc||'',p.cat||'',fmt(p.amount),fmt(purVAT(p)),fmt(p.amount+purVAT(p)),p.status==='e_paguar'?fmt(p.amount+purVAT(p)):fmt(0),p.status==='e_paguar'?fmt(0):fmt(p.amount+purVAT(p)),p.status])],refs:purs.map(p=>[{c:0,k:'pur',id:p.id}])};
  const tPay={name:'Pagesat ('+txs.length+')',rows:[['Data','Përshkrimi','Llogaria','Hyrje','Dalje','Referenca'],...txs.map(t=>[String(t.date||''),t.desc||'',t.account||'',fmt(t.inn||0),fmt(t.out||0),t.ref||''])]};
  const tAging={name:'Aging i të pagueshmeve',rows:[['0–30 ditë','31–60 ditë','61–90 ditë','90+ ditë','Gjithsej'],[fmt(b[0])+' ALL',fmt(b[1])+' ALL',fmt(b[2])+' ALL',fmt(b[3])+' ALL',fmt(b[0]+b[1]+b[2]+b[3])+' ALL']]};
  const anaHtml='<div class="kpis" style="margin-bottom:12px">'+
      kpi('Blerje gjithsej',fmt(tot)+' ALL',purs.length+' fatura blerje')+
      kpi('Paguar',fmt(paid)+' ALL',paidPct+'% e blerjeve')+
      kpi('Pa paguar',fmt(open)+' ALL',open>0?'Detyrim i hapur':'Nuk ka detyrim')+
      kpi('Kategoria kryesore',topCat?esc(topCat.name):'—',topCat?(fmt(topCat.sum)+' ALL · '+topCatPct+'%'):'Pa blerje')+
    '</div>'+
    '<h4 style="margin:12px 0 6px">Blerjet sipas muajve</h4>'+(mrows.length?cardTableHtml(tMonth):'<p class="mut small">Pa blerje.</p>')+
    '<h4 style="margin:14px 0 6px">Pagesat e fundit</h4>'+(recent.length?('<div class="list">'+recent.map(t=>'<div class="li"><div><div class="tt">'+esc(t.date||'')+' · '+fmt(t.out||t.inn||0)+' ALL</div><div class="ss">'+esc(t.desc||'')+' · '+esc(t.account||'')+(t.ref?' · ref: '+esc(t.ref):'')+'</div></div></div>').join('')+'</div>'):'<p class="mut small">Pa pagesa të regjistruara.</p>');
  const payHtml='<div class="kpis" style="margin-bottom:12px">'+
      kpi('Paguar gjithsej',fmt(paid)+' ALL',purs.filter(p=>p.status==='e_paguar').length+' fatura të paguara')+
      kpi('Pa paguar',fmt(open)+' ALL','Detyrim ndaj furnitorit')+
    '</div>'+cardTableHtml(tPay);
  const secs=[{label:'Analitika',html:anaHtml},{label:'Blerjet ('+purs.length+')',html:cardTableHtml(tPur)},{label:'Pagesat ('+txs.length+')',html:payHtml},{label:'Aging',html:cardTableHtml(tAging)}];
  return {kind:'furnitor',id:id,name:c.name,title:'Kartela e furnitorit — '+c.name,note:c.nipt?'NIPT '+c.nipt:'',kv:kv,tables:[tMonth,tPur,tPay,tAging],secs:secs,data:{furnitor:c,faturat_blerjes:purs,pagesat:txs,blerjet_sipas_muajve:mm,kategoria_kryesore:topCat,aging:{dit0_30:b[0],dit31_60:b[1],dit61_90:b[2],dit90_plus:b[3]}}};
}
"""

rep('/* ================= INIT ================= */', BLOCK + '\n/* ================= INIT ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
