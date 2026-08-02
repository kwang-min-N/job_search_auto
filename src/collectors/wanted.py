"""원티드 OpenAPI 수집기.

신청: https://openapi.wanted.jobs/  (client 등록 → 인증키 신청, 접수 후 3영업일 이내 발급)
테스트용/실서비스용 키가 함께 발급되므로 .env에서 분리해 쓸 수 있다.

주의: 정확한 엔드포인트 경로와 응답 필드명은 발급 시 함께 받는 연동 가이드 기준이다.
      아래 field_map을 config.yaml에서 덮어쓰면 코드 수정 없이 맞출 수 있게 해뒀다.
"""

from __future__ import annotations

import logging
import time

import requests

from .base import Collector, Job

log = logging.getLogger(__name__)

# 가이드 문서를 받으면 config.yaml의 sources.wanted.base_url / path 로 교체
DEFAULT_BASE = "https://openapi.wanted.jobs"
DEFAULT_PATH = "/v1/jobs"

# 원티드 응답 필드 → 표준 Job 필드 매핑. 가이드와 다르면 config.yaml에서 덮어쓴다.
DEFAULT_FIELD_MAP = {
    "source_job_id": "id",
    "title": "position",
    "company": "company.name",
    "url": "url",
    "location": "address.location",
    "employment_type": "job_type",
    "posted_at": "created_at",
    "expires_at": "due_time",
}


class WantedCollector(Collector):
    name = "wanted"

    def fetch(self, keywords: list[str]) -> list[Job]:
        api_key = self.settings.get("api_key")
        if not api_key:
            log.warning("[wanted] api_key 없음 → 건너뜀")
            return []

        base = self.settings.get("base_url", DEFAULT_BASE).rstrip("/")
        path = self.settings.get("path", DEFAULT_PATH)
        field_map = {**DEFAULT_FIELD_MAP, **self.settings.get("field_map", {})}

        jobs: list[Job] = []
        for kw in keywords:
            try:
                resp = requests.get(
                    f"{base}{path}",
                    params={
                        "query": kw,
                        "limit": self.settings.get("count", 30),
                        "offset": 0,
                    },
                    headers={
                        "wanted-client-id": self.settings.get("client_id", ""),
                        "wanted-client-secret": api_key,
                        "Accept": "application/json",
                    },
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
                items = data.get("data") or data.get("jobs") or []
                log.info("[wanted] '%s' → %d건", kw, len(items))
                jobs.extend(self._parse(it, field_map) for it in items)
            except requests.RequestException as exc:
                log.error("[wanted] '%s' 조회 실패: %s", kw, exc)
            except (ValueError, KeyError) as exc:
                log.error("[wanted] 응답 파싱 실패 (field_map 확인 필요): %s", exc)
            time.sleep(0.3)
        return jobs

    def _parse(self, item: dict, field_map: dict[str, str]) -> Job:
        def pick(key: str) -> str:
            """'company.name' 같은 점 표기 경로를 따라간다."""
            cur = item
            for part in field_map.get(key, "").split("."):
                if not isinstance(cur, dict):
                    return ""
                cur = cur.get(part)
                if cur is None:
                    return ""
            return str(cur)

        job_id = pick("source_job_id")
        url = pick("url") or f"https://www.wanted.co.kr/wd/{job_id}"
        return Job(
            source=self.name,
            source_job_id=job_id,
            title=pick("title"),
            company=pick("company"),
            url=url,
            location=pick("location"),
            employment_type=pick("employment_type"),
            posted_at=pick("posted_at"),
            expires_at=pick("expires_at"),
            raw=item,
        )
