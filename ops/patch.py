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

# 1) Faturat e shitjes: mbaj id-të e dokumenteve pê� çdo rresht
rep("fmt(Math.max(0,invTotal(i)-(i.paid||0))),i.status])]};",
    "fmt(Math.max(0,invTotal(i)-(i.paid||0))),i.status])],refs:invs.map(i=>[{c:0,k:'inv',id:i.id}])};")

# 2) Faturat e blerjes: mbaj id-të e dokumenteve pê� çdo rresht
rep("fmt(p.amount+purVAT(p)),p.status])]};",
    "fmt(p.amount+purVAT(p)),p.status])],refs:purs.map(p=>[{c:1,k:'pur',id:p.id}])};")

# 3) cardTableHtml: qelizat me referencë dokumentid pér s.replace