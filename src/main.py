"""파이프라인: 수집 → 중복제거 → 저장 → 선별/요약 → 카톡 발송.

로컬 테스트:
    python -m src.main --dry-run     # 카톡 안 보내고 콘솔에만 출력
    python -m src.main --no-llm      # Claude 호출 없이 수집만 확인
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from . import config
from .collectors import build_collectors
from .notifier import KakaoNotifier
from .ranker import Ranker
from .store import Store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
log = logging.getLogger("job-alert-bot")

KST = ZoneInfo("Asia/Seoul")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="카톡 발송 생략")
    parser.add_argument("--no-llm", action="store_true", help="Claude 선별 생략")
    args = parser.parse_args()

    cfg = config.load()
    keywords = cfg["keywords"]
    collectors = build_collectors(cfg.get("sources"))

    if not collectors:
        log.error("활성화된 수집기가 없습니다. API 키를 확인하세요.")
        return 1
    log.info("수집기: %s", [c.name for c in collectors])

    # 1) 수집 -----------------------------------------------------------
    collected = []
    health: list[str] = []
    for c in collectors:
        collected.extend(c.fetch(keywords))
        # 크롤러가 차단·파싱 실패를 겪었으면 조용히 넘어가지 않는다
        for note in getattr(c, "health", []):
            health.append(f"{c.name}: {note}")
    log.info("총 %d건 수집", len(collected))
    if health:
        log.warning("수집 이상 신호 %d건: %s", len(health), health)

    with Store(cfg["supabase_url"], cfg["supabase_key"]) as store:
        # 2) 신규만 추리기 -----------------------------------------------
        new_jobs = store.filter_new(collected)
        log.info("신규 %d건 (중복 %d건 제외)", len(new_jobs), len(collected) - len(new_jobs))
        store.save(new_jobs)

        if not new_jobs:
            if not args.dry_run:
                n = _notifier(cfg)
                n.send_digest(_label(), [], 0)
                _warn_if_unhealthy(n, health, len(collected))
            store.log_run(len(collected), 0, 0, error="; ".join(health))
            return 0

        # 3) 선별·요약 ---------------------------------------------------
        if args.no_llm:
            meta = {
                j.job_id: {"score": 50, "summary": j.company, "reason": "-"}
                for j in new_jobs
            }
        else:
            ranker = Ranker(
                api_key=cfg["gemini_api_key"],
                profile=cfg["profile"],
                model=cfg.get("model", "gemini-3.6-flash"),
            )
            meta = ranker.rank(new_jobs)

        threshold = cfg.get("min_score", 60)
        top_n = cfg.get("max_notify", 5)
        ranked = sorted(
            ((j, meta.get(j.job_id, {"score": 0, "summary": "", "reason": ""}))
             for j in new_jobs),
            key=lambda pair: pair[1]["score"],
            reverse=True,
        )
        selected = [p for p in ranked if p[1]["score"] >= threshold][:top_n]
        log.info("%d점 이상 %d건 → 상위 %d건 발송", threshold, 
                 sum(1 for p in ranked if p[1]["score"] >= threshold), len(selected))

        # 4) 발송 --------------------------------------------------------
        if args.dry_run:
            for job, m in selected:
                print(f"[{m['score']:3d}] {job.company} | {job.title}")
                print(f"      {m['summary']}  ({m['reason']})")
                print(f"      {job.url}\n")
            return 0

        notifier = _notifier(cfg)
        sent = notifier.send_digest(_label(), selected, len(new_jobs))
        _warn_if_unhealthy(notifier, health, len(collected))
        for job, m in selected:
            store.mark_notified(job.job_id, m["score"], m["summary"])

        store.log_run(len(collected), len(new_jobs), sent, error="; ".join(health))
        log.info("완료: %d건 발송", sent)
    return 0


def _notifier(cfg: dict) -> KakaoNotifier:
    return KakaoNotifier(
        rest_api_key=cfg["kakao_rest_api_key"],
        refresh_token=cfg["kakao_refresh_token"],
        refresh_token_out="new_refresh_token.txt",
    )


def _warn_if_unhealthy(notifier, health: list[str], collected: int) -> None:
    """수집 자체가 실패한 날은 '공고 없음'과 구분해서 알려준다.

    이게 없으면 셀렉터가 깨진 걸 몇 주 뒤에 알게 된다.
    """
    if not health:
        return
    body = "⚠️ 수집기 점검 필요\n" + "\n".join(health[:3])
    if collected == 0:
        body += "\n\n수집 0건 — 셀렉터 확인:\ninspect_page.py"
    notifier.send_text(body)


def _label() -> str:
    """주 1회 실행 기준. 지난 7일을 한 구간으로 표기한다."""
    today = datetime.now(KST)
    start = today - timedelta(days=6)
    return f"{start.month}월 {start.day}일~{today.month}월 {today.day}일"


if __name__ == "__main__":
    sys.exit(main())
