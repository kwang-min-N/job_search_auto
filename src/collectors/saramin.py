"""사람인 채용 공고 API 수집기.

신청: https://oapi.saramin.co.kr/  (승인 후 access-key 발급)
제한: 1일 500회 호출. 키워드 3~5개면 충분히 여유 있다.
문서: https://oapi.saramin.co.kr/guide/job-search
"""

from __future__ import annotations

import logging
import time

import requests

from .base import Collector, Job

log = logging.getLogger(__name__)

ENDPOINT = "https://oapi.saramin.co.kr/job-search"


class SaraminCollector(Collector):
    name = "saramin"

    def fetch(self, keywords: list[str]) -> list[Job]:
        access_key = self.settings.get("access_key")
        if not access_key:
            log.warning("[saramin] access_key 없음 → 건너뜀")
            return []

        jobs: list[Job] = []
        for kw in keywords:
            try:
                jobs.extend(self._search(access_key, kw))
            except requests.RequestException as exc:
                # 한 키워드가 실패해도 나머지는 계속 수집한다.
                log.error("[saramin] '%s' 조회 실패: %s", kw, exc)
            time.sleep(0.3)  # 호출 간 최소 간격
        return jobs

    def _search(self, access_key: str, keyword: str) -> list[Job]:
        params = {
            "access-key": access_key,
            "keywords": keyword,
            "count": self.settings.get("count", 50),
            "start": 0,
            "sort": "pd",  # 최신 등록순
            "fields": "posting-date,expiration-date,keyword-code",
        }
        # 경력 필터: 1=신입, 2=경력, 3=신입/경력, 4=경력무관
        if exp := self.settings.get("experience_level"):
            params["exp_cd"] = exp
        # 지역 코드 (예: 101=서울, 106=부산). 미지정 시 전국
        if loc := self.settings.get("location_code"):
            params["loc_cd"] = loc

        resp = requests.get(
            ENDPOINT,
            params=params,
            headers={"Accept": "application/json"},
            timeout=15,
        )
        resp.raise_for_status()
        payload = resp.json().get("jobs", {})
        raw_jobs = payload.get("job", []) or []
        if isinstance(raw_jobs, dict):  # 결과 1건이면 dict로 오는 경우 방어
            raw_jobs = [raw_jobs]

        log.info("[saramin] '%s' → %d건", keyword, len(raw_jobs))
        return [self._parse(item) for item in raw_jobs if item.get("active") == 1]

    def _parse(self, item: dict) -> Job:
        pos = item.get("position", {})
        return Job(
            source=self.name,
            source_job_id=str(item.get("id", "")),
            title=self._dig(pos, "title"),
            company=self._dig(item, "company", "detail", "name"),
            url=item.get("url", ""),
            location=self._dig(pos, "location", "name"),
            experience=self._dig(pos, "experience-level", "name"),
            employment_type=self._dig(pos, "job-type", "name"),
            keywords=item.get("keyword", ""),
            salary=self._dig(item, "salary", "name"),
            posted_at=self._ts_to_iso(item.get("posting-timestamp")),
            expires_at=self._ts_to_iso(item.get("expiration-timestamp")),
            raw=item,
        )
