# KontabPro — Implementimi Supabase + GitHub (29.12.2026)

## ✅ Supabase (projekti KontabPro)
- **Ref:** `fnyfbwyifulayaawixvn` · **URL:** https://fnyfbwyifulayaawixvn.supabase.co · eu-central-1 · ACTIVE_HEALTHY
- **Skema:** `supabase/migrations/20261229_kontabpro_schema_rls.sql` (e aplikuar në databazë; e ruajtur si skedar për riprodhueshmëri, nuk shfaqet në historikun e migracioneve të CLI sepse u aplikua përmes SQL API)
- **19 tabela:** profiles, offices, office_members, companies, company_users, contacts, invoices, purchases, employees, payroll_entries, bank_accounts, bank_transactions, items, stock_moves, journal_entries, office_tasks, deadlines, messages, audit_logs
- **RLS:** aktiv në të 19 tabelat · **29 politika** · funksione `is_office_member`, `is_any_office_member`, `is_company_user`, `can_access_company`, `set_updated_at`
- Kolona `legacy_id` në çdo entitet + `companies.data_snapshot` (JSONB) për sinkronizimin e prototipit localStorage → Supabase pa humbur lidhjet.
- **Çelësi publishable** `kontabpro_web` u krijua (i sigurt për browser; RLS e mbron). Çelësi sekret/service_role **nuk** u vendos në frontend.
- Fjalëkalimi i databazës: `kontabpro-supabase-db-password.txt` (ruaje në password manager, pastaj fije kopjen).

## ✅ Frontend — `kontabpro-v8.html`
- Kopje e v7 + moduli Supabase:
  - Supabase JS client (CDN) me fallback: nëse CDN/interneti mungon (p.sh. preview), aplikacioni vazhdon lokalisht.
  - **Cilësimet → karta “Supabase — lidhje cloud”**: Hyr / Krijo llogari / Dil / Testo lidhjen.
  - Pas hyrjes krijohet automatikisht **zyra + anëtarësia owner** (`sbEnsureOffice`).
  - **Dërgo firmat në Supabase** (upsert sipas uuid të hartuar lokal → `companies`, me `data_snapshot` për firmat e hapura) dhe **Merr firmat nga Supabase** (bashkim me firmat lokale, pa fshirë librat e hapur).
- Sintaksa JavaScript u verifikua me Node (1 skript inline OK, 3631 rreshta).

## GitHub (në vend të Vercel)
- Gjatë implementimit u krijua përkohësisht një projekt Vercel, por u **fshij** sipas kërkesës së përdoruesit — nuk përdoret Vercel.
- Aplikacioni mbahet në **GitHub repository** (root: `index.html`), gati edhe për GitHub Pages.

## ▶️ Hapat e parë të përdorimit
1. Hap `kontabpro-v8.html` (jashtë preview-it, ku CDN funksionon) → **Cilësimet → Supabase → Krijo llogari** (ose Hyr).
2. Nëse Supabase kërkon konfirmim email-i, konfirmoje dhe pastaj Hyr.
3. Kliko **Dërgo firmat në Supabase** → verifiko në Supabase Table Editor → `companies` / `offices`.
4. Nëse aktivizon GitHub Pages, në Supabase Auth → URL Configuration shto URL-në e Pages-it te Redirect URLs / Site URL.
