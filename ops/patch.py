# Patch: Dokumenti FATURË (shitje/blerje) identik me PDF-në e SelfCare: të njëjtat etiketa, rend, LEK, datë+orë, tabelë 9 kolona, shpërndarja e TVSH-së, NSLF/NIVF; linku hap dokumentin me Printo/PDF dhe Excel.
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
/* ================= DOKUMENTI FATURË — IDENTIK ME PDF (SelfCare) ================= */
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
  const dtime=dt+' '+(o.time||'12:00:00.0');
  const op=st.operator||'Operator';
  const place=st.placeCode||'AL-01';
  const typeLbl=o.method==='arke'?'Faturë me para':'Faturë pa para';
  const lines=docLines(kind,o);
  const base=lines.reduce((s,l)=>s+l.base,0);
  const vat=lines.reduce((s,l)=>s+l.base*l.rate/100,0);
  const total=base+vat;
  const nslf=o.nslf||o.ikf||(o.nsh?('NSLF-'+String(o.nsh).replace(/^NIVF-?/i,'')):'—');
  const nivf=o.nsh||(o.fisc==='konfirmuar'?('NIVF-'+no):'—');
  const rateLbl=lines[0].rate>0?(lines[0].rate+'%'):'Pa taksë';
  const qtyF=v=>Number(v||0).toFixed(1);
  const vatShow=v=>Number(v)?docMoney(v):'0';
  const bd='border:1px solid #444';
  const rows=lines.map(l=>{const v=l.base*l.rate/100;
    return '<tr>'+
      '<td style="'+bd+';padding:3px 6px;text-align:left">'+esc(l.desc)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:center">'+esc(l.unit)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:center">'+qtyF(l.qty)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:right">'+docMoney(l.price)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:center">'+docMoney(l.disc)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:center">'+(l.rate>0?(l.rate+'%'):'Pa taksë')+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:right">'+docMoney(l.base)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:center">'+vatShow(v)+'</td>'+
      '<td style="'+bd+';padding:3px 6px;text-align:right">'+docMoney(l.base+v)+'</td></tr>';
  }).join('');
  const hd='padding:4px 4px;'+bd+';text-align:center;font-weight:normal';
  const head=['Përshkrimi i Mallit ose Shërbimit','Njësia e Matjes','Sasia','Çmimi për njësi pa tvsh','Zbritje %','Norma e TVSH','Vlera pa TVSH (sasi x çmimi)','TVSH (vlera)','Vlera Totale'];
  const colg='<colgroup><col style="width:28%"><col style="width:9%"><col style="width:8%"><col style="width:10%"><col style="width:8%"><col style="width:10%"><col style="width:11%"><col style="width:6%"><col style="width:10%"></colgroup>';
  const pg='font-family:\'DejaVu Sans\',Helvetica,Arial,sans-serif;color:#000;background:#fff;width:595pt;max-width:100%;margin:0 auto;padding:25pt 33pt 30pt;box-sizing:border-box;font-size:9pt;line-height:1.2';
  const lblTd='padding:0 0 10pt 0;vertical-align:top;text-align:left';
  const valTd='padding:0 0 10pt 0;vertical-align:top';
  const vEsc=v=>esc(v).replace(/\n/g,'<br>');
  const row=(l,v)=>'<tr><td style="'+lblTd+'">'+l+'</td><td style="'+valTd+'">'+vEsc(v)+'</td></tr>';
  const totRow=(l,v)=>'<tr><td style="padding:1pt 10pt 1pt 0;text-align:right">'+l+'</td><td style="padding:1pt 0;text-align:right">'+v+'</td></tr>';
  const html='<div style="'+pg+'">'+
    '<div style="text-align:center;font-size:18pt;margin:0 0 15pt">FATURË</div>'+
    '<table style="width:100%;border-collapse:collapse;font-size:9pt"><colgroup><col style="width:230pt"><col></colgroup>'+
    row('Shitësi:',seller.name)+
    row('Adresa:',seller.addr)+
    row('Numri Unik i Identifikimit :',seller.nui)+
    row('Data dhe ora e lëshimit të faturës:',dtime)+
    row('Numri i Faturës:',no)+
    row('Operatori:',op)+
    row('Kodin e vendit të ushtrimit të veprimtarisë:',place)+
    row('Lloji i Faturës:',typeLbl)+
    '</table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:9pt;margin-top:12pt"><colgroup><col style="width:230pt"><col></colgroup>'+
    row('Blerësi:',buyer.name)+
    row('Adresa:',buyer.addr)+
    row('Numri Unik i Identifikimit:',buyer.nui)+
    '</table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:8pt;margin-top:12pt;table-layout:fixed">'+colg+
    '<thead><tr>'+head.map(h=>'<th style="'+hd+'">'+h+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:8pt;margin-top:10pt"><colgroup><col><col style="width:95pt"></colgroup>'+
    totRow('Vlera pa TVSH',docMoney(base))+
    totRow('Vlera totale e TVSH-së',vatShow(vat))+
    totRow('Totali per tu paguar (LEK)',docMoney(total))+
    '</table>'+
    '<div style="font-size:8pt;margin:24pt 0 6pt">Shpërndarja e TVSH-së</div>'+
    '<table style="width:62%;border-collapse:collapse;font-size:8pt"><colgroup><col style="width:34%"><col style="width:36%"><col style="width:30%"></colgroup>'+
    '<tr><th style="'+hd+'">Norma e TVSH-së</th><th style="'+hd+'">Baza e tatueshme (LEK)</th><th style="'+hd+'">Vlera e TVSH-së(LEK)</th></tr>'+
    '<tr><td style="'+bd+';padding:3px 6px;text-align:center">'+rateLbl+'</td><td style="'+bd+';padding:3px 6px;text-align:center">'+docMoney(base)+'</td><td style="'+bd+';padding:3px 6px;text-align:center">'+vatShow(vat)+'</td></tr></table>'+
    '<table style="width:100%;border-collapse:collapse;font-size:9pt;margin-top:14pt"><colgroup><col style="width:215pt"><col></colgroup>'+
    '<tr><td style="padding:0 0 6pt 0">Numri i sigurisë së lëshuesit të faturës (NSLF):</td><td style="padding:0 0 6pt 0;font-size:10pt">'+esc(nslf)+'</td></tr>'+
    '<tr><td style="padding:0">Numri identifikues të veçantë të faturës (NIVF):</td><td style="padding:0;font-size:10pt">'+esc(nivf)+'</td></tr>'+
    '</table>'+
    '</div>';
  const aoa=[['FATURË',no],['Shitësi:',seller.name],['Adresa:',seller.addr],['Numri Unik i Identifikimit :',seller.nui],['Data dhe ora e lëshimit të faturës:',dtime],['Numri i Faturës:',no],['Operatori:',op],['Kodin e vendit të ushtrimit të veprimtarisë:',place],['Lloji i Faturës:',typeLbl],['Blerësi:',buyer.name],['Adresa:',buyer.addr],['Numri Unik i Identifikimit:',buyer.nui],[],head.slice()];
  lines.forEach(l=>{const v=l.base*l.rate/100; aoa.push([l.desc,l.unit,+qtyF(l.qty),+docMoney(l.price),+docMoney(l.disc),l.rate>0?(l.rate+'%'):'Pa taksë',+docMoney(l.base),Number(v)?+docMoney(v):0,+docMoney(l.base+v)]);});
  aoa.push([],['Vlera pa TVSH',+docMoney(base)],['Vlera totale e TVSH-së',Number(vat)?+docMoney(vat):0],['Totali per tu paguar (LEK)',+docMoney(total)],[],['Shpërndarja e TVSH-së'],['Norma e TVSH-së','Baza e tatueshme (LEK)','Vlera e TVSH-së(LEK)'],[rateLbl,+docMoney(base),Number(vat)?+docMoney(vat):0],[],['Numri i sigurisë së lëshuesit të faturës (NSLF):',nslf],['Numri identifikues të veçantë të faturës (NIVF):',nivf]);
  return {kind:kind,id:id,title:'Faturë '+no,fileName:(kind==='inv'?'Fatura-':'Blerje-')+String(no).replace(/[^\w\-]+/g,'_'),html:html,aoa:aoa};
}
function closeModal(){const md=document.querySelector('.modal'); if(md){md.style.width='';md.style.maxWidth='';} $('modalBg').classList.remove('on');}
function openDoc(kind,id){
  const d=fiscalDoc(kind,id); if(!d){toast('Dokumenti nuk u gjet','err');return;}
  openModal(d.title,'<div style="background:#e9edf3;padding:12px;border-radius:8px;max-height:66vh;overflow:auto"><div style="background:#fff;box-shadow:0 2px 14px rgba(0,0,0,.18);width:595pt;max-width:100%;margin:0 auto">'+d.html+'</div></div>',
    '<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost" onclick="docExcel(\''+kind+'\',\''+id+'\')">Eksporto Excel</button><button class="btn" onclick="docPrint(\''+kind+'\',\''+id+'\')">Printo / PDF</button>');
  const md=document.querySelector('.modal'); if(md){md.style.width='900px';md.style.maxWidth='97vw';}
}
"""

rep('/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */', BLOCK + '\n/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
