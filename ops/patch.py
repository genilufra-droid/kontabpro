# Patch: Banka — lista "Për shqyrtim" me arsye, "Lidh me faturë" me një klik, "Anulo lidhjen", parapamje importi bankar.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

REVIEW_CARD = """      <div class="card"><div class="hd"><h3>Për shqyrtim</h3><div class="sp"></div><span class="mut small" id="txReviewCnt"></span></div>
      <div class="bd" style="padding:0;overflow:auto"><table><thead><tr><th>Data</th><th>Përshkrimi</th><th class="r">Shuma</th><th>Arsyeja</th><th></th></tr></thead><tbody id="txReview"></tbody></table></div></div>
      <div class="card"><div class="hd"><h3>Transaksionet</h3>"""

rep('      <div class="card"><div class="hd"><h3>Transaksionet</h3>', REVIEW_CARD)

BLOCK = r"""
/* ================= BANK: PËR SHQYRTIM + LIDHJE + PARAPAMJE IMPORTI ================= */
function txRemainingInv(iv){ return Math.max(0, invTotal(iv)-(iv.paid||0)); }
function txCandidates(tx){
  const out=[]; const d=String(tx.desc||'').toLowerCase();
  if(tx.inn>0){
    S.invoices.filter(i=>i.status!=='e_anuluar'&&txRemainingInv(i)>0.01).forEach(i=>{
      const rem=txRemainingInv(i); let sc=0;
      if(Math.abs(rem-tx.inn)<0.01) sc=100;
      else if(i.no&&d.includes(String(i.no).toLowerCase())) sc=90;
      else if(Math.abs(rem-tx.inn)/Math.max(rem,1)<0.02) sc=70;
      if(sc){const nm=String(clientById(i.clientId).name||'').toLowerCase(); if(nm.length>3&&d.includes(nm)) sc+=5;
        out.push({k:'inv',id:i.id,label:i.no+' — '+clientById(i.clientId).name+' — mbetur '+fmt(rem)+' ALL',score:sc,why:sc>=100?'shuma përputhet':(sc>=90?'referenca në përshkrim':'shuma e ngjashme')});}
    });
  }
  if(tx.out>0){
    S.purchases.filter(p=>p.status!=='e_paguar').forEach(p=>{
      const tot=p.amount+purVAT(p); let sc=0;
      if(Math.abs(tot-tx.out)<0.01) sc=100;
      else if(p.doc&&d.includes(String(p.doc).toLowerCase())) sc=90;
      else if(Math.abs(tot-tx.out)/Math.max(tot,1)<0.02) sc=70;
      if(sc){const nm=String(clientById(p.supplierId).name||'').toLowerCase(); if(nm.length>3&&d.includes(nm)) sc+=5;
        out.push({k:'pur',id:p.id,label:(p.doc||'Blerje')+' — '+clientById(p.supplierId).name+' — '+fmt(tot)+' ALL',score:sc,why:sc>=100?'shuma përputhet':(sc>=90?'referenca në përshkrim':'shuma e ngjashme')});}
    });
  }
  out.sort((a,b)=>b.score-a.score);
  return out;
}
function txReason(tx){
  if(tx.status==='e_rregulluar') return tx.ref?('Lidhur me '+tx.ref):'E rregulluar';
  const c=txCandidates(tx)[0];
  if(c) return 'Përputhje e mundshme: '+c.label+' ('+c.why+')';
  if(tx.account==='Arkë'&&tx.inn>0) return 'Arkëtim cash — pa faturë të hapur përputhëse';
  if(tx.inn>0) return 'Hyrje pa faturë të papaguar — shuma '+fmt(tx.inn)+' ALL';
  if(tx.out>0) return 'Dalje pa blerje të papaguar — kategori: '+tx.cat;
  return 'Pa shumë — kontrollo rreshtin';
}
function applyTxLink(tx,k,iid){
  if(k==='inv'){
    const iv=S.invoices.find(i=>i.id===iid)||S.invoices.find(i=>i.no===iid); if(!iv) return null;
    const amt=tx.inn>0?Math.min(tx.inn,txRemainingInv(iv)):txRemainingInv(iv);
    iv.paid=Math.min(invTotal(iv),(iv.paid||0)+amt);
    iv.status=iv.paid>=invTotal(iv)-0.01?'e_paguar':(iv.paid>0.01?'pjeserisht':'e_papaguar');
    tx.status='e_rregulluar'; tx.ref=iv.no; tx.cat='Shitje'; tx.linkType='inv'; tx.linkId=iv.id; tx.linkAmount=amt; return iv.no;
  }
  const pu=S.purchases.find(p=>p.id===iid)||S.purchases.find(p=>p.doc===iid); if(!pu) return null;
  pu.status='e_paguar'; tx.status='e_rregulluar'; tx.ref=pu.doc||'Blerje'; tx.cat=tx.cat||'Blerje'; tx.linkType='pur'; tx.linkId=pu.id; tx.linkAmount=tx.out; return tx.ref;
}
function tryMatch(tx){
  if(!tx) return null;
  if(tx.status==='e_rregulluar'&&tx.ref) return tx.ref;
  const d=String(tx.desc||'').toLowerCase();
  if(tx.inn>0){
    const iv=S.invoices.find(i=>i.status!=='e_anuluar'&&i.no&&d.includes(String(i.no).toLowerCase())&&txRemainingInv(i)>0.01);
    if(iv) return applyTxLink(tx,'inv',iv.id);
  }
  if(tx.out>0){
    const pu=S.purchases.find(p=>p.doc&&d.includes(String(p.doc).toLowerCase())&&p.status!=='e_paguar');
    if(pu) return applyTxLink(tx,'pur',pu.id);
  }
  const c=txCandidates(tx).find(x=>x.score>=70);
  if(c) return applyTxLink(tx,c.k,c.id);
  tx.cat=suggestCat(tx.desc)||tx.cat;
  return null;
}
function linkTx(id,k,iid){
  if(!canEdit('linkTx'))return;
  const tx=S.txs.find(t=>t.id===id); if(!tx){toast('Transaksioni nuk u gjet','err');return;}
  if(!k||!iid){const c=txCandidates(tx)[0]; if(!c){toast('Nuk ka faturë të hapur përputhëse. Përdor "Zgjidh".','err');return;} k=c.k; iid=c.id;}
  const hit=applyTxLink(tx,k,iid);
  if(!hit){toast('Fatura nuk u gjet','err');return;}
  save(); renderBank(); toast('U lidh me: '+hit,'ok'); logActivity('Lidhje bankare',tx.desc+' → '+hit);
}
function unlinkCore(t){
  let freed='';
  if(t.linkType==='inv'||(!t.linkType&&t.ref&&S.invoices.some(i=>i.no===t.ref))){
    const iv=S.invoices.find(i=>i.id===t.linkId)||S.invoices.find(i=>i.no===t.ref);
    if(iv){const amt=t.linkAmount!=null?t.linkAmount:(t.inn||0); iv.paid=Math.max(0,(iv.paid||0)-amt); iv.status=iv.paid>=invTotal(iv)-0.01?'e_paguar':(iv.paid>0.01?'pjeserisht':'e_papaguar'); freed=iv.no;}
  } else if(t.linkType==='pur'||(!t.linkType&&t.ref&&S.purchases.some(p=>p.doc===t.ref))){
    const pu=S.purchases.find(p=>p.id===t.linkId)||S.purchases.find(p=>p.doc===t.ref);
    if(pu){pu.status='e_papaguar'; freed=pu.doc||'Blerje';}
  }
  delete t.linkType; delete t.linkId; delete t.linkAmount; t.ref=''; t.status='pa_rregulluar';
  return freed;
}
function unlinkTx(id){
  if(!canEdit('unlinkTx'))return;
  const t=S.txs.find(x=>x.id===id); if(!t)return;
  const freed=unlinkCore(t);
  save(); renderBank(); toast(freed?('Lidhja me '+freed+' u anulua'):'Lidhja u anulua','ok');
  if(freed) logActivity('Anulim lidhjeje bankare',t.desc+' · '+freed);
}
function manualMatchTx(id){
  const tx=S.txs.find(t=>t.id===id); if(!tx)return;
  let opts='';
  if(tx.inn>0||tx.out<=0){
    opts+=S.invoices.filter(i=>i.status!=='e_anuluar'&&txRemainingInv(i)>0.01).map(i=>'<option value="inv:'+i.id+'">'+esc(i.no)+' — '+esc(clientById(i.clientId).name)+' — mbetur '+fmt(txRemainingInv(i))+' ALL</option>').join('');
  }
  if(tx.out>0){
    opts+=S.purchases.filter(p=>p.status!=='e_paguar').map(p=>'<option value="pur:'+p.id+'">'+esc(p.doc||'Blerje')+' — '+esc(clientById(p.supplierId).name)+' — '+fmt(p.amount+purVAT(p))+' ALL</option>').join('');
  }
  openModal('Rregullo manualisht transaksionin','<p class="mut" style="margin-top:0">'+esc(tx.desc)+' · <b>'+fmt(tx.inn||tx.out)+' ALL</b></p><label>Lidhe me faturën:</label><select id="m_match"><option value="">— Pa faturë (vetëm kategori) —</option>'+opts+'</select><label style="margin-top:12px">Ose kategori kontabël:</label><input id="m_cat" value="'+esc(tx.cat)+'">','<button class="btn ghost" onclick="closeModal()">Anulo</button><button class="btn" onclick="doManualMatch(\''+id+'\')">Rregullo</button>');
}
function doManualMatch(id){
  if(!canEdit('doManualMatch'))return;
  const tx=S.txs.find(t=>t.id===id); if(!tx)return;
  const v=$('m_match')?$('m_match').value:''; const cat=$('m_cat')?$('m_cat').value:'';
  if(tx.status==='e_rregulluar'&&(tx.ref||tx.linkId)) unlinkCore(tx);
  if(v){const[k,iid]=v.split(':'); const hit=applyTxLink(tx,k,iid); if(!hit){toast('Fatura nuk u gjet','err');return;} if(cat&&k!=='inv')tx.cat=cat;}
  else{ tx.cat=cat||tx.cat; tx.status='e_rregulluar'; tx.ref=''; }
  save(); closeModal(); renderBank(); toast('Transaksioni u rregullua','ok');
}
function renderBank(){
  const bank=S.txs.filter(t=>t.account==='Bankë').reduce((s,t)=>s+t.inn-t.out,0);
  const cash=S.txs.filter(t=>t.account==='Arkë').reduce((s,t)=>s+t.inn-t.out,0);
  const unrec=S.txs.filter(t=>t.status==='pa_rregulluar');
  $('bankBal').textContent=fmt(bank)+' ALL'; $('cashBal').textContent=fmt(cash)+' ALL';
  $('unrecBal').textContent=fmt(unrec.reduce((s,t)=>s+t.inn-t.out,0))+' ALL'; $('unrecCnt').textContent=unrec.length+' transaksione presin rregullim';
  const f=$('txFilter').value;
  const rows=[...S.txs].sort((a,b)=>b.date.localeCompare(a.date)).filter(t=>!f||t.status===f);
  $('txBody').innerHTML=rows.map(t=>'<tr><td>'+t.date+'</td><td>'+esc(t.desc)+(t.ref?'<div class="mut small">ref: '+esc(t.ref)+'</div>':'')+'</td><td>'+t.account+'</td><td><span class="tag t-blue">'+esc(t.cat)+'</span></td><td class="r" style="color:var(--green)">'+(t.inn?fmt(t.inn):'—')+'</td><td class="r" style="color:var(--red)">'+(t.out?fmt(t.out):'—')+'</td><td>'+statusTag(t.status)+'</td><td class="r" style="white-space:nowrap">'+(t.status==='pa_rregulluar'?'<button class="btn ghost sm" onclick="autoMatchTx(\''+t.id+'\')">Rregullo auto</button> <button class="btn ghost sm" onclick="manualMatchTx(\''+t.id+'\')">Zgjidh faturë</button>':(t.ref?'<button class="btn ghost sm" onclick="unlinkTx(\''+t.id+'\')">Anulo lidhjen</button>':''))+'</td></tr>').join('')||'<tr><td colspan="8" class="mut" style="padding:20px">Nuk ka transaksione.</td></tr>';
  const rev=$('txReview'); if(!rev) return;
  const list=[...unrec].sort((a,b)=>b.date.localeCompare(a.date));
  const cnt=$('txReviewCnt'); if(cnt) cnt.textContent=list.length?list.length+' për shqyrtim':'0 për shqyrtim';
  rev.innerHTML=list.map(t=>{
    const c=txCandidates(t)[0]; const amt=t.inn?('+'+fmt(t.inn)):(t.out?('-'+fmt(t.out)):'0');
    return '<tr><td style="white-space:nowrap">'+t.date+'</td><td>'+esc(t.desc)+'<div class="mut small">'+esc(t.account)+' · '+esc(t.cat)+'</div></td><td class="r" style="color:'+(t.inn?'var(--green)':'var(--red)')+';white-space:nowrap">'+amt+' ALL</td><td class="small">'+esc(txReason(t))+'</td><td class="r" style="white-space:nowrap">'+(c?'<button class="btn sm" onclick="linkTx(\''+t.id+'\',\''+c.k+'\',\''+c.id+'\')">Lidh me faturë</button> ':'')+'<button class="btn ghost sm" onclick="manualMatchTx(\''+t.id+'\')">Zgjidh</button></td></tr>';
  }).join('')||'<tr><td colspan="5" class="mut" style="padding:16px">Nuk ka transaksione për shqyrtim.</td></tr>';
}
let _bankImp=[];
async function importBankCSV(ev){
  const f=ev.target.files&&ev.target.files[0]; if(!f)return;
  ev.target.value='';
  try{
    const rowsAll=await readTableFile(f);
    const txs=[];
    (rowsAll||[]).filter(r=>Array.isArray(r)&&r.some(c=>String(c||'').trim()!=='')).forEach((parts,idx)=>{
      if(idx===0&&/data|pershkrim|përshkrim|date/i.test(String(parts[0]||'')))return;
      if(parts.length<2)return;
      const date=(String(parts[0]||today()).trim().slice(0,10)||today());
      const desc=String(parts[1]||'Transaksion bankar');
      let inn=numFrom(parts[2]), out=numFrom(parts[3]);
      if(!inn&&!out&&parts[2]){const v=numFrom(parts[2]); if(v>=0)inn=v; else out=-v;}
      const tx={id:uid(),date:date,desc:desc,account:'Bankë',cat:suggestCat(desc),inn:inn,out:out,status:'pa_rregulluar',ref:''};
      txs.push({tx:tx,cand:txCandidates(tx)[0]||null});
    });
    if(!txs.length){toast('Skedari nuk përmban rreshta të vlefshëm','err');return;}
    _bankImp=txs;
    const withM=txs.filter(x=>x.cand).length;
    const body='<div class="alert a-blue" style="margin:0 0 10px"><b>Parapamje:</b> '+txs.length+' transaksione · '+withM+' me përputhje të mundshme. Asgjë nuk ruhet para se të klikosh "Konfirmo importin".</div>'+
      '<div style="overflow:auto;max-height:300px"><table><thead><tr><th>Data</th><th>Përshkrimi</th><th class="r">Hyrje</th><th class="r">Dalje</th><th>Kategoria</th><th>Përputhja</th></tr></thead><tbody>'+
      txs.slice(0,50).map(x=>'<tr><td style="white-space:nowrap">'+esc(x.tx.date)+'</td><td>'+esc(x.tx.desc)+'</td><td class="r">'+(x.tx.inn?fmt(x.tx.inn):'—')+'</td><td class="r">'+(x.tx.out?fmt(x.tx.out):'—')+'</td><td>'+esc(x.tx.cat)+'</td><td class="small">'+(x.cand?esc(x.cand.label+' ('+x.cand.why+')'):'<span class="mut">— pa përputhje</span>')+'</td></tr>').join('')+
      '</tbody></table></div>'+(txs.length>50?'<p class="mut small">Shfaqen 50 nga '+txs.length+' rreshta; të gjithë do të importohen.</p>':'')+
      '<p class="mut small">Rreshtat me përputhje lidhen automatikisht me faturën/blerjen. Të tjerët shkojnë te "Për shqyrtim".</p>';
    openModal('Parapamje importi bankar',body,'<button class="btn ghost" onclick="closeModal()">Anulo</button><button class="btn" id="bankImpOk" onclick="bankImpConfirm()">Konfirmo importin ('+txs.length+')</button>');
  }catch(e){toast('Importi dështoi: '+(e.message||e),'err');}
}
function bankImpConfirm(){
  const list=_bankImp||[]; if(!list.length){toast('Zgjidh së pari një skedar','err');return;}
  if(!canEdit('bankImpConfirm'))return;
  let added=0,matched=0;
  list.forEach(x=>{ S.txs.unshift(x.tx); added++; if(tryMatch(x.tx)) matched++; });
  _bankImp=[]; save(); closeModal(); renderBank();
  toast('U importuan '+added+' transaksione · '+matched+' u lidhën automatikisht','ok');
  logAPI('Import bankar: '+added+' rreshta, '+matched+' të lidhura','g');
}
"""

rep('/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */', BLOCK + '\n/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
