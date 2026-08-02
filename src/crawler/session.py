"""서버에 부담을 주지 않는 HTTP 세션.

설계 원칙 세 가지:

1. **느리게** — 사람이 브라우저로 넘기는 것보다 빨라야 할 이유가 없다.
   기본 7~10초 랜덤 지연. 고정 간격이 아니라 지터를 주는 이유는, 일정한 간격의
   요청이 오히려 봇 탐지에 더 잘 걸리고 서버 입장에서도 예측 가능한 부하 스파이크가
   되기 때문이다.

2. **적게** — 실행당 총 요청 수에 하드 상한을 둔다. 버그로 무한 루프가 돌아도
   서버를 때리지 않는다. 이게 없으면 언젠가 새벽에 사고가 난다.

3. **거절당하면 멈춘다** — 429/403이 반복되면 재시도하지 않고 그 소스를 포기한다.
   차단을 우회하려 들지 않는 것이 예의이자, 법적으로도 안전한 지점이다.
   (크롤링이 차단된 상태에서 우회한 행위에 정보통신망 침입죄가 인정된 판례가 있다)
"""

from __future__ import annotations

import logging
import random
import time
import urllib.robotparser as robotparser
from urllib.parse import urljoin, urlparse

import requests

log = logging.getLogger(__name__)


class BlockedError(RuntimeError):
    """차단 신호를 받았을 때. 잡아서 해당 소스만 건너뛴다."""


class PoliteSession:
    def __init__(
        self,
        base_url: str,
        *,
        min_delay: float = 7.0,
        max_delay: float = 10.0,
        max_requests: int = 60,
        respect_robots: bool = True,
        user_agent: str | None = None,
        timeout: float = 20.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_requests = max_requests
        self.timeout = timeout
        self.request_count = 0
        self._last_request_at = 0.0
        self._blocked = False

        # 정직한 UA. 브라우저인 척하는 것보다 정체를 밝히는 편이 낫다.
        # 차단당하면 그건 "오지 말라"는 뜻이므로 받아들인다.
        #
        # HTTP 헤더 값은 latin-1로만 인코딩된다 (http.client 제약).
        # 한글을 넣으면 요청 전에 UnicodeEncodeError로 죽으므로 ASCII로만 쓴다.
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": user_agent
                or "personal-job-alert-bot/1.0 (personal job search, low-rate)",
                "Accept-Language": "ko-KR,ko;q=0.9",
            }
        )

        self.robots: robotparser.RobotFileParser | None = None
        if respect_robots:
            self._load_robots()

    # --- robots.txt ---

    def _load_robots(self) -> None:
        url = urljoin(self.base_url, "/robots.txt")
        rp = robotparser.RobotFileParser()
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                rp.parse(resp.text.splitlines())
                self.robots = rp
                # Crawl-delay가 명시돼 있으면 그쪽이 우선이다. 사이트의 요청이니까.
                delay = rp.crawl_delay(self.session.headers["User-Agent"])
                if delay and float(delay) > self.min_delay:
                    log.info("[%s] robots.txt Crawl-delay=%ss 적용", self.host, delay)
                    self.min_delay = float(delay)
                    self.max_delay = max(self.max_delay, float(delay) * 1.5)
            else:
                log.info("[%s] robots.txt 없음 (%s)", self.host, resp.status_code)
        except requests.RequestException as exc:
            log.warning("[%s] robots.txt 조회 실패: %s", self.host, exc)

    def allowed(self, url: str) -> bool:
        if self.robots is None:
            return True
        return self.robots.can_fetch(self.session.headers["User-Agent"], url)

    @property
    def host(self) -> str:
        return urlparse(self.base_url).netloc

    # --- 요청 ---

    def _wait(self) -> None:
        """직전 요청으로부터 랜덤 간격이 지날 때까지 대기."""
        target = random.uniform(self.min_delay, self.max_delay)
        elapsed = time.monotonic() - self._last_request_at
        if elapsed < target:
            time.sleep(target - elapsed)

    def get(self, url: str, **kwargs) -> requests.Response:
        if self._blocked:
            raise BlockedError(f"{self.host}: 이미 차단 신호를 받아 중단된 세션")

        if self.request_count >= self.max_requests:
            raise BlockedError(
                f"{self.host}: 요청 상한 {self.max_requests}회 도달 → 중단"
            )

        if not self.allowed(url):
            log.warning("[%s] robots.txt가 금지한 경로 → 건너뜀: %s", self.host, url)
            raise BlockedError(f"robots.txt 금지 경로: {url}")

        self._wait()
        self.request_count += 1
        self._last_request_at = time.monotonic()

        resp = self.session.get(url, timeout=self.timeout, **kwargs)

        # 429/503: 서버가 "느리게 해달라"고 말하는 것. 한 번은 들어준다.
        if resp.status_code in (429, 503):
            wait = self._retry_after(resp, default=60)
            log.warning("[%s] %s 응답 → %.0f초 대기 후 1회 재시도", self.host,
                        resp.status_code, wait)
            time.sleep(wait)
            self._last_request_at = time.monotonic()
            self.request_count += 1
            resp = self.session.get(url, timeout=self.timeout, **kwargs)
            if resp.status_code in (429, 503):
                self._blocked = True
                raise BlockedError(
                    f"{self.host}: 속도 제한이 계속됨 → 오늘은 여기서 멈춥니다"
                )

        # 403: "오지 마라". 우회하지 않고 받아들인다.
        if resp.status_code == 403:
            self._blocked = True
            raise BlockedError(
                f"{self.host}: 403 접근 거부. 우회하지 않고 중단합니다.\n"
                "→ 이 사이트는 공식 API로 전환하거나 소스에서 제외하세요."
            )

        resp.raise_for_status()
        return resp

    @staticmethod
    def _retry_after(resp: requests.Response, default: float) -> float:
        try:
            return min(float(resp.headers.get("Retry-After", default)), 300)
        except ValueError:
            return default

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "PoliteSession":
        return self

    def __exit__(self, *exc) -> None:
        log.info("[%s] 총 %d회 요청", self.host, self.request_count)
        self.close()
