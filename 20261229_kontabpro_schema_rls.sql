-- KontabPro v1 — schema multi-tenant (zyre kontabiliteti + 100 firma kliente)
-- RLS: personeli i zyres sheh firmat e zyres se tij; perdoruesi i portalit te klientit sheh vetem firmen e tij.
-- legacy_id: id origjinale nga prototipi localStorage (uid()/comp_2...) per upsert pa humbur lidhjet.

create extension if not exists pgcrypto;

-- updated_at trigger
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin new.updated_at = now(); return new; end $$;

-- ===== PROFILES / OFFICES / MEMBERSHIP =====
create table if not exists public.profiles (
  id uuid primary key,
  email text unique not null,
  full_name text default '',
  role text not null default 'accountant' check (role in ('admin','owner','accountant','assistant','client_owner','client_viewer')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.offices (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  nipt text default '',
  email text default '',
  created_by uuid,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.office_members (
  id uuid primary key default gen_random_uuid(),
  office_id uuid not null references public.offices(id) on delete cascade,
  user_id uuid not null,
  email text default '',
  role text not null default 'accountant' check (role in ('owner','admin','accountant','assistant','viewer')),
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (office_id, user_id)
);

create table if not exists public.companies (
  id uuid primary key default gen_random_uuid(),
  office_id uuid not null references public.offices(id) on delete cascade,
  legacy_id text,
  name text not null,
  nipt text default '',
  sector text default '',
  city text default '',
  address text default '',
  email text default '',
  phone text default '',
  accountant_name text default '',
  accountant_id uuid,
  emp_count integer not null default 0 check (emp_count >= 0),
  status text not null default 'aktive',
  is_vat_registered boolean not null default false,
  fee_monthly numeric(14,2) not null default 0 check (fee_monthly >= 0),
  fee_status text default '',
  joined_date date,
  settings jsonb not null default '{}'::jsonb,
  data_snapshot jsonb,
  snapshot_updated_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists companies_office_legacy_uidx on public.companies (office_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create unique index if not exists companies_office_nipt_uidx on public.companies (office_id, nipt) where nipt is not null and nipt <> '';

create table if not exists public.company_users (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  user_id uuid not null,
  email text default '',
  role text not null default 'client_owner' check (role in ('client_owner','client_viewer','accountant','viewer')),
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (company_id, user_id)
);

-- ===== HELPERS (security definer, shmangen rekursionet RLS) =====
create or replace function public.is_office_member(p_office_id uuid)
returns boolean language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null or p_office_id is null then return false; end if;
  return exists (select 1 from public.office_members om where om.office_id = p_office_id and om.user_id = auth.uid() and om.is_active);
end $$;

create or replace function public.is_any_office_member()
returns boolean language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null then return false; end if;
  return exists (select 1 from public.office_members om where om.user_id = auth.uid() and om.is_active);
end $$;

create or replace function public.is_company_user(p_company_id uuid)
returns boolean language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null or p_company_id is null then return false; end if;
  return exists (select 1 from public.company_users cu where cu.company_id = p_company_id and cu.user_id = auth.uid() and cu.is_active);
end $$;

create or replace function public.can_access_company(p_company_id uuid)
returns boolean language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null or p_company_id is null then return false; end if;
  return public.is_company_user(p_company_id)
      or exists (select 1 from public.companies c join public.office_members om on om.office_id = c.office_id
                 where c.id = p_company_id and om.user_id = auth.uid() and om.is_active);
end $$;

-- ===== CONTACTS (kliente & furnitore) =====
create table if not exists public.contacts (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  type text not null default 'klient' check (type in ('klient','furnitor','te_dyja')),
  name text not null,
  nipt text default '',
  email text default '',
  phone text default '',
  address text default '',
  is_vat_registered boolean not null default false,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists contacts_company_legacy_uidx on public.contacts (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';

-- ===== INVOICES (shitje) & PURCHASES (blerje) =====
create table if not exists public.invoices (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  invoice_no text not null default '',
  counterparty_id uuid references public.contacts(id) on delete set null,
  counterparty_name text default '',
  counterparty_nipt text default '',
  description text default '',
  invoice_date date not null default current_date,
  due_date date,
  amount_net numeric(14,2) not null default 0 check (amount_net >= 0),
  vat_rate numeric(6,2) not null default 20,
  vat_amount numeric(14,2) generated always as (round(amount_net * vat_rate / 100, 2)) stored,
  total_amount numeric(14,2) generated always as (amount_net + round(amount_net * vat_rate / 100, 2)) stored,
  amount_paid numeric(14,2) not null default 0 check (amount_paid >= 0),
  status text not null default 'e_papaguar',
  fiscalization_status text default '',
  fiscalization_number text default '',
  payment_method text default '',
  currency text not null default 'ALL',
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists invoices_company_legacy_uidx on public.invoices (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create index if not exists invoices_company_date_idx on public.invoices (company_id, invoice_date desc);
create index if not exists invoices_company_no_idx on public.invoices (company_id, invoice_no);

create table if not exists public.purchases (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  doc_no text not null default '',
  supplier_id uuid references public.contacts(id) on delete set null,
  supplier_name text default '',
  description text default '',
  category text default '',
  purchase_date date not null default current_date,
  amount_net numeric(14,2) not null default 0 check (amount_net >= 0),
  vat_rate numeric(6,2) not null default 20,
  vat_amount numeric(14,2) generated always as (round(amount_net * vat_rate / 100, 2)) stored,
  total_amount numeric(14,2) generated always as (amount_net + round(amount_net * vat_rate / 100, 2)) stored,
  status text not null default 'e_papaguar',
  currency text not null default 'ALL',
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists purchases_company_legacy_uidx on public.purchases (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create index if not exists purchases_company_date_idx on public.purchases (company_id, purchase_date desc);

-- ===== EMPLOYEES & PAYROLL =====
create table if not exists public.employees (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  full_name text not null,
  role_title text default '',
  gross_salary numeric(14,2) not null default 0 check (gross_salary >= 0),
  children_count integer not null default 0 check (children_count >= 0),
  personal_id text default '',
  start_date date,
  is_active boolean not null default true,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists employees_company_legacy_uidx on public.employees (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';

create table if not exists public.payroll_entries (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  employee_id uuid not null references public.employees(id) on delete cascade,
  period text not null check (length(period) = 7 and substring(period, 5, 1) = '-'),
  gross numeric(14,2) not null default 0,
  employee_contributions numeric(14,2) not null default 0,
  tap_amount numeric(14,2) not null default 0,
  net_salary numeric(14,2) not null default 0,
  employer_contributions numeric(14,2) not null default 0,
  paid_at date,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (employee_id, period)
);

-- ===== BANK =====
create table if not exists public.bank_accounts (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  account_key text default '',
  name text not null,
  bank_name text default '',
  account_no text default '',
  currency text not null default 'ALL',
  accounting_account text default '',
  opening_balance numeric(14,2) not null default 0,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists bank_accounts_company_legacy_uidx on public.bank_accounts (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create unique index if not exists bank_accounts_company_key_uidx on public.bank_accounts (company_id, account_key) where account_key is not null and account_key <> '';

create table if not exists public.bank_transactions (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  bank_account_id uuid references public.bank_accounts(id) on delete set null,
  account_name text default '',
  legacy_id text,
  transaction_date date not null default current_date,
  description text default '',
  category text default '',
  amount_in numeric(14,2) not null default 0 check (amount_in >= 0),
  amount_out numeric(14,2) not null default 0 check (amount_out >= 0),
  amount_signed numeric(14,2) generated always as (amount_in - amount_out) stored,
  status text not null default 'pa_rregulluar',
  reference_no text default '',
  counterparty_id uuid references public.contacts(id) on delete set null,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists bank_tx_company_legacy_uidx on public.bank_transactions (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create index if not exists bank_tx_company_date_idx on public.bank_transactions (company_id, transaction_date desc);

-- ===== ITEMS & STOCK =====
create table if not exists public.items (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  code text default '',
  name text not null,
  category text default '',
  item_type text default 'mall',
  unit text default '',
  purchase_price numeric(14,2) not null default 0,
  sale_price numeric(14,2) not null default 0,
  vat_rate numeric(6,2) not null default 20,
  stock_qty numeric(14,3) not null default 0,
  min_stock numeric(14,3) not null default 0,
  supplier_id uuid references public.contacts(id) on delete set null,
  barcode text default '',
  is_active boolean not null default true,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists items_company_legacy_uidx on public.items (company_id, legacy_id) where legacy_id is not null and legacy_id <> '';
create unique index if not exists items_company_code_uidx on public.items (company_id, code) where code is not null and code <> '';

create table if not exists public.stock_moves (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  item_id uuid not null references public.items(id) on delete cascade,
  legacy_id text,
  move_date date not null default current_date,
  doc_no text default '',
  move_type text not null check (move_type in ('hyrje','dalje','korrigjim')),
  qty numeric(14,3) not null check (qty <> 0),
  note text default '',
  created_at timestamptz not null default now()
);
create index if not exists stock_moves_company_item_idx on public.stock_moves (company_id, item_id, move_date desc);

-- ===== JOURNAL / TASKS / DEADLINES / MESSAGES / AUDIT =====
create table if not exists public.journal_entries (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  legacy_id text,
  entry_date date not null default current_date,
  doc_no text default '',
  description text default '',
  account_code text not null,
  account_name text default '',
  debit numeric(14,2) not null default 0 check (debit >= 0),
  credit numeric(14,2) not null default 0 check (credit >= 0),
  source_type text default 'manual',
  source_ref text default '',
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  check (debit = 0 or credit = 0)
);
create index if not exists journal_company_date_idx on public.journal_entries (company_id, entry_date desc);
create index if not exists journal_company_account_idx on public.journal_entries (company_id, account_code, entry_date);

create table if not exists public.office_tasks (
  id uuid primary key default gen_random_uuid(),
  office_id uuid references public.offices(id) on delete cascade,
  company_id uuid references public.companies(id) on delete set null,
  legacy_id text,
  title text not null,
  description text default '',
  assignee_name text default '',
  assignee_id uuid,
  due_date date,
  priority text default 'normale',
  is_done boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.deadlines (
  id uuid primary key default gen_random_uuid(),
  office_id uuid references public.offices(id) on delete cascade,
  company_id uuid references public.companies(id) on delete cascade,
  legacy_id text,
  title text not null,
  due_date date not null,
  note text default '',
  is_done boolean not null default false,
  done_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists deadlines_due_idx on public.deadlines (due_date);

create table if not exists public.messages (
  id uuid primary key default gen_random_uuid(),
  office_id uuid references public.offices(id) on delete cascade,
  company_id uuid references public.companies(id) on delete cascade,
  sender_type text not null default 'office' check (sender_type in ('office','client','system')),
  sender_id uuid,
  sender_email text default '',
  subject text default '',
  body text default '',
  is_read boolean not null default false,
  created_at timestamptz not null default now()
);
create index if not exists messages_company_created_idx on public.messages (company_id, created_at desc);

create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  office_id uuid references public.offices(id) on delete set null,
  company_id uuid references public.companies(id) on delete set null,
  actor_id uuid,
  actor_email text default '',
  action text not null,
  entity_type text default '',
  entity_id text default '',
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);
create index if not exists audit_logs_company_created_idx on public.audit_logs (company_id, created_at desc);

-- general indexes
create index if not exists companies_office_idx on public.companies (office_id, status);
create index if not exists contacts_company_idx on public.contacts (company_id, name);
create index if not exists office_members_user_idx on public.office_members (user_id);
create index if not exists company_users_user_idx on public.company_users (user_id);
create index if not exists payroll_company_period_idx on public.payroll_entries (company_id, period);

-- updated_at triggers
do $$
declare t text;
begin
  foreach t in array array['profiles','offices','office_members','companies','company_users','contacts','invoices','purchases','employees','payroll_entries','bank_accounts','bank_transactions','items','office_tasks','deadlines']
  loop
    execute format('drop trigger if exists set_updated_at on public.%I', t);
    execute format('create trigger set_updated_at before update on public.%I for each row execute function public.set_updated_at()', t);
  end loop;
end $$;

-- ===== GRANTS (RLS vendos aksesin real) =====
grant usage on schema public to anon, authenticated, service_role;
grant select, insert, update, delete on all tables in schema public to authenticated, service_role;
grant select, insert, update, delete on all tables in schema public to anon;
grant execute on function public.is_office_member(uuid), public.is_any_office_member(), public.is_company_user(uuid), public.can_access_company(uuid) to anon, authenticated, service_role;

-- ===== RLS =====
alter table public.profiles enable row level security;
alter table public.offices enable row level security;
alter table public.office_members enable row level security;
alter table public.companies enable row level security;
alter table public.company_users enable row level security;
alter table public.contacts enable row level security;
alter table public.invoices enable row level security;
alter table public.purchases enable row level security;
alter table public.employees enable row level security;
alter table public.payroll_entries enable row level security;
alter table public.bank_accounts enable row level security;
alter table public.bank_transactions enable row level security;
alter table public.items enable row level security;
alter table public.stock_moves enable row level security;
alter table public.journal_entries enable row level security;
alter table public.office_tasks enable row level security;
alter table public.deadlines enable row level security;
alter table public.messages enable row level security;
alter table public.audit_logs enable row level security;

-- profiles: vetem vetja
drop policy if exists profiles_own_all on public.profiles;
create policy profiles_own_all on public.profiles for all to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

-- offices: anetaret e zyres; insert lejohet nga cfdo user i loguar (pastaj krijon membership-in e vet)
drop policy if exists offices_member_select on public.offices;
create policy offices_member_select on public.offices for select to authenticated using (public.is_office_member(id));
drop policy if exists offices_insert on public.offices;
create policy offices_insert on public.offices for insert to authenticated with check (auth.uid() is not null);
drop policy if exists offices_member_update on public.offices;
create policy offices_member_update on public.offices for update to authenticated using (public.is_office_member(id)) with check (public.is_office_member(id));
drop policy if exists offices_member_delete on public.offices;
create policy offices_member_delete on public.offices for delete to authenticated using (public.is_office_member(id));

-- office_members: vetja ose anetar i zyres (mundesohet bootstrap: user insert membership per vete)
drop policy if exists office_members_select on public.office_members;
create policy office_members_select on public.office_members for select to authenticated
  using (user_id = auth.uid() or public.is_office_member(office_id));
drop policy if exists office_members_insert on public.office_members;
create policy office_members_insert on public.office_members for insert to authenticated
  with check (user_id = auth.uid() or public.is_office_member(office_id));
drop policy if exists office_members_update on public.office_members;
create policy office_members_update on public.office_members for update to authenticated
  using (user_id = auth.uid() or public.is_office_member(office_id)) with check (user_id = auth.uid() or public.is_office_member(office_id));
drop policy if exists office_members_delete on public.office_members;
create policy office_members_delete on public.office_members for delete to authenticated using (public.is_office_member(office_id));

-- companies: personel i zyres ose user i portalit te asaj firme
drop policy if exists companies_access_all on public.companies;
create policy companies_access_all on public.companies for all to authenticated
  using (public.is_office_member(office_id) or public.is_company_user(id))
  with check (public.is_office_member(office_id) or public.is_company_user(id));

-- company_users
drop policy if exists company_users_select on public.company_users;
create policy company_users_select on public.company_users for select to authenticated
  using (user_id = auth.uid() or public.can_access_company(company_id));
drop policy if exists company_users_insert on public.company_users;
create policy company_users_insert on public.company_users for insert to authenticated
  with check (user_id = auth.uid() or public.can_access_company(company_id));
drop policy if exists company_users_update on public.company_users;
create policy company_users_update on public.company_users for update to authenticated
  using (user_id = auth.uid() or public.can_access_company(company_id)) with check (user_id = auth.uid() or public.can_access_company(company_id));
drop policy if exists company_users_delete on public.company_users;
create policy company_users_delete on public.company_users for delete to authenticated using (public.can_access_company(company_id));

-- tabela me company_id: qasje vetem te firma qe ke te drejte
do $$
declare t text;
begin
  foreach t in array array['contacts','invoices','purchases','employees','payroll_entries','bank_accounts','bank_transactions','items','stock_moves','journal_entries']
  loop
    execute format('drop policy if exists %I on public.%I', t || '_company_all', t);
    execute format('create policy %I on public.%I for all to authenticated using (public.can_access_company(company_id)) with check (public.can_access_company(company_id))', t || '_company_all', t);
  end loop;
end $$;

-- office_tasks / deadlines / messages / audit_logs: company, ose office, ose (per deadlines) global per anetare zyresh
drop policy if exists office_tasks_access_all on public.office_tasks;
create policy office_tasks_access_all on public.office_tasks for all to authenticated
  using ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)))
  with check ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)));

drop policy if exists deadlines_access_all on public.deadlines;
create policy deadlines_access_all on public.deadlines for all to authenticated
  using ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)) or (company_id is null and office_id is null and public.is_any_office_member()))
  with check ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)) or (company_id is null and office_id is null and public.is_any_office_member()));

drop policy if exists messages_access_all on public.messages;
create policy messages_access_all on public.messages for all to authenticated
  using ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)))
  with check ((company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)));

drop policy if exists audit_logs_select on public.audit_logs;
create policy audit_logs_select on public.audit_logs for select to authenticated
  using (actor_id = auth.uid() or (company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)));
drop policy if exists audit_logs_insert on public.audit_logs;
create policy audit_logs_insert on public.audit_logs for insert to authenticated
  with check (actor_id = auth.uid() or (company_id is not null and public.can_access_company(company_id)) or (office_id is not null and public.is_office_member(office_id)));

comment on table public.companies is 'Firmat kliente te zyres (100 firma). data_snapshot mban pasqyrimin e prototipit localStorage per sinkronizim.';
comment on table public.audit_logs is 'Audit trail: kush beri cfare, kur.';
