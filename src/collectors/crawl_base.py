"""크롤링 기반 수집기의 공통 뼈대.

크롤러의 가장 위험한 실패는 에러가 아니라 **조용한 0건**이다.
사이트 마크업이 바뀌면 셀렉터가 아무것도 못 잡는데, 예외는 안 난다.
그러면 봇은 "오늘 새 공고 없음"을 매일 성실하게 보내고, 한 달 뒤에야
뭔가 이상하다는 걸 눈치챈다.

그래서 여기서는 요청은 성공했는데 파싱 결과가 0건이면 명시적으로 경고를 띄우고,
연속 실패가 누적되면 알림 본문에 상태를 실어 보낸다.
"""

from __future__ import annotations

import logging
from abc import abstractmethod
from typing import Any

from bs4 import BeautifulSoup

from ..crawler.session import BlockedError, PoliteSession
from .base import Collector, Job

log = logging.getLogger(__name__)


class CrawlCollector(Collector):
    """HTML 크롤링 수집기 베이스."""

    base_url: str = ""

    def __init__(self, settings: dict[str, Any]):
        super().__init__(settings)
        self.health: list[str] = []  # 이번 실행에서 생긴 이상 신호

    def _session(self) -> PoliteSession:
        return PoliteSession(
            self.settings.get("base_url", self.base_url),
            min_delay=self.settings.get("min_delay", 3.0),
            max_delay=self.settings.get("max_delay", 7.0),
            max_requests=self.settings.get("max_requests", 60),
            respect_robots=self.settings.get("respect_robots", True),
        )

    def fetch(self, keywords: list[str]) -> list[Job]:
        jobs: list[Job] = []
        # 검색어를 무시하는 사이트(링커리어 /list/recruit 등)에 키워드 수만큼
        # 요청하면 같은 결과를 4번 받는다. 서버에도 무례하고 얻는 것도 없다.
        if not self.settings.get("keyword_search", True):
            log.info("[%s] 검색어를 무시하는 소스 → 1회만 요청", self.name)
            keywords = keywords[:1]
        try:
            with self._session() as sess:
                for kw in keywords:
                    try:
                        found = self.crawl_keyword(sess, kw)
                    except BlockedError:
                        raise  # 차단은 세션 전체를 중단시킨다
                    except Exception as exc:  # 파싱 실패는 키워드 단위로 격리
                        log.error("[%s] '%s' 처리 실패: %s", self.name, kw, exc)
                        self.health.append(f"'{kw}' 파싱 오류")
                        continue

                    if not found:
                        log.warning(
                            "[%s] '%s' → 0건. 셀렉터가 깨졌을 수 있습니다. "
                            "scripts/inspect_page.py 로 확인하세요.",
                            self.name, kw,
                        )
                        self.health.append(f"'{kw}' 0건")
                    else:
                        log.info("[%s] '%s' → %d건", self.name, kw, len(found))
                    jobs.extend(found)

        except BlockedError as exc:
            log.error("[%s] 중단: %s", self.name, exc)
            self.health.append(str(exc).split("\n")[0])

        # 모든 키워드가 0건 = 거의 확실히 사이트 구조가 바뀐 것
        if keywords and not jobs:
            log.error(
                "[%s] 전체 0건 — 수집이 실패했을 가능성이 높습니다 "
                "(공고가 정말 없는 게 아니라)", self.name,
            )
        return jobs

    @abstractmethod
    def crawl_keyword(self, sess: PoliteSession, keyword: str) -> list[Job]:
        """키워드 1개에 대한 목록 페이지를 긁어 Job 리스트로 반환."""
        raise NotImplementedError

    # --- 파싱 유틸 ---

    @staticmethod
    def soup(html: str) -> BeautifulSoup:
        return BeautifulSoup(html, "lxml")

    @staticmethod
    def text_of(node, selector: str, default: str = "") -> str:
        """셀렉터로 찾아 텍스트만. 없으면 조용히 기본값 (호출부에서 0건 체크)."""
        if node is None or not selector:
            return default
        found = node.select_one(selector)
        return found.get_text(strip=True) if found else default

    @staticmethod
    def attr_of(node, selector: str, attr: str, default: str = "") -> str:
        if node is None or not selector:
            return default
        found = node.select_one(selector)
        return found.get(attr, default) if found else default
