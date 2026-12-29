# Patch: Pamja PDF e faturës si faqe e vetme A4 (jo e ndarë në tabela), e pozicionuar si PDF-ja e SelfCare; linku hap këtë pamje me butonat Printo / PDF dhe Eksporto Excel.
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
/* ================= PAMJA PDF (A4) E FATURËS — IDENTIKE ME SELFCARE ================= */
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
  const vEsc=v=>esc(v).replace(/\n/g,'<br>');
  const metaRow=(l,v,mb)=>'<div style="display:flex;margin-bottom:'+(mb==null?9.5:mb)+'pt;line-height:11pt"><div style="width:237pt;flex:none">'+l+'</div><div style="flex:1">'+vEsc(v)+'</div></div>';
  const rows=lines.map(l=>{const v=l.base*l.rate/100;
    return '<tr>'+
      '<td style="'+bd+';padding:2px 6px;text-align:left;height:20pt">'+esc(l.desc)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:center">'+esc(l.unit)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:center">'+qtyF(l.qty)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:right">'+docMoney(l.price)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:center">'+docMoney(l.disc)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:center">'+(l.rate>0?(l.rate+'%'):'Pa taksë')+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:right">'+docMoney(l.base)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:center">'+vatShow(v)+'</td>'+
      '<td style="'+bd+';padding:2px 6px;text-align:right">'+docMoney(l.base+v)+'</td></tr>';
  }).join('');
  const hd='padding:2px 4px;'+bd+';text-align:center;font-weight:normal;vertical-align:middle';
  const head=['Përshkrimi i Mallit ose Shërbimit','Njësia e Matjes','Sasia','Çmimi për njësi pa tvsh','Zbritje %','Norma e TVSH','Vlera pa TVSH (sasi x çmimi)','TVSH (vlera)','Vlera Totale'];
  const colg='<colgroup><col style="width:28%"><col style="width:9%"><col style="width:8%"><col style="width:10%"><col style="width:8%"><col style="width:10%"><col style="width:11%"><col style="width:6%"><col style="width:10%"></colgroup>';
  const totRow=(l,v)=>'<tr><td style="padding:0 10pt 0 0;text-align:right;height:20pt">'+l+'</td><td style="padding:0;text-align:right">'+v+'</td></tr>';
  const pageH=Math.max(842,338+34+lines.length*20+190);
  const html='<div style="position:relative;width:595pt;max-width:100%;height:'+pageH+'pt;background:#fff;margin:0 auto;font-family:\'DejaVu Sans\',Helvetica,Arial,sans-serif;color:#000;font-size:9pt;line-height:1.15">'+
    '<div style="position:absolute;left:0;right:0;top:22pt;text-align:center;font-size:18pt;line-height:1.1">FATURË</div>'+
    '<div style="position:absolute;left:33pt;right:33pt;top:58pt">'+
      metaRow('Shitësi:',seller.name)+
      metaRow('Adresa:',seller.addr)+
      metaRow('Numri Unik i Identifikimit :',seller.nui,26)+
      metaRow('Data dhe ora e lëshimit të faturës:',dtime)+
      metaRow('Numri i Faturës:',no)+
      metaRow('Operatori:',op)+
      metaRow('Kodin e vendit të ushtrimit të veprimtarisë:',place)+
      metaRow('Lloji i Faturës:',typeLbl,0)+
    '</div>'+
    '<div style="position:absolute;left:33pt;right:33pt;top:262pt">'+
      metaRow('Blerësi:',buyer.name)+
      metaRow('Adresa:',buyer.addr)+
      metaRow('Numri Unik i Identifikimit:',buyer.nui,0)+
    '</div>'+
    '<div style="position:absolute;left:30pt;right:36pt;top:338pt">'+
      '<table style="width:100%;border-collapse:collapse;font-size:8pt;table-layout:fixed">'+colg+'<thead><tr style="height:34pt">'+head.map(h=>'<th style="'+hd+'">'+h+'</th>').join('')+'</tr></thead><tbody>'+rows+'</tbody></table>'+
      '<table style="width:100%;border-collapse:collapse;font-size:8pt;margin-top:9pt"><colgroup><col><col style="width:88pt"></colgroup>'+
        totRow('Vlera pa TVSH',docMoney(base))+
        totRow('Vlera totale e TVSH-së',vatShow(vat))+
        totRow('Totali per tu paguar (LEK)',docMoney(total))+
      '</table>'+
      '<div style="font-size:8pt;margin:12pt 0 4pt">Shpërndarja e TVSH-së</div>'+
      '<table style="width:360pt;max-width:100%;border-collapse:collapse;font-size:8pt"><colgroup><col style="width:112pt"><col style="width:138pt"><col style="width:110pt"></colgroup>'+
        '<tr><th style="'+hd+'">Norma e TVSH-së</th><th style="'+hd+'">Baza e tatueshme (LEK)</th><th style="'+hd+'">Vlera e TVSH-së(LEK)</th></tr>'+
        '<tr><td style="'+bd+';padding:2px 6px;text-align:center;height:19pt">'+rateLbl+'</td><td style="'+bd+';padding:2px 6px;text-align:center">'+docMoney(base)+'</td><td style="'+bd+';padding:2px 6px;text-align:center">'+vatShow(vat)+'</td></tr></table>'+
      '<table style="width:100%;border-collapse:collapse;font-size:9pt;margin-top:16pt"><colgroup><col style="width:220pt"><col></colgroup>'+
        '<tr><td style="padding:0 0 10pt 0">Numri i sigurisë së lëshuesit të faturës (NSLF):</td><td style="padding:0 0 10pt 0;font-size:10pt">'+esc(nslf)+'</td></tr>'+
        '<tr><td style="padding:0">Numri identifikues të veçantë të faturës (NIVF):</td><td style="padding:0;font-size:10pt">'+esc(nivf)+'</td></tr>'+
      '</table>'+
    '</div>'+
  '</div>';
  const aoa=[['FATURË',no],['Shitësi:',seller.name],['Adresa:',seller.addr],['Numri Unik i Identifikimit :',seller.nui],['Data dhe ora e lëshimit të faturës:',dtime],['Numri i Faturës:',no],['Operatori:',op],['Kodin e vendit të ushtrimit të veprimtarisë:',place],['Lloji i Faturës:',typeLbl],['Blerësi:',buyer.name],['Adresa:',buyer.addr],['Numri Unik i Identifikimit:',buyer.nui],[],head.slice()];
  lines.forEach(l=>{const v=l.base*l.rate/100; aoa.push([l.desc,l.unit,+qtyF(l.qty),+docMoney(l.price),+docMoney(l.disc),l.rate>0?(l.rate+'%'):'Pa taksë',+docMoney(l.base),Number(v)?+docMoney(v):0,+docMoney(l.base+v)]);});
  aoa.push([],['Vlera pa TVSH',+docMoney(base)],['Vlera totale e TVSH-së',Number(vat)?+docMoney(vat):0],['Totali per tu paguar (LEK)',+docMoney(total)],[],['Shpërndarja e TVSH-së'],['Norma e TVSH-së','Baza e tatueshme (LEK)','Vlera e TVSH-së(LEK)'],[rateLbl,+docMoney(base),Number(vat)?+docMoney(vat):0],[],['Numri i sigurisë së lëshuesit të faturës (NSLF):',nslf],['Numri identifikues të veçantë të faturës (NIVF):',nivf]);
  return {kind:kind,id:id,title:'Faturë '+no,fileName:(kind==='inv'?'Fatura-':'Blerje-')+String(no).replace(/[^\w\-]+/g,'_'),html:html,aoa:aoa};
}
function openDoc(kind,id){
  const d=fiscalDoc(kind,id); if(!d){toast('Dokumenti nuk u gjet','err');return;}
  openModal(d.title,
    '<div style="background:#d9dee7;border-radius:8px;padding:14px 8px;max-height:78vh;overflow:auto"><div style="margin:0 auto;max-width:100%;width:fit-content"><div style="box-shadow:0 3px 18px rgba(0,0,0,.25);max-width:100%;overflow:hidden">'+d.html+'</div></div></div>',
    '<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost" onclick="docExcel(\''+kind+'\',\''+id+'\')">Eksporto Excel</button><button class="btn" onclick="docPrint(\''+kind+'\',\''+id+'\')">Printo / PDF</button>');
  const md=document.querySelector('.modal'); if(md){md.style.width='96vw';md.style.maxWidth='96vw';}
}
function docPrint(kind,id){
  const d=fiscalDoc(kind,id); if(!d)return;
  if(!document.getElementById('docPageStyle')){const st=document.createElement('style');st.id='docPageStyle';st.textContent='@page{size:A4;margin:0}';document.head.appendChild(st);}
  $('printArea').innerHTML=d.html; window.print(); toast('Zgjidh "Ruaj si PDF" në printim','ok');
}
"""

rep('/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */', BLOCK + '\n/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
