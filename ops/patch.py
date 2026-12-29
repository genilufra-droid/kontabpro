# Patch i vogel per index.html. Modeli: rep(a, b) ben zevendesimin e sakte (nje here); del me gabim nese mungon.
import sys
p = 'index.html'
s = open(p, encoding='utf-8').read()

def rep(a, b):
    global s
    if a not in s:
        print('MISSING_PATTERN:', a[:100].replace('\n', ' '))
        sys.exit(1)
    s = s.replace(a, b, 1)

# TEST 1: klienti hyn automatikisht ne portal pas hyrjes
rep("""  sbSetStatus('I lidhur si '+em+' \u00b7 '+sbModeLabel());toast('U lidhe n\u00eb Supabase si '+em,'ok');
}""", """  sbSetStatus('I lidhur si '+em+' \u00b7 '+sbModeLabel());toast('U lidhe n\u00eb Supabase si '+em,'ok');
  if(sbMode==='client'){try{await sbSyncPullDetailed({auto:true})}catch(e){}}
}""")
rep("""async function sbSyncPullDetailed(){
  try{""", """async function sbSyncPullDetailed(opts){
  try{""")
rep("""    if(!confirm('Merr gjith\u00e7ka nga Supabase do t\u00eb z\u00ebvend\u00ebsoj\u00eb list\u00ebn lokale t\u00eb firmave dhe librat me t\u00eb dh\u00ebnat online. Vazhdo?'))return;""", """    if(!(opts&&opts.auto)&&!confirm('Merr gjith\u00e7ka nga Supabase do t\u00eb z\u00ebvend\u00ebsoj\u00eb list\u00ebn lokale t\u00eb firmave dhe librat me t\u00eb dh\u00ebnat online. Vazhdo?'))return;""")

open(p, 'w', encoding='utf-8').write(s)
print('PATCH_OK')
