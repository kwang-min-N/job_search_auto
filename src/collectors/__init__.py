"""수집기 레지스트리.

API 방식과 크롤링 방식이 같은 Job 스키마를 내놓으므로,
파이프라인 나머지(중복제거·선별·발송)는 어느 쪽인지 알 필요가 없다.
"""

from .base import Collector, Job
from .saramin import SaraminCollector
from .wanted import WantedCollector
from .work24 import Work24Collector
from .generic_crawler import GenericCrawler

# API 기반 수집기
API_REGISTRY: dict[str, type[Collector]] = {
    "saramin_api": SaraminCollector,
    "wanted_api": WantedCollector,
    "work24": Work24Collector,
}


def build_collectors(sources: dict) -> list[Collector]:
    """설정에서 enabled=true인 수집기만 인스턴스로 만든다.

    type: api  → API_REGISTRY에서 클래스를 찾는다
    type: crawl(기본) → GenericCrawler가 설정만으로 처리한다
    """
    collectors: list[Collector] = []
    for name, settings in (sources or {}).items():
        if not settings.get("enabled"):
            continue
        if settings.get("type") == "api":
            cls = API_REGISTRY.get(name)
            if cls is None:
                continue
            collectors.append(cls(settings))
        else:
            collectors.append(GenericCrawler(name, settings))
    return collectors


__all__ = ["Collector", "Job", "GenericCrawler", "build_collectors"]
