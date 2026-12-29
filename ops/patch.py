# Patch: kartela me tab (Info, Pagesat, Faturat, Blerjet...), PDF me kartele permbledhese + tabela posht tabela, Excel REAL .xlsx.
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
/* ================= KARTELA ME TAB + EXCEL REAL (.xlsx) ================= */
function cardTabLabel(n){
  n=String(n||'');
  if(/^Aging/i.test(n))return 'Aging';
  if(/^Faturat e shitjes/i.test(n))return 'Faturat';
  if(/^Faturat e blerjes/i.test(n))return 'Blerjet';
  if(/^Pagesat/i.test(n))return 'Pagesat';
  if(/^Lëvizjet/i.test(n))return 'Lëvizjet';
  if(/^Shitjet/i.test(n))return 'Shitjet';
  if(/^Blerjet/i.test(n))return 'Blerjet';
  return n.split(' ')[0]||'Të tjera';
}
function cardTableHtml(t){
  if(!t.rows||t.rows.length<2)return '<p class="mut small">Pa të dhëna.</p>';
  return '<div style="overflow:auto;max-height:320px"><table><thead><tr>'+t.rows[0].map(h=>'<th>'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+t.rows.slice(1).map(r=>'<tr>'+r.map(c=>'<td>'+esc(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function cardTab(i){
  document.querySelectorAll('#mBody .cardsec').forEach((el,j)=>{el.style.display=(j===i)?'':'none'});
  document.querySelectorAll('#mBody .cardtab').forEach((b,j)=>{b.className='btn sm cardtab'+(j===i?'':' ghost')});
}
function cardRender(m,extraFoot){
  const secs=[{label:'Info',html:'<dl class="kv" style="margin-bottom:4px">'+m.kv.map(r=>'<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>').join('')+'</dl>'}];
  m.tables.forEach(t=>secs.push({label:cardTabLabel(t.name)+' ('+Math.max(0,t.rows.length-1)+')',html:cardTableHtml(t)}));
  const bar='<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">'+secs.map((s,i)=>'<button class="btn sm cardtab'+(i?' ghost':'')+'" onclick="cardTab('+i+')">'+esc(s.label)+'</button>').join('')+'</div>';
  const body=bar+secs.map((s,i)=>'<div class="cardsec" style="'+(i?'display:none':'')+'">'+s.html+'</div>').join('');
  const k=m.kind,id=m.id;
  openModal(m.title,body,'<button class="btn ghost" onclick="closeModal()">Mbyll</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'pdf\')">PDF</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'excel\')">Excel</button><button class="btn ghost sm" onclick="cardExport(\''+k+'\',\''+id+'\',\'json\')">JSON</button>'+(extraFoot||''));
}
function cardPdf(title,company,kv,tables,note){
  let h='<div style="font-family:Arial;padding:24px;max-width:960px;margin:auto"><div style="border-bottom:3px solid #111827;padding-bottom:10px;margin-bottom:12px"><h1 style="margin:0;font-size:19px">'+esc(title)+'</h1><div>'+esc(company)+' · Gjeneruar më '+new Date().toLocaleString('sq-AL')+'</div></div>';
  if(kv&&kv.length)h+='<div style="border:1px solid #ccc;padding:10px 12px;margin-bottom:12px"><h3 style="margin:0 0 8px;font-size:13px">Përmbledhje</h3><table style="width:100%;border-collapse:collapse;font-size:11px">'+kv.map(r=>'<tr><td style="padding:4px 6px;border:1px solid #ccc;width:45%">'+esc(r[0])+'</td><td style="padding:4px 6px;border:1px solid #ccc;font-weight:bold">'+esc(r[1])+'</td></tr>').join('')+'</table></div>';
  tables.forEach(t=>{
    h+='<h3 style="margin:16px 0 6px;font-size:13px">'+esc(t.name)+'</h3>';
    if(!t.rows||t.rows.length<2){h+='<p style="font-size:11px;color:#666;margin:0">Pa të dhëna.</p>';return;}
    h+='<table style="width:100%;border-collapse:collapse;font-size:10px"><tr>'+t.rows[0].map(c=>'<th style="text-align:left;padding:4px 6px;border:1px solid #ccc;background:#eef2f7">'+esc(c)+'</th>').join('')+'</tr>'+t.rows.slice(1).map(r=>'<tr>'+r.map(c=>'<td style="padding:4px 6px;border:1px solid #ccc">'+esc(c)+'</td>').join('')+'</tr>').join('')+'</table>';
  });
  h+='<p style="font-size:11px;color:#666">'+(note?esc(note)+'. ':'')+'Ruaj si PDF nga dritarja e printimit.</p></div>';
  $('printArea').innerHTML=h; window.print(); toast('PDF: zgjidh "Ruaj si PDF" në printim','ok');
}
async function exportExcelXLS(name,title,sheets){
  const baseName=String(name||'eksport').replace(/\.xlsx?$/i,'');
  try{
    const X=await loadXLSX();
    const wb=X.utils.book_new();
    (sheets||[]).forEach((sh,i)=>{
      const aoa=(sh.rows||[]).map(r=>r.map(c=>{if(typeof c!=='string')return c==null?'':c; const t=c.trim(); return /^-?\d+(\.\d+)?$/.test(t)?parseFloat(t):c;}));
      const ws=X.utils.aoa_to_sheet(aoa.length?aoa:[['(pa të dhëna)']]);
      ws['!cols']=(aoa[0]||[]).map((_,j)=>({wch:Math.min(42,Math.max(10,...aoa.slice(0,60).map(r=>String(r[j]??'').length+2)))}));
      let nm=String(sh.name||('Fleta'+(i+1))).replace(/[\\\/?*\[\]:]/g,' ').trim().slice(0,31)||('Fleta'+(i+1));
      let n=1,orig=nm; while(wb.SheetNames.includes(nm)){nm=(orig.slice(0,28)+'_'+n).slice(0,31);n++;}
      X.utils.book_append_sheet(wb,ws,nm);
    });
    X.writeFile(wb,baseName+'.xlsx');
    toast('U eksportua Excel: '+baseName+'.xlsx','ok');
    return;
  }catch(e){}
  const escX=v=>String(v??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  let body='<h2 style="font-family:Arial;margin:0 0 8px">'+escX(title)+'</h2>';
  (sheets||[]).forEach(sh=>{
    body+='<h3 style="font-family:Arial;margin:16px 0 6px;color:#0f2040">'+escX(sh.name)+'</h3><table border="1" cellspacing="0" cellpadding="5" style="border-collapse:collapse;font-family:Arial;font-size:12px">';
    (sh.rows||[]).forEach((r,idx)=>{body+='<tr>'+r.map(c=>idx===0?'<th style="background:#eef2f7;font-weight:bold;text-align:left">'+escX(c)+'</th>':'<td>'+escX(c)+'</td>').join('')+'</tr>'});
    body+='</table>';
  });
  const html='<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:x="urn:schemas-microsoft-com:office:excel"><head><meta charset="utf-8"><title>'+escX(title)+'</title></head><body>'+body+'</body></html>';
  download(baseName+'.xls','\ufeff'+html,'application/vnd.ms-excel;charset=utf-8');
  toast('U eksportua Excel (HTML): '+baseName+'.xls','ok');
}
"""

rep('/* ================= INIT ================= */', BLOCK + '\n/* ================= INIT ================= */')

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
