# Patch: Dokument fiskal i faturës (formati SelfCare/FATURË), çdo nr. dokumenti është link, kërkimi në Shitje/Blerje/Bankë.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

# 1) Fusha kërkimi
rep('      <select id="sfStatus" onchange="renderSales()">',
    '      <input id="sfSearch" placeholder="Kërko nr. / klient / përshkrim…" oninput="renderSales()" style="width:220px">\n      <select id="sfStatus" onchange="renderSales()">')

rep('      <button class="btn ghost" onclick="exportCSV(\'blerjet.csv\',purchasesCSV())">Eksporto CSV</button>',
    '      <input id="pfSearch" placeholder="Kërko nr. / furnitor / përshkrim…" oninput="renderPurchases()" style="width:220px">\n      <button class="btn ghost" onclick="exportCSV(\'blerjet.csv\',purchasesCSV())">Eksporto CSV</button>')

rep('<div class="sp"></div><select id="txFilter" onchange="renderBank()" style="width:auto">',
    '<div class="sp"></div><input id="txSearch" placeholder="Kërko përshkrim / kategori…" oninput="renderBank()" style="width:200px"><select id="txFilter" onchange="renderBank()" style="width:auto">')

BLOCK = r"""
/* ================= DOKUMENTET FISKALE (formati FATURË / SelfCare) + KËRKIM ================= */
function docMoney(v){ return (Math.round((Number(v)||0)*100)/100).toFixed(2); }
function docLines(kind,o){
  const it=o.itemId?(S.items||[]).find(x=>x.id===o.itemId):null;
  if(it&&Number(o.qty)>0){
    const amt=Number(o.amount)||0, q=Number(o.qty), price=amt/q;
    return [{desc:it.name+(o.desc&&o.desc!==it.name?' — '+o.desc:''),unit:it.unit||'copë',qty:q,price:price,disc:0,rate:Number(o.vatRate)||0,base:amt}];
  }
  return [{desc:o.desc||'—',unit:kind==='pur'?'—':'shërbim',qty:1,price:Number(o.amount)||0,disc:0,rate:Number(o.vatRate)||0,base:Number(o.amount)||0}];
}
function fiscalDoc(kind,id){
  const st=S.settings||{};
  const o=kind==='inv'?S.invoices.find(x=>x.id===id):S.purchases.find(x=>x.id===id);
  if(!o) return null;
  const cInv=kind==='inv'?clientById(o.clientId):clientById(o.supplierId);
  const comp={name:st.company||'—',addr:st.addr||'—',nui:st.nipt||'—'};
  const part={name:cInv.name||'—',addr:cInv.addr||'—',nui:cInv.nipt||'—'};
  const seller=kind==='inv'?comp:part;
  const buyer=kind==='inv'?part:comp;
  const no=kind==='inv'?(o.no||'—'):(o.doc||('BLERJE-'+(o.id||'').slice(0,5)));
  const dt=o.date||today();
  const dtime=dt+' 12:00:00';
  const op=st.operator||'Operator';
  const place=st.placeCode||'AL-01';
  const typeLbl=kind==='inv'?(o.method==='arke'?'Faturë me para':'Faturë pa para'):'Faturë hyrëse (blerje)';
  const lines=docLines(kind,o);
  const base=lines.reduce((s,l)=>s+l.base,0);
  const vat=lines.reduce((s,l)=>s+l.base*l.rate/100,0);
  const total=base+vat;
  const nslf=o.nslf||o.ikf||(o.nsh?('NSLF-'+String(o.nsh).replace(/^NIVF-?/i,'')):'—');
  const nivf=o.nsh||(o.fisc==='konfirmuar'?('NIVF-'+no):'—');
  const rateLbl=lines[0].rate>0?(lines[0].rate+'%'):'Pa taksë';
  const rows=lines.map(l=>{const v=l.base*l.rate/100, tot=l.base+v;
    return '<tr><td style="padding:4px 6px;border:1px solid #bbb">'+esc(l.desc)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:center">'+esc(l.unit)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right">'+docMoney(l.qty)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right">'+docMoney(l.price)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right">'+docMoney(l.disc)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:center">'+(l.rate>0?rateLbl:'Pa taksë')+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right">'+docMoney(l.base)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right">'+docMoney(v)+'</td><td style="padding:4px 6px;border:1px solid #bbb;text-align:right;font-weight:700">'+docMoney(tot)+'</td></tr>';
  }).join('');
  const lab='style="padding:3px 6px;font-weight:700;vertical-align:top;width:38%"';
  const val='style="padding:3px 6px"';
  const html='<div style="font-family:Arial,Helvetica,sans-serif;color:#111;max-width:820px;margin:0 auto;padding:18px 22px;font-size:12px">'+
    '<h1 style="text-align:center;font-size:22px;margin:0 0 14px;letter-spacing:1px">FATURË</h1>'+
    '<table style="width:100%;border-collapse:collapse;margin-bottom:10px;font-size:12px">'+
    '<tr><td '+lab+'>Shitësi:</td><td '+val+'><b>'+esc(seller.name)+'</b></td></tr>'+
    '<tr><td '+lab+'>Adresa:</td><td '+val+'>'+esc(seller.addr)+'</td></tr>'+
    '<tr><td '+lab+'>Numri Unik i Identifikimit :</td><td '+val+'>'+esc(seller.nui)+'</td></tr>'+
    '<tr><td '+lab+'>Data dhe ora e lëshimit të faturës:</td><td '+val+'>'+esc(dtime)+'</td></tr>'+
    '<tr><td '+lab+'>Numri i Faturës:</td><td '+val+'>'+esc(no)+'</td></tr>'+
    '<tr><td '+lab+'>Operatori:</td><td '+val+'>'+esc(op)+'</td></tr>'+
    '<tr><td '+lab+'>Kodin e vendit të ushtrimit të veprimtarisë:</td><td '+val+'>'+esc(place)+'</td></tr>'+
    '<tr><td '+lab+'>Lloji i Faturës:</td><td '+val+'>'+esc(typeLbl)+'</td></tr>'+
    '</table>'+
    '<table style="width:100%;border-collapse:collapse;margin-bottom:10px;font-size:12px">'+
    '<tr><td '+lab+'>Blerësi:</td><td '+val+'><b>'+esc(buyer.name)+'</b></td></tr>'+
    '<tr><td '+lab+'>Adresa:</td><td '+val+'>'+esc(buyer.addr)+'</td></tr>'+
    '<tr><td '+lab+'>Numri Unik i Identifikimit:</td><td '+val+'>'+esc(buyer.nui)+'</td></tr>'+
    '</table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:8.5px;margin-bottom:10px"><thead><tr style="background:#eef2f7">'+
    ['Përshkrimi i Mallit ose Shërbimit','Njësia e Matjes','Sasia','Çmimi për njësi pa tvsh','Zbritje %','Norma e TVSH','Vlera pa TVSH (sasi x çmimi)','TVSH (vlera)','Vlera Totale'].map(h=>'<th style="padding:4px 5px;border:1px solid #999;text-align:center">'+h+'</th>').join('')+
    '</tr></thead><tbody>'+rows+'</tbody></table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:12px;margin-bottom:12px"><tr>'+
    '<td style="padding:3px 6px">Vlera pa TVSH</td><td style="padding:3px 6px;text-align:right">'+docMoney(base)+'</td>'+
    '<td style="padding:3px 6px;padding-left:24px">Vlera totale e TVSH-së</td><td style="padding:3px 6px;text-align:right">'+docMoney(vat)+'</td>'+
    '<td style="padding:3px 6px;padding-left:24px;font-weight:700">Totali për tu paguar (ALL)</td><td style="padding:3px 6px;text-align:right;font-weight:700">'+docMoney(total)+'</td></tr></table>'+
    '<div style="font-size:11px;font-weight:700;margin:10px 0 4px">Shpërndarja e TVSH-së</div>'+
    '<table style="width:70%;border-collapse:collapse;font-size:9px;margin-bottom:12px"><tr style="background:#eef2f7"><th style="padding:4px 5px;border:1px solid #999;text-align:left">Norma e TVSH-së</th><th style="padding:4px 5px;border:1px solid #999;text-align:left">Baza e tatueshme (ALL)</th><th style="padding:4px 5px;border:1px solid #999;text-align:left">Vlera e TVSH-së (ALL)</th></tr>'+
    '<tr><td style="padding:4px 5px;border:1px solid #999">'+rateLbl+'</td><td style="padding:4px 5px;border:1px solid #999">'+docMoney(base)+'</td><td style="padding:4px 5px;border:1px solid #999">'+docMoney(vat)+'</td></tr></table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:11px"><tr><td style="padding:2px 0;width:60%">Numri i sigurisë së lëshuesit të faturës (NSLF):</td><td><b>'+esc(nslf)+'</b></td></tr><tr><td style="padding:2px 0">Numri identifikues të veçantë të faturës (NIVF):</td><td><b>'+esc(nivf)+'</b></td></tr></table>'+
    '<p style="margin:8px 0 0;font-size:11px;color:#444">Statusi: '+esc(o.status||'—')+(kind==='inv'?(' · Paguar: '+docMoney(o.paid||0)+' ALL / '+docMoney(total)+' ALL'):(o.cat?(' · Kategoria: '+esc(o.cat)):''))+'</p>'+
    '</div>';
  const aoa=[['FATURË',no],['Shitësi',seller.name],['Adresa',seller.addr],['Numri Unik i Identifikimit',seller.nui],['Data dhe ora e lëshimit të faturës',dtime],['Numri i Faturës',no],['Operatori',op],['Kodin e vendit të ushtrimit të veprimtarisë',place],['Lloji i Faturës',typeLbl],['Blerësi',buyer.name],['Adresa (blerësi)',buyer.addr],['Numri Unik i Identifikimit (blerësi)',buyer.nui],[],['Përshkrimi i Mallit ose Shërbimit','Njësia e Matjes','Sasia','Çmimi për njësi pa tvsh','Zbritje %','Norma e TVSH','Vlera pa TVSH (sasi x çmimi)','TVSH (vlera)','Vlera Totale']];
  lines.forEach(l=>{const v=l.base*l.rate/100; aoa.push([l.desc,l.unit,l.qty,+docMoney(l.price),l.disc,l.rate>0?rateLbl:'Pa taksë',+docMoney(l.base),+docMoney(v),+docMoney(l.base+v)]);});
  aoa.push([],['Vlera pa TVSH',+docMoney(base)],['Vlera totale e TVSH-së',+docMoney(vat)],['Totali për tu paguar (ALL)',+docMoney(total)],[],['Shpërndarja e TVSH-së'],['Norma e TVSH-së','Baza e tatueshme (ALL)','Vlera e TVSH-së (ALL)'],[rateLbl,+docMoney(base),+docMoney(vat)],[],['NSLF',nslf],['NIVF',nivf],['Statusi',o.status||'—']);
  return {kind:kind,id:id,title:'Faturë '+no,fileName:(kind==='inv'?'Fatura-':'Blerje-')+String(no).replace(/[^\w\-]+/g,'_'),html:html,aoa:aoa};
}
function openDoc(kind,id){
  const d=fiscalDoc(kind,id); if(!d){toast('Dokumenti nuk u gjet','err');return;}
  openModal(d.title,'<div style="border:1px solid #e5e7eb;border-radius:8px;background:#fff;max-height:62vh;overflow:auto">'+d.html+'</div>',
    '<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost" onclick="docExcel(\''+kind+'\',\''+id+'\')">Excel</button><button class="btn" onclick="docPrint(\''+kind+'\',\''+id+'\')">Printo / PDF</button>');
}
function docPrint(kind,id){const d=fiscalDoc(kind,id); if(!d)return; $('printArea').innerHTML=d.html; window.print(); toast('Zgjidh "Ruaj si PDF" në printim','ok');}
function docExcel(kind,id){const d=fiscalDoc(kind,id); if(!d){toast('Dokumenti nuk u gjet','err');return;} exportExcelXLS(d.fileName,d.title,[{name:'Fatura',rows:d.aoa}]);}
function renderSales(){
  const st=$('sfStatus').value; const q=($('sfSearch')?($('sfSearch').value||''):'').toLowerCase();
  const rows=[...S.invoices].sort((a,b)=>b.date.localeCompare(a.date)).filter(i=>!st||i.status===st).filter(i=>!q||(i.no+' '+clientById(i.clientId).name+' '+(clientById(i.clientId).nipt||'')+' '+(i.desc||'')+' '+(i.nsh||'')).toLowerCase().includes(q));
  $('salesBody').innerHTML=rows.map(iv=>{const c=clientById(iv.clientId);
    return '<tr><td><a href="#" style="color:#1d4ed8;font-weight:700;text-decoration:underline" onclick="openDoc(\'inv\',\''+iv.id+'\');return false">'+esc(iv.no)+'</a><div class="mut small">'+iv.date+' · afat '+iv.due+'</div></td><td>'+esc(c.name)+'</td><td>'+esc(iv.desc)+'</td><td class="r">'+fmt(iv.amount)+'</td><td class="r">'+fmt(invVAT(iv))+' ('+iv.vatRate+'%)</td><td class="r b">'+fmt(invTotal(iv))+'</td><td>'+statusTag(iv.status)+(iv.paid&&iv.status==='pjeserisht'?'<div class="mut small">paguar '+fmt(iv.paid)+'</div>':'')+'</td><td>'+statusTag(iv.fisc||'ne_pritje')+(iv.nsh?'<div class="mut small">'+esc(iv.nsh)+'</div>':'')+'</td><td class="r" style="white-space:nowrap"><button class="btn ghost sm" onclick="openDoc(\'inv\',\''+iv.id+'\')">Dokumenti</button> '+(iv.status!=='e_paguar'?'<button class="btn ghost sm" onclick="markPaid(\''+iv.id+'\')">Shëno të paguar</button> ':'')+'<button class="btn ghost sm" onclick="fiscalizeOne(\''+iv.id+'\')">Fiskalizo</button></td></tr>';}).join('')||'<tr><td colspan="9" class="mut" style="padding:20px">Nuk ka fatura.</td></tr>';
}
function renderPurchases(){
  const q=($('pfSearch')?($('pfSearch').value||''):'').toLowerCase();
  const rows=[...S.purchases].sort((a,b)=>b.date.localeCompare(a.date)).filter(p=>!q||((p.doc||'')+' '+clientById(p.supplierId).name+' '+(clientById(p.supplierId).nipt||'')+' '+(p.desc||'')+' '+(p.cat||'')).toLowerCase().includes(q));
  $('purchBody').innerHTML=rows.map(p=>{const docLbl=p.doc||('BLERJE-'+(p.id||'').slice(0,5));
    return '<tr><td>'+p.date+'<div class="mut small"><a href="#" style="color:#1d4ed8;font-weight:700;text-decoration:underline" onclick="openDoc(\'pur\',\''+p.id+'\');return false">'+esc(docLbl)+'</a></div></td><td>'+esc(clientById(p.supplierId).name)+'</td><td>'+esc(p.desc)+'</td><td><span class="tag t-grey">'+esc(p.cat)+'</span></td><td class="r">'+fmt(p.amount)+'</td><td class="r">'+fmt(purVAT(p))+' ('+p.vatRate+'%)</td><td class="r b">'+fmt(p.amount+purVAT(p))+'</td><td>'+statusTag(p.status)+'</td><td class="r" style="white-space:nowrap"><button class="btn ghost sm" onclick="openDoc(\'pur\',\''+p.id+'\')">Dokumenti</button> '+(p.status!=='e_paguar'?'<button class="btn ghost sm" onclick="payPurchase(\''+p.id+'\')">Shëno të paguar</button>':'')+'</td></tr>';}).join('')||'<tr><td colspan="9" class="mut" style="padding:20px">Nuk ka blerje.</td></tr>';
}
function renderBank(){
  const bank=S.txs.filter(t=>t.account==='Bankë').reduce((s,t)=>s+t.inn-t.out,0);
  const cash=S.txs.filter(t=>t.account==='Arkë').reduce((s,t)=>s+t.inn-t.out,0);
  const unrec=S.txs.filter(t=>t.status==='pa_rregulluar');
  $('bankBal').textContent=fmt(bank)+' ALL'; $('cashBal').textContent=fmt(cash)+' ALL';
  $('unrecBal').textContent=fmt(unrec.reduce((s,t)=>s+t.inn-t.out,0))+' ALL'; $('unrecCnt').textContent=unrec.length+' transaksione presin rregullim';
  const f=$('txFilter').value; const q=($('txSearch')?($('txSearch').value||''):'').toLowerCase();
  const rows=[...S.txs].sort((a,b)=>b.date.localeCompare(a.date)).filter(t=>(!f||t.status===f)&&(!q||((t.desc||'')+' '+(t.cat||'')+' '+(t.ref||'')+' '+t.account).toLowerCase().includes(q)));
  $('txBody').innerHTML=rows.map(t=>'<tr><td>'+t.date+'</td><td>'+esc(t.desc)+(t.ref?'<div class="mut small">ref: '+esc(t.ref)+'</div>':'')+'</td><td>'+t.account+'</td><td><span class="tag t-blue">'+esc(t.cat)+'</span></td><td class="r" style="color:var(--green)">'+(t.inn?fmt(t.inn):'—')+'</td><td class="r" style="color:var(--red)">'+(t.out?fmt(t.out):'—')+'</td><td>'+statusTag(t.status)+'</td><td class="r" style="white-space:nowrap">'+(t.status==='pa_rregulluar'?'<button class="btn ghost sm" onclick="autoMatchTx(\''+t.id+'\')">Rregullo auto</button> <button class="btn ghost sm" onclick="manualMatchTx(\''+t.id+'\')">Zgjidh faturë</button>':(t.ref?'<button class="btn ghost sm" onclick="unlinkTx(\''+t.id+'\')">Anulo lidhjen</button>':''))+'</td></tr>').join('')||'<tr><td colspan="8" class="mut" style="padding:20px">Nuk ka transaksione.</td></tr>';
  const rev=$('txReview'); if(!rev) return;
  const list=[...unrec].sort((a,b)=>b.date.localeCompare(a.date));
  const cnt=$('txReviewCnt'); if(cnt) cnt.textContent=list.length?list.length+' për shqyrtim':'0 për shqyrtim';
  rev.innerHTML=list.map(t=>{
    const c=txCandidates(t)[0]; const amt=t.inn?('+'+fmt(t.inn)):(t.out?('-'+fmt(t.out)):'0');
    return '<tr><td style="white-space:nowrap">'+t.date+'</td><td>'+esc(t.desc)+'<div class="mut small">'+esc(t.account)+' · '+esc(t.cat)+'</div></td><td class="r" style="color:'+(t.inn?'var(--green)':'var(--red)')+';white-space:nowrap">'+amt+' ALL</td><td class="small">'+esc(txReason(t))+'</td><td class="r" style="white-space:nowrap">'+(c?'<button class="btn sm" onclick="linkTx(\''+t.id+'\',\''+c.k+'\',\''+c.id+'\')">Lidh me faturë</button> ':'')+'<button class="btn ghost sm" onclick="manualMatchTx(\''+t.id+'\')">Zgjidh</button></td></tr>';
  }).join('')||'<tr><td colspan="5" class="mut" style="padding:16px">Nuk ka transaksione për shqyrtim.</td></tr>';
}
"""

rep('/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */', BLOCK + '\n/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
