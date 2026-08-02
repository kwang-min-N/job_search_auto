"""수집기 공통 인터페이스.

새 채용 사이트를 붙이려면 Collector를 상속하고 fetch()만 구현하면 된다.
반환값은 항상 Job 리스트로 통일한다 (사이트별 응답 스키마는 여기서 흡수).
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any


@dataclass
class Job:
    """모든 소스가 공유하는 표준 공고 스키마."""

    source: str  # 'saramin' | 'wanted' | 'work24' ...
    source_job_id: str  # 소스 내부 공고 ID
    title: str
    company: str
    url: str
    location: str = ""
    experience: str = ""  # '신입', '경력 2~5년' 등
    employment_type: str = ""  # '정규직', '인턴' 등
    keywords: str = ""
    salary: str = ""
    image_url: str = ""  # 회사 로고 등. 카카오 리스트 템플릿이 항목마다 요구한다
    posted_at: str = ""  # ISO8601
    expires_at: str = ""  # ISO8601
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def job_id(self) -> str:
        """소스 간 충돌 없는 전역 ID. 중복 발송 방지의 핵심 키."""
        return f"{self.source}:{self.source_job_id}"

    @property
    def dedup_hash(self) -> str:
        """같은 공고가 여러 사이트에 올라온 경우를 잡기 위한 보조 키.

        회사명 + 제목을 정규화해서 해싱한다. 소스가 달라도 동일 공고면 같은 값.
        """
        norm = f"{self.company}|{self.title}".lower()
        norm = "".join(ch for ch in norm if ch.isalnum() or ch == "|")
        return hashlib.sha256(norm.encode()).hexdigest()[:16]

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d.pop("raw", None)
        d["job_id"] = self.job_id
        d["dedup_hash"] = self.dedup_hash
        return d


class Collector(ABC):
    """채용 소스 어댑터 기반 클래스."""

    name: str = "base"

    def __init__(self, settings: dict[str, Any]):
        self.settings = settings
        self.enabled: bool = settings.get("enabled", False)

    @abstractmethod
    def fetch(self, keywords: list[str]) -> list[Job]:
        """키워드로 공고를 조회해 Job 리스트로 반환."""
        raise NotImplementedError

    # --- 공통 유틸 ---

    @staticmethod
    def _ts_to_iso(ts: Any) -> str:
        """유닉스 타임스탬프(초) → ISO8601. 실패하면 빈 문자열."""
        try:
            return datetime.fromtimestamp(int(ts)).isoformat()
        except (TypeError, ValueError):
            return ""

    @staticmethod
    def _dig(obj: Any, *path: str, default: str = "") -> str:
        """중첩 dict에서 안전하게 값 꺼내기. 사람인 응답처럼 깊은 구조에 유용."""
        cur = obj
        for key in path:
            if not isinstance(cur, dict):
                return default
            cur = cur.get(key)
            if cur is None:
                return default
        return str(cur) if not isinstance(cur, (dict, list)) else default
