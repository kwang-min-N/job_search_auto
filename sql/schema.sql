-- Supabase SQL Editor에 그대로 붙여넣고 한 번만 실행하세요.
-- (Dashboard → SQL Editor → New query → 붙여넣기 → Run)

create table if not exists jobs (
    job_id          text primary key,          -- 'source:id'. 중복 발송 방지의 핵심 키
    dedup_hash      text not null,             -- 회사+제목 해시. 사이트가 달라도 같은 공고면 같은 값
    source          text not null,
    source_job_id   text not null,
    title           text not null,
    company         text not null,
    url             text not null,
    location        text,
    experience      text,
    employment_type text,
    keywords        text,
    salary          text,
    image_url       text,                      -- 카카오 리스트 템플릿은 항목마다 이미지가 필수
    posted_at       text,
    expires_at      text,
    first_seen_at   timestamptz not null default now(),
    notified_at     timestamptz,               -- null이면 아직 안 보낸 공고
    score           integer,
    summary         text
);

create index if not exists idx_jobs_dedup    on jobs (dedup_hash);
create index if not exists idx_jobs_notified on jobs (notified_at);
create index if not exists idx_jobs_seen     on jobs (first_seen_at desc);

create table if not exists runs (
    run_at    timestamptz primary key default now(),
    collected integer,
    new_jobs  integer,
    notified  integer,
    error     text
);

-- RLS를 켜두면 anon 키로는 아무것도 못 읽습니다. 봇은 service_role 키를 쓰고,
-- service_role은 RLS를 우회하므로 별도 정책 없이 동작합니다.
-- 나중에 이 데이터를 웹에서 공개로 읽고 싶어지면 그때 select 정책을 추가하세요.
alter table jobs enable row level security;
alter table runs enable row level security;


-- ── 나중에 쓸 만한 조회들 ──────────────────────────────────────
-- 아직 안 보낸 공고
--   select * from jobs where notified_at is null order by score desc nulls last;
-- 주차별 수집량
--   select date_trunc('week', first_seen_at) as week, count(*)
--   from jobs group by 1 order by 1 desc;
-- 소스별 평균 점수
--   select source, count(*), round(avg(score)) from jobs
--   where score is not null group by source;
