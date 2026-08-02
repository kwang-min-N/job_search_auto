"""설정으로 굴러가는 범용 크롤러.

사이트마다 파이썬 파일을 따로 만들지 않는 이유:
크롤러가 깨지는 원인의 99%는 로직이 아니라 **셀렉터**다. 셀렉터를 코드에 박아두면
사이트가 마크업을 바꿀 때마다 코드를 고쳐야 하지만, config.yaml에 두면
브라우저 개발자도구에서 새 셀렉터를 확인해 YAML 한 줄만 바꾸면 끝난다.

두 가지 모드:
  - html : 검색 결과 페이지를 파싱 (사람인, 링커리어 등 서버 렌더링)
  - json : 페이지가 내부적으로 호출하는 JSON 응답을 그대로 사용 (원티드 등 SPA)

JSON 모드가 가능하면 항상 그쪽이 낫다. 요청 수도 적고, 마크업 변경에 안 깨지고,
받는 데이터가 정확하다. 개발자도구 Network 탭 → Fetch/XHR 에서 목록을 그리는
요청을 찾으면 된다.
"""

from __future__ import annotations

import logging
import re
from typing import Any
from urllib.parse import parse_qs, quote, urljoin, urlparse

from ..crawler.session import PoliteSession
from .base import Job
from .crawl_base import CrawlCollector

log = logging.getLogger(__name__)


class GenericCrawler(CrawlCollector):
    """config.yaml의 selectors / field_map 만으로 동작하는 수집기."""

    def __init__(self, name: str, settings: dict[str, Any]):
        super().__init__(settings)
        self.name = name
        self.mode = settings.get("mode", "html")

    def crawl_keyword(self, sess: PoliteSession, keyword: str) -> list[Job]:
        # 설정이 덜 채워진 건 요청을 보내기 전에 알아야 한다.
        # 안 그러면 키워드마다 지연 시간을 다 기다린 뒤에야 같은 오류를 반복한다.
        if not self.settings.get("search_url"):
            raise ValueError(
                f"[{self.name}] config.yaml에 search_url이 비어 있습니다. "
                "enabled를 켜기 전에 먼저 채우세요."
            )
        pages = self.settings.get("pages", 1)
        page_size = self.settings.get("page_size", 20)
        jobs: list[Job] = []
        for page in range(1, pages + 1):
            # 사이트마다 페이지를 세는 방식이 다르다. 쪽수를 쓰는 곳({page})도 있고
            # 건너뛸 건수를 쓰는 곳({offset})도 있어서 둘 다 준다.
            url = self.settings["search_url"].format(
                keyword=quote(keyword),
                page=page,
                offset=(page - 1) * page_size,
                limit=page_size,
            )
            resp = sess.get(url)
            batch = (
                self._parse_json(resp.json(), keyword)
                if self.mode == "json"
                else self._parse_html(resp.text, keyword)
            )
            jobs.extend(batch)
            if not batch:
                break  # 빈 페이지면 더 넘기지 않는다 (불필요한 요청 절약)
        return jobs

    # --- HTML 모드 ---

    def _parse_html(self, html: str, keyword: str) -> list[Job]:
        sel = self.settings["selectors"]
        soup = self.soup(html)
        items = soup.select(sel["item"])
        jobs = []
        detail_tpl = self.settings.get("detail_url", "")
        for item in items:
            url = self.attr_of(item, sel["url"], "href")
            if url:
                url = urljoin(self.settings["base_url"], url)
            title = self.text_of(item, sel["title"])
            if not title:
                continue  # 광고·배너 행 스킵
            job_id = self._id_from_url(url)
            # 목록 URL에는 검색어·추적 파라미터가 잔뜩 붙어 200자를 넘기도 한다.
            # detail_url이 있으면 ID만으로 짧은 정규 URL을 만든다.
            # (사람인 239자 → 60자. 카카오 텍스트 템플릿이 200자 제한이라 중요하다.)
            if detail_tpl and job_id:
                url = detail_tpl.format(id=job_id)
            jobs.append(
                Job(
                    source=self.name,
                    source_job_id=job_id or title,
                    title=title,
                    company=self.text_of(item, sel.get("company", "")),
                    url=url,
                    location=self.text_of(item, sel.get("location", "")),
                    experience=self.text_of(item, sel.get("experience", "")),
                    employment_type=self.text_of(item, sel.get("employment_type", "")),
                    keywords=keyword,
                    image_url=self.attr_of(item, sel.get("image", ""), "src"),
                    expires_at=self.text_of(item, sel.get("deadline", "")),
                )
            )
        return jobs

    # --- JSON 모드 ---

    def _parse_json(self, payload: dict, keyword: str) -> list[Job]:
        fm = self.settings["field_map"]
        items = self._dig_path(payload, self.settings.get("items_path", "data")) or []
        jobs = []
        for item in items:
            job_id = str(self._dig_path(item, fm.get("id", "id")) or "")
            url_tpl = self.settings.get("detail_url", "")
            jobs.append(
                Job(
                    source=self.name,
                    source_job_id=job_id,
                    title=str(self._dig_path(item, fm.get("title", "")) or ""),
                    company=str(self._dig_path(item, fm.get("company", "")) or ""),
                    url=url_tpl.format(id=job_id) if url_tpl else "",
                    location=str(self._dig_path(item, fm.get("location", "")) or ""),
                    experience=str(self._dig_path(item, fm.get("experience", "")) or ""),
                    employment_type=str(
                        self._dig_path(item, fm.get("employment_type", "")) or ""
                    ),
                    keywords=keyword,
                    image_url=str(self._dig_path(item, fm.get("image", "")) or ""),
                    expires_at=str(self._dig_path(item, fm.get("deadline", "")) or ""),
                    raw=item,
                )
            )
        return [j for j in jobs if j.title]

    @staticmethod
    def _dig_path(obj: Any, path: str) -> Any:
        """'data.jobs.items' 같은 점 표기 경로를 따라간다."""
        if not path:
            return None
        cur = obj
        for part in path.split("."):
            if isinstance(cur, dict):
                cur = cur.get(part)
            else:
                return None
        return cur

    def _id_from_url(self, url: str) -> str:
        """URL에서 공고 ID를 뽑는다. 중복 판정의 기준이라 정확해야 한다.

        마지막 숫자를 쓰면 안 된다. 사람인 목록 URL은 끝에 search_uuid가 붙는데
        그 안의 숫자가 잡히고, 그 값은 한 페이지의 모든 공고가 동일하다.
        → 40건이 같은 ID가 되어 39건이 중복으로 버려지고,
          uuid는 요청마다 바뀌므로 다음 실행에서 같은 공고를 새 공고로 다시 보낸다.

        그래서 (1) 설정에 id_param이 있으면 그 쿼리 파라미터를 쓰고,
        (2) 없으면 가장 긴 숫자 덩어리를 쓴다. 보통 진짜 ID가 제일 길다.
        """
        if not url:
            return ""
        parsed = urlparse(url)

        param = self.settings.get("id_param")
        if param:
            found = parse_qs(parsed.query).get(param)
            if found and found[0]:
                return found[0]
            log.warning("[%s] id_param '%s'이 URL에 없습니다: %s", self.name, param, url[:90])

        # 쿼리스트링의 uuid 같은 잡음을 피하려 경로를 먼저 본다.
        for part in (parsed.path, parsed.query):
            nums = re.findall(r"\d{4,}", part)
            if nums:
                return max(nums, key=len)
        return ""
