# KontabPro v8

Zyra kontabiliteti për **100 firma kliente** në një aplikacion të vetëm (single-file),
me panel zyre, librat automatikë, fiskalizim (demo), portalin e klientit dhe lidhje **Supabase** (PostgreSQL + Auth + RLS).

## Veçoritë kryesore

- **Paneli i zyrës — 100 firma:** KPI, tarifa, afate, detyra, mesazhe nga portali dhe gatishmëria 2027 për të gjitha firmat.
- **Librat mujorë:** libri i shitjeve/blerjeve, TVSH, pagat & kontributet, bilanci provë/ditari — me filtra Elif-style (Periudha · Llogaria · Origjina) dhe Fletë Hyrje/Dalje për stokun.
- **Eksport kudo:** klientë, furnitorë, artikuj, fatura, banka, paga, ditar, detyrime — CSV / Excel (.xls) / XML / JSON / Printim-PDF.
- **Mbyllje automatike e muajit** me 1 klik + paketa mujore për eksport.
- **Simuluesi TVSH 2026 → 2027:** TVSH 21%/10% dhe pragu 5.000.000 ALL nga 1.1.2027, me eksport CSV.
- **Supabase (live, opsionale):** 19 tabela, RLS për izolimin midis firmave, Auth me email+fjalëkalim, sinkronizim firmash nga **Cilësimet → Supabase**.
- **Fallback lokal:** pa internet / pa hyrje Supabase, të dhënat vazhdojnë në `localStorage` të browser-it.

## Si ta hapësh

Thjesht hap `index.html` në browser (ose shërbeje me një server statik, p.sh. `npx serve .`).
Për lidhjen cloud duhet internet (biblioteka Supabase ngarkohet nga CDN); në preview pa internet funksionon mënyra lokale.

## Supabase — konfigurimi

1. Krijo një projekt në [supabase.com](https://supabase.com) (rajon EU).
2. Në **SQL Editor** ekzekuto skedarin `supabase/migrations/20261229_kontabpro_schema_rls.sql`
   (19 tabela + RLS + 29 politika).
3. Në **Settings → API** kopjo **Project URL** dhe çelësin **publishable/anon**.
4. Në `index.html` përditëso `SUPABASE_CONFIG` (url + publishableKey).
5. Në aplikacion: **Cilësimet → Krijo llogari** (ose Hyr) → zyra krijohet automatikisht → **Dërgo firmat në Supabase**.

> Siguria: çelësi **publishable** është i sigurt për browser sepse RLS e mbron.
> **Kurrë** mos vendos çelësin sekret/`service_role` ose fjalëkalimin e databazës në frontend ose në repo.
> (`.env.example` tregon variablat për një build të ardhshëm; `index.html` aktual i ka të ngulitura në `SUPABASE_CONFIG`.)

## Struktura e repo-s

```
index.html                                  # aplikacioni i plotë (HTML/CSS/JS, single-file)
supabase/migrations/20261229_kontabpro_schema_rls.sql   # skema + RLS
docs/IMPLEMENTIMI-SUPABASE.md               # shënime implementimi
.env.example                                # shembull variablash (pa sekrete)
```

## GitHub Pages (opsionale)

Repo-ja mund të shërbehet edhe nga GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / (root)**.
Meqenëse aplikacioni është `index.html` në root, nuk kërkohet asnjë build.

## Kufizimet e prototipit (demo)

- Fiskalizimi / Platforma Qendrore / SelfCare është **simulim** — prodhimi kërkon softuer të certifikuar DPT–AKSHI.
- Autentikimi i portalit të klientit në prototip është demo (browser); hyrja reale është ajo e Supabase Auth.
- Tatimi mbi fitimin është vlerësim; parapagimi zyrtar llogaritet nga viti paraprak (÷12).
- Autopilot-i ekzekutohet vetëm sa është i hapur tab-i.

## Zhvillimi

- Pa build step. Ndrysho `index.html`, verifiko sintaksën JS, pastaj:
  `git add . && git commit -m "..." && git push`
