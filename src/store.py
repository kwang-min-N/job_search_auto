"""Supabase(Postgres) 저장소.

이 봇에서 가장 중요한 파일이다. 여기가 없으면 매주 같은 공고를 다시 받는다.

두 단계로 중복을 막는다:
  1) job_id (source:id)  — 같은 사이트의 같은 공고
  2) dedup_hash (회사+제목) — 사람인에도 원티드에도 올라온 같은 공고

SQLite 대신 Supabase를 쓰는 이유: 로컬 파일이 아니라 원격 DB라 어느 기기에서
돌려도 중복 판정 결과가 같다. 대신 네트워크가 안 되면 실행 자체가 불가능하다.

스키마는 sql/schema.sql 을 Supabase SQL Editor에서 한 번 실행해 만든다.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Iterable, Sequence
from urllib.parse import urlparse

from supabase import Client, create_client

from .collectors import Job

log = logging.getLogger(__name__)

# URL 길이 제한이 있어서 in_() 조회는 잘라서 보낸다.
_QUERY_CHUNK = 200


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _chunks(seq: Sequence, size: int):
    for i in range(0, len(seq), size):
        yield seq[i : i + size]


def _base_url(url: str) -> str:
    """대시보드에서 'Project URL' 대신 REST 엔드포인트를 복사해 오는 실수가 잦다.

    'https://xxx.supabase.co/rest/v1'을 그대로 주면 클라이언트가 뒤에 또 '/rest/v1'을
    붙여 PGRST125(Invalid path)로 죽는다. 경로를 잘라내 그 경우를 흡수한다.
    """
    parsed = urlparse(url.strip().rstrip("/"))
    if parsed.path:
        log.warning(
            "SUPABASE_URL에 경로(%s)가 붙어 있어 잘라냅니다. "
            "대시보드의 'Project URL'만 넣으면 됩니다.",
            parsed.path,
        )
    return f"{parsed.scheme}://{parsed.netloc}"


class Store:
    def __init__(self, url: str, key: str):
        if not url or not key:
            raise RuntimeError(
                "SUPABASE_URL / SUPABASE_SERVICE_KEY가 비어 있습니다. "
                ".env를 확인하세요 (.env.example 참고)."
            )
        self.client: Client = create_client(_base_url(url), key)

    def close(self) -> None:
        # supabase-py는 명시적 종료가 필요 없다. 인터페이스만 맞춰둔다.
        pass

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # --- 신규 공고 판별 ---

    def filter_new(self, jobs: Iterable[Job]) -> list[Job]:
        """이미 저장된 적 없는 공고만 골라낸다 (같은 배치 안의 중복도 제거).

        전체 테이블을 끌어오지 않고, 이번에 수집한 것들만 물어본다.
        공고가 쌓일수록 전체 조회는 느려지지만 이 방식은 그대로다.
        """
        jobs = list(jobs)
        if not jobs:
            return []

        ids = sorted({j.job_id for j in jobs})
        hashes = sorted({j.dedup_hash for j in jobs})

        seen_ids: set[str] = set()
        for part in _chunks(ids, _QUERY_CHUNK):
            res = self.client.table("jobs").select("job_id").in_("job_id", part).execute()
            seen_ids.update(r["job_id"] for r in res.data)

        seen_hashes: set[str] = set()
        for part in _chunks(hashes, _QUERY_CHUNK):
            res = (
                self.client.table("jobs")
                .select("dedup_hash")
                .in_("dedup_hash", part)
                .execute()
            )
            seen_hashes.update(r["dedup_hash"] for r in res.data)

        new: list[Job] = []
        for job in jobs:
            if job.job_id in seen_ids or job.dedup_hash in seen_hashes:
                continue
            seen_ids.add(job.job_id)
            seen_hashes.add(job.dedup_hash)
            new.append(job)
        return new

    def save(self, jobs: Iterable[Job]) -> int:
        """신규 공고를 저장. notified_at은 아직 null (발송 성공 후 채운다)."""
        rows = [{**j.to_dict(), "first_seen_at": _now()} for j in jobs]
        if not rows:
            return 0
        saved = 0
        for part in _chunks(rows, _QUERY_CHUNK):
            res = (
                self.client.table("jobs")
                .upsert(part, on_conflict="job_id", ignore_duplicates=True)
                .execute()
            )
            saved += len(res.data)
        return saved

    def mark_notified(self, job_id: str, score: int, summary: str) -> None:
        self.client.table("jobs").update(
            {"notified_at": _now(), "score": score, "summary": summary}
        ).eq("job_id", job_id).execute()

    def log_run(self, collected: int, new_jobs: int, notified: int, error: str = "") -> None:
        self.client.table("runs").insert(
            {
                "run_at": _now(),
                "collected": collected,
                "new_jobs": new_jobs,
                "notified": notified,
                "error": error or None,
            }
        ).execute()

    # --- 분석용 (포트폴리오에서 이 부분이 은근히 쓸모 있다) ---

    def pending(self, limit: int = 200) -> list[dict]:
        """아직 발송하지 않은 공고. 발송 직전에 죽었을 때 확인용."""
        res = (
            self.client.table("jobs")
            .select("*")
            .is_("notified_at", "null")
            .order("first_seen_at", desc=True)
            .limit(limit)
            .execute()
        )
        return res.data

    def stats(self) -> dict:
        """누적 통계. 나중에 '내가 본 공고 시장'을 SQL로 분석할 수 있다."""
        total = (
            self.client.table("jobs").select("job_id", count="exact").limit(1).execute()
        )
        notified = (
            self.client.table("jobs")
            .select("job_id", count="exact")
            .not_.is_("notified_at", "null")
            .limit(1)
            .execute()
        )
        return {"total": total.count, "notified": notified.count}
