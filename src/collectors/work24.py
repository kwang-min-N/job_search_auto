"""워크넷(고용24) 구인정보 오픈 API 수집기.

신청: https://www.data.go.kr → '워크넷 채용정보' 검색, 또는 https://openapi.work.go.kr
특징: 자동 승인이라 신청 즉시 사용 가능. 일 1,000회로 한도도 가장 넉넉하다.
      사람인/원티드 승인을 기다리는 동안 파이프라인을 돌려볼 수 있는 소스.
응답: XML (UTF-8)
"""

from __future__ import annotations

import logging
import time
import xml.etree.ElementTree as ET

import requests

from .base import Collector, Job

log = logging.getLogger(__name__)

ENDPOINT = "https://openapi.work.go.kr/opi/opi/opiService/wantedApi.do"


class Work24Collector(Collector):
    name = "work24"

    def fetch(self, keywords: list[str]) -> list[Job]:
        auth_key = self.settings.get("auth_key")
        if not auth_key:
            log.warning("[work24] auth_key 없음 → 건너뜀")
            return []

        jobs: list[Job] = []
        for kw in keywords:
            try:
                resp = requests.get(
                    ENDPOINT,
                    params={
                        "authKey": auth_key,
                        "callTp": "L",  # L=목록
                        "returnType": "XML",
                        "startPage": 1,
                        "display": self.settings.get("count", 50),
                        "keyword": kw,
                        "sortOrderBy": "DESC",
                        "sortField": "DEADLINE",
                    },
                    timeout=15,
                )
                resp.raise_for_status()
                items = ET.fromstring(resp.content).findall(".//wanted")
                log.info("[work24] '%s' → %d건", kw, len(items))
                jobs.extend(self._parse(el) for el in items)
            except (requests.RequestException, ET.ParseError) as exc:
                log.error("[work24] '%s' 조회 실패: %s", kw, exc)
            time.sleep(0.3)
        return jobs

    def _parse(self, el: ET.Element) -> Job:
        def text(tag: str) -> str:
            node = el.find(tag)
            return (node.text or "").strip() if node is not None else ""

        return Job(
            source=self.name,
            source_job_id=text("wantedAuthNo"),
            title=text("title"),
            company=text("company"),
            url=text("wantedInfoUrl"),
            location=text("region"),
            experience=text("career"),
            employment_type=text("empTpNm") or text("holidayTpNm"),
            salary=text("sal"),
            posted_at=text("regDt"),
            expires_at=text("closeDt"),
        )
