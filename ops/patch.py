# Patch: Kartela 360° klient/furnitor + artikull me eksport PDF/Excel/JSON, import Excel/CSV per klientet, artikujt dhe banken.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

rep('accept=".csv,.txt" style="display:none" onchange="importBankCSV(event)"',
    'accept=".csv,.txt,.xlsx,.xls" style="display:none" onchange="importBankCSV(event)"')

rep('<button class="btn" onclick="openClient()">+ Klient i ri</button></div>',
    '<button class="btn ghost" onclick="openImportWizard(\'klient\')">Importo Excel/CSV</button>\n      <button class="btn" onclick="openClient()">+ Klient i ri</button></div>')

rep('<button class="btn" onclick="openItem()">+ Artikull i ri</button></div>',
    '<button class="btn ghost" onclick="openImportWizard(\'artikull\')">Importo Excel/CSV</button>\n      <button class="btn" onclick="openItem()">+ Artikull i ri</button></div>')

BLOCK = r"""
/* ================= KARTELA 360° + IMPORT EXCEL/CSV ================= */
function cardBase(kind,name){return 'KontabPro-'+kind+'-'+String(name||'').replace(/[^\w\-]+/g,'_').slice(0,28)+'-'+today()}
function cardPdf(title,company,kv,tables,note){
  let h='<div style="font-family:Arial;padding:24px;max-width:960px;margin:auto"><div style="border-bottom:3px solid #111827;padding-bottom:10px;margin-bottom:10px"><h1 style="margin:0;font-size:19px">'+esc(title)+'</h1><div>'+esc(company)+' · Gjeneruar më '+new Date().toLocaleString('sq-AL')+'</div></div>';
  if(kv&&kv.length)h+='<table style="width:100%;border-collapse:collapse;font-size:11px;margin-bottom:10px">'+kv.map(r=>'<tr><td style="padding:4px 6px;border:1px solid #ccc;width:45%">'+esc(r[0])+'</td><td style="padding:4px 6px;border:1px solid #ccc;font-weight:bold">'+esc(r[1])+'</td></tr>').join('')+'</table>';
  tables.forEach(t=>{if(!t.rows||t.rows.length<2)return;
    h+='<h3 style="margin:14px 0 6px;font-size:13px">'+esc(t.name)+'</h3><table style="width:100%;border-collapse:collapse;font-size:10px"><tr>'+t.rows[0].map(c=>'<th style="text-align:left;padding:4px 6px;border:1px solid #ccc;background:#eef2f7">'+esc(c)+'</th>').join('')+'</tr>'+t.rows.slice(1).map(r=>'<tr>'+r.map(c=>'<td style="padding:4px 6px;border:1px solid #ccc">'+esc(c)+'</td>').join('')+'</tr>').join('')+'</table>';});
  h+='<p style="font-size:11px;color:#666">'+(note?esc(note)+'. ':'')+'Ruaj si PDF nga dritarja e printimit.</p></div>';
  $('printArea').innerHTML=h; window.print(); toast('PDF: zgjidh "Ruaj si PDF" në printim','ok');
}
function cardExport(kind,id,fmt){
  const m=kind==='klient'?client360(id):item360(id); if(!m)return;
  const base=cardBase(kind,m.name);
  if(fmt==='json'){exportJSON(base,{exportedAt:new Date().toISOString(),kartela:kind,company:activeMeta().name||'',permbledhje:m.kv,tabela:m.tables.map(t=>({emri:t.name,kolonat:t.rows[0],rreshtat:t.rows.slice(1)})),te_dhena:m.data});return}
  if(fmt==='excel'){exportExcelXLS(base+'.xls',m.title,[{name:'Përmbledhje',rows:[['Fusha','Vlera'],...m.kv]},...m.tables.map(t=>({name:t.name.slice(0,31),rows:t.rows}))]);return}
  if(fmt==='pdf'){cardPdf(m.title,(activeMeta().name||'')+(m.note?' · '+m.note:''),m.kv,m.tables);}
}
function agingBuckets(invs){
  const b=[0,0,0,0], t0=new Date(today());
  invs.forEach(i=>{const rest=invTotal(i)-(i.paid||0); if(rest<=0.01||i.status==='e_anuluar'||i.status==='e_paguar')return;
    const d=Math.floor((t0-new Date(i.due||i.date))/86400000);
    if(d<=30)b[0]+=rest; else if(d<=60)b[1]+=rest; else if(d<=90)b[2]+=rest; else b[3]+=rest;});
  return b;
}
function client360(id){
  const c=clientById(id); if(!c||!c.id)return null;
  const invs=S.invoices.filter(i=>i.clientId===id).sort((a,b)=>String(b.date).localeCompare(String(a.date)));
  const purs=S.purchases.filter(p=>p.supplierId===id).sort((a,b)=>String(b.date).localeCompare(String(a.date)));
  const invTot=invs.reduce((s,i)=>s+(i.status==='e_anuluar'?0:invTotal(i)),0);
  const invPaid=invs.reduce((s,i)=>s+(i.paid||0),0);
  const invDebt=invs.reduce((s,i)=>s+((i.status==='e_paguar'||i.status==='e_anuluar')?0:Math.max(0,invTotal(i)-(i.paid||0))),0);
  const purTot=purs.reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  const purOpen=purs.filter(p=>p.status!=='e_paguar').reduce((s,p)=>s+(p.amount+purVAT(p)),0);
  const ag=agingBuckets(invs);
  const nos=invs.map(i=>i.no).concat(purs.map(p=>p.doc)).filter(Boolean);
  const txs=(S.txs||[]).filter(t=>{const d=String(t.desc||''); return (t.ref&&nos.includes(t.ref))||nos.some(n=>d.includes(n));}).sort((a,b)=>String(b.date).localeCompare(String(a.date)));
  const kv=[['Tipi',c.type==='klient'?'Klient':c.type==='furnitor'?'Furnitor':'Klient & furnitor'],['NIPT',c.nipt||'—'],['Email',c.email||'—'],['Telefoni',c.phone||'—'],['Adresa',c.addr||'—'],['Subjekt i TVSH-së',c.vat?'Po':'Jo'],['Total faturuar (shitje)',fmt(invTot)+' ALL'],['Paguar nga klienti',fmt(invPaid)+' ALL'],['Borxh i hapur',fmt(invDebt)+' ALL'],['Blerje nga furnitori',fmt(purTot)+' ALL'],['Blerje pa paguar',fmt(purOpen)+' ALL']];
  const tAging={name:'Aging i të arkëtueshmeve',rows:[['0–30 ditë','31–60 ditë','61–90 ditë','90+ ditë','Gjithsej'],[fmt(ag[0])+' ALL',fmt(ag[1])+' ALL',fmt(ag[2])+' ALL',fmt(ag[3])+' ALL',fmt(ag[0]+ag[1]+ag[2]+ag[3])+' ALL']]};
  const tInv={name:'Faturat e shitjes ('+invs.length+')',rows:[['Nr.','Data','Afati','Përshkrimi','Pa TVSH','TVSH %','TVSH','Totali','Paguar','Mbetur','Statusi'],...invs.map(i=>[i.no,String(i.date||''),String(i.due||''),i.desc||'',fmt(i.amount),i.vatRate+'%',fmt(invVAT(i)),fmt(invTotal(i)),fmt(i.paid||0),fmt(Math.max(0,invTotal(i)-(i.paid||0))),i.status])]};
  const tPur={name:'Faturat e blerjes ('+purs.length+')',rows:[['Data','Nr. dok','Përshkrimi','Kategoria','Pa TVSH','TVSH','Totali','Statusi'],...purs.map(p=>[String(p.date||''),p.doc||'',p.desc||'',p.cat||'',fmt(p.amount),fmt(purVAT(p)),fmt(p.amount+purVAT(p)),p.status])]};
  const tTx={name:'Pagesat e lidhura ('+txs.length+')',rows:[['Data','Përshkrimi','Llogaria','Hyrje','Dalje','Referenca'],...txs.map(t=>[String(t.date||''),t.desc||'',t.account||'',fmt(t.inn||0),fmt(t.out||0),t.ref||''])]};
  return {kind:'klient',id,name:c.name,title:'Kartela e klientit — '+c.name,note:c.nipt?'NIPT '+c.nipt:'',kv,tables:[tAging,tInv,tPur,tTx],data:{klient:c,aging:{dit0_30:ag[0],dit31_60:ag[1],dit61_90:ag[2],dit90_plus:ag[3]},faturat_shitjes:invs,faturat_blerjes:purs,pagesat:txs}};
}
function item360(id){
  const it=(S.items||[]).find(x=>x.id===id); if(!it)return null;
  const s=itemStats(it); const sup=clientById(it.supplierId);
  const movs=[...itemMovements(id)].sort((a,b)=>String(a.date).localeCompare(String(b.date)));
  let bal=0; const run=movs.map(m=>{bal+=m.qty; return {date:String(m.date||''),ref:m.ref||'',doc:m.doc||'',desc:m.desc||'',qty:m.qty,bal:bal}});
  const last=run.length?run[run.length-1].date:''; const days=last?Math.floor((new Date(today())-new Date(last))/86400000):null;
  const dead=it.type==='mall'&&(it.stock||0)>0&&(days===null||days>90);
  const loss=(it.salePrice||0)<(it.purchasePrice||0);
  const kv=[['Kodi',it.code],['Emri',it.name],['Kategoria',it.cat||'—'],['Tipi',it.type==='mall'?'Mall me stok':'Shërbim'],['Njësia',it.unit||'—'],['Barkodi',it.barcode||'—'],['Çm. blerjes (pa TVSH)',fmt(it.purchasePrice)+' ALL'],['Çm. shitjes (pa TVSH)',fmt(it.salePrice)+' ALL'],['Çm. shitjes me TVSH',fmt((it.salePrice||0)*(1+(it.vatRate||0)/100))+' ALL'],['TVSH',(it.vatRate||0)+'%'],['Marzhi',s.margin.toFixed(1)+'%'],['Stoku aktual',it.type==='mall'?((it.stock||0)+' '+(it.unit||'')):'— (shërbim)'],['Pragu minimal',String(it.minStock||0)],['Vlera e stokut (blerje)',fmt(s.value)+' ALL'],['Vlera e stokut (shitje)',fmt((it.stock||0)*(it.salePrice||0))+' ALL'],['Furnitori kryesor',sup.name||'—'],['Hyrje / Dalje gjithsej',s.inn+' / '+s.out],['Lëvizja e fundit',last?(last+(days!==null?' ('+days+' ditë më parë)':'')):'Asnjë'],['Stok i vdekur',dead?'Po — pa lëvizje >90 ditë':'Jo'],['Çmim shitjeje < blerjes',loss?'Po — humbje':'Jo']];
  const tMov={name:'Lëvizjet e stokut ('+run.length+')',rows:[['Data','Lloji','Dokumenti','Përshkrimi','Sasia','Bilanci i stokut'],...run.slice().reverse().map(m=>[m.date,m.ref,m.doc,m.desc,m.qty,m.bal])]};
  const tSales={name:'Shitjet e artikullit',rows:[['Nr.','Data','Klienti','Përshkrimi','Sasia','Çm. njësi','Totali'],...S.invoices.filter(i=>i.itemId===id).map(i=>[i.no,String(i.date||''),clientById(i.clientId).name,i.desc||'',i.qty||0,fmt(i.amount),fmt(invTotal(i))])]};
  const tPurch={name:'Blerjet e artikullit',rows:[['Data','Nr. dok','Furnitori','Përshkrimi','Sasia','Çm. njësi','Totali'],...S.purchases.filter(p=>p.itemId===id).map(p=>[String(p.date||''),p.doc||'',clientById(p.supplierId).name,p.desc||'',p.qty||0,fmt(p.amount),fmt(p.amount+purVAT(p))])]};
  return {kind:'artikull',id,name:it.code,title:'Kartela e artikullit — '+it.code+' · '+it.name,note:(it.cat||'')+(it.unit?' · '+it.unit:''),kv,tables:[tMov,tSales,tPurch],data:{artikull:it,marzhi_perqind:s.margin,levizjet:run}};
}
function cardRender(m,extraFoot){
  const tbl=m.tables.filter(t=>t.rows.length>1);
  const body='<dl class="kv" style="margin-bottom:14px">'+m.kv.map(r=>'<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>').join('')+'</dl>'
    +(tbl.length?tbl.map(t=>'<h4 style="margin:12px 0 6px">'+esc(t.name)+'</h4><div style="overflow:auto;max-height:260px"><table><thead><tr>'+t.rows[0].map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+t.rows.slice(1).map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>').join(''):'<p class="mut small">Pa lëvizje ende.</p>');
  const k=m.kind,id=m.id;
  openModal(m.title,body,'<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'pdf\')">PDF</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'excel\')">Excel</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'json\')">JSON</button>'+(extraFoot||''));
}
function clientCard(id){const m=client360(id); if(!m){toast('Klienti nuk u gjet','err');return} cardRender(m,'<button class="btn" onclick="closeModal();openInvoice(\'\',\''+id+'\')">+ Faturë</button>');}
function itemCard(id){const m=item360(id); if(!m){toast('Artikulli nuk u gjet','err');return} cardRender(m,'<button class="btn" onclick="openAdjust(\''+id+'\')">± Rregullo stokun</button>');}

/* ---------- Leximi i Excel/CSV + import me verifikim ---------- */
let _impKind='',_impRows=[],_xlsxP=null;
function loadXLSX(){if(window.XLSX)return Promise.resolve(window.XLSX); if(!_xlsxP){_xlsxP=new Promise((res,rej)=>{const sc=document.createElement('script');sc.src='https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js';sc.onload=()=>res(window.XLSX);sc.onerror=()=>{_xlsxP=null;rej(new Error('Lexuesi Excel nuk u ngarkua — kontrollo internetin ose përdor CSV'))};document.head.appendChild(sc)})} return _xlsxP;}
function parseDelimited(t){t=String(t||'').replace(/^\ufeff/,'');const lines=t.split(/\r?\n/).filter(l=>l.trim());const sep=lines[0]&&lines[0].includes(';')?';':(lines[0]&&lines[0].includes('\t')?'\t':',');return lines.map(l=>l.split(sep).map(x=>String(x).trim().replace(/^"|"$/g,'')))}
async function readTableFile(file){
  const nm=String(file.name||'').toLowerCase();
  if(/\.(csv|txt)$/.test(nm))return parseDelimited(await file.text());
  const X=await loadXLSX(); const wb=X.read(await file.arrayBuffer(),{type:'array'}); const ws=wb.Sheets[wb.SheetNames[0]]; return X.utils.sheet_to_json(ws,{header:1,defval:'',raw:false});
}
function numFrom(v){let s=String(v??'').replace(/\s/g,''); if(s.includes(','))s=s.replace(/\./g,'').replace(',','.'); return parseFloat(s)||0}
const IMP_SPECS={
  klient:{title:'Importo klientë & furnitorë',accept:'.csv,.txt,.xlsx,.xls',
    tpl:'Emri;NIPT;Tipi;Email;Telefoni;Adresa;TVSH\nFirma ABC;K12345678A;klient;info@abc.al;0690000000;Tiranë;Po\nFurnitori XYZ;L98765432B;furnitor;info@xyz.al;0680000000;Durrës;Po',
    head:['Emri','NIPT','Tipi','Email','Telefoni','Adresa','TVSH'],
    map:r=>{const nm=String(r[0]||'').trim(); if(!nm)return null; const tp=String(r[2]||'').toLowerCase().trim();
      return {name:nm,nipt:String(r[1]||'').trim(),type:/furnitor/.test(tp)?(/(klient|dyja|both)/.test(tp)?'te_dyja':'furnitor'):'klient',email:String(r[3]||'').trim(),phone:String(r[4]||'').trim(),addr:String(r[5]||'').trim(),vat:!/^(jo|no|false|0)$/i.test(String(r[6]??'po').trim())}}},
  artikull:{title:'Importo artikuj',accept:'.csv,.txt,.xlsx,.xls',
    tpl:'Kodi;Emri;Tipi;Kategoria;Njesia;Çm. blerje;Çm. shitje;TVSH %;Stoku;Prag;Barkod;Furnitori\nART-001;Letër A4;mall;Zyre;copë;350;500;20;40;10;123456;Firma ABC',
    head:['Kodi','Emri','Tipi','Kategoria','Njësia','Çm. blerje','Çm. shitje','TVSH %','Stoku','Prag','Barkod','Furnitori'],
    map:r=>{const code=String(r[0]||'').trim(),nm=String(r[1]||'').trim(); if(!code||!nm)return null;
      const sf=String(r[11]||'').trim().toLowerCase(); const sup=sf?((S.clients||[]).find(c=>String(c.nipt||'').toLowerCase()===sf||String(c.name||'').toLowerCase()===sf)||{}):{};
      return {code:code,name:nm,type:/sherbim|shërbim|service/i.test(String(r[2]||''))?'sherbim':'mall',cat:String(r[3]||'').trim()||'Tjera',unit:String(r[4]||'').trim()||'copë',purchasePrice:numFrom(r[5]),salePrice:numFrom(r[6]),vatRate:numFrom(r[7]),stock:numFrom(r[8]),minStock:numFrom(r[9]),barcode:String(r[10]||'').trim(),supplierId:sup.id||''}}},
};
function openImportWizard(kind){
  const sp=IMP_SPECS[kind]; _impKind=kind; _impRows=[];
  openModal(sp.title,'<div><label>Skedari (Excel .xlsx/.xls ose CSV)</label><input type="file" id="imp_file" accept="'+sp.accept+'" onchange="impFileRead(this.files[0])"></div><div class="mut small" style="margin-top:8px">Rreshti i parë: '+sp.head.map(esc).join(' · ')+' <button class="btn ghost sm" onclick="impTemplate()">⬇ Shabllon CSV</button></div><div id="imp_preview" style="margin-top:12px"></div>',
  '<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn" id="imp_ok" onclick="impConfirm()" disabled>Konfirmo importin</button>');
}
function impTemplate(){const sp=IMP_SPECS[_impKind]; download('shabllon-'+(_impKind==='klient'?'kliente':'artikuj')+'.csv','\ufeff'+sp.tpl,'text/csv;charset=utf-8'); toast('Shablloni u shkarkua','ok');}
async function impFileRead(file){
  if(!file)return; const sp=IMP_SPECS[_impKind]; const pv=$('imp_preview'); if(pv)pv.innerHTML='<p class="mut small">Duke lexuar skedarin…</p>';
  try{
    let rows=await readTableFile(file);
    rows=(rows||[]).filter(r=>Array.isArray(r)&&r.some(c=>String(c||'').trim()!==''));
    if(rows.length&&/emri|kodi|name|code/i.test(String(rows[0][0]||'')))rows=rows.slice(1);
    const parsed=rows.map(sp.map).filter(Boolean);
    if(!parsed.length)throw new Error('Nuk u gjetën rreshta të vlefshëm. Kontrollo titujt dhe rendin e kolonave.');
    _impRows=parsed;
    pv.innerHTML='<div class="alert a-green" style="margin:0 0 10px"><b>'+parsed.length+' rreshta gati për import.</b> Kontrollo dhe konfirmo.</div><div style="overflow:auto;max-height:260px"><table><thead><tr>'+sp.head.map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+parsed.slice(0,25).map(o=>'<tr>'+(_impKind==='klient'?[o.name,o.nipt,o.type,o.email,o.phone,o.addr,o.vat?'Po':'Jo']:[o.code,o.name,o.type,o.cat,o.unit,o.purchasePrice,o.salePrice,o.vatRate,o.stock,o.minStock,o.barcode]).map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+(parsed.length>25?'<p class="mut small">Shfaqen 25 nga '+parsed.length+' rreshta; të gjithë do të importohen.</p>':'');
    const ok=$('imp_ok'); if(ok)ok.disabled=false;
  }catch(e){_impRows=[]; if(pv)pv.innerHTML='<div class="alert a-red"><b>Gabim:</b> '+esc(e.message||e)+'</div>'; const ok=$('imp_ok'); if(ok)ok.disabled=true;}
}
function impConfirm(){
  const rows=_impRows||[]; if(!rows.length){toast('Zgjidh së pari një skedar','err');return}
  if(!canEdit('impConfirm'))return;
  const kind=_impKind; S.clients=S.clients||[]; S.items=S.items||[]; let neu=0,upd=0;
  rows.forEach(o=>{
    if(kind==='klient'){
      const ex=o.nipt?S.clients.find(c=>String(c.nipt||'').toLowerCase()===o.nipt.toLowerCase()):S.clients.find(c=>String(c.name||'').toLowerCase()===o.name.toLowerCase());
      if(ex){Object.assign(ex,o);upd++}else{S.clients.push({id:uid(),...o});neu++}
    }else{
      const ex=S.items.find(x=>String(x.code||'').toLowerCase()===o.code.toLowerCase());
      if(ex){Object.assign(ex,o);upd++}else{S.items.push({id:uid(),active:true,...o});neu++}
    }
  });
  save(); closeModal();
  if(kind==='klient')renderClients(); else renderItems();
  logActivity('Import '+(kind==='klient'?'klientësh':'artikujsh'),neu+' të rinj, '+upd+' të përditësuar');
  toast('Importi u krye: '+neu+' të rinj, '+upd+' të përditësuar','ok');
}
async function importBankCSV(ev){
  const f=ev.target.files&&ev.target.files[0]; if(!f)return;
  try{
    const rowsAll=await readTableFile(f); let added=0,matched=0;
    (rowsAll||[]).filter(r=>Array.isArray(r)&&r.some(c=>String(c||'').trim()!=='')).forEach((parts,idx)=>{
      if(idx===0&&/data|pershkrim|përshkrim|date/i.test(String(parts[0]||'')))return;
      if(parts.length<2)return;
      const date=(String(parts[0]||today()).trim().slice(0,10)||today());
      const desc=String(parts[1]||'Transaksion bankar');
      let inn=numFrom(parts[2]), out=numFrom(parts[3]);
      if(!inn&&!out&&parts[2]){const v=numFrom(parts[2]); if(v>=0)inn=v; else out=-v;}
      const tx={id:uid(),date:date,desc:desc,account:'Bankë',cat:suggestCat(desc),inn:inn,out:out,status:'pa_rregulluar',ref:''};
      const hit=tryMatch(tx); if(hit)matched++;
      S.txs.unshift(tx); added++;
    });
    save(); renderBank();
    toast('U importuan '+added+' transaksione · '+matched+' u rregulluan automatikisht me fatura','ok');
    logAPI('Import bankar: '+added+' rreshta, '+matched+' të rregulluara','g');
  }catch(e){toast('Importi dështoi: '+(e.message||e),'err');}
  ev.target.value='';
}
"""

rep('/* ================= INIT ================= */', BLOCK + '\n/* ================= INIT ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
