"""셀렉터 찾기·검증 도우미.

크롤러 설정에서 시간을 가장 많이 잡아먹는 게 셀렉터 맞추기다.
이 스크립트는 실제 페이지를 한 번만(정중하게) 받아서:
  - 지정한 셀렉터로 몇 건이 잡히는지
  - 각 필드가 실제로 어떤 값을 뽑아내는지
를 보여준다. config.yaml을 고치고 이걸 돌리는 걸 반복하면 된다.

사용:
    python scripts/inspect_page.py saramin "LLM 엔지니어"
    python scripts/inspect_page.py saramin "LLM 엔지니어" --dump   # HTML 저장
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config  # noqa: E402
from src.crawler.session import PoliteSession  # noqa: E402

try:
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit("pip install beautifulsoup4 lxml 먼저 실행하세요")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="config.yaml의 sources 키 (예: saramin)")
    ap.add_argument("keyword")
    ap.add_argument("--page", type=int, default=1)
    ap.add_argument("--dump", action="store_true", help="HTML을 파일로 저장")
    args = ap.parse_args()

    cfg = config.load()
    settings = (cfg.get("sources") or {}).get(args.source)
    if not settings:
        return _fail(f"config.yaml에 '{args.source}' 소스가 없습니다")

    url = settings["search_url"].format(keyword=quote(args.keyword), page=args.page)
    print(f"요청: {url}\n")

    with PoliteSession(
        settings["base_url"],
        min_delay=1.0,
        max_delay=2.0,
        max_requests=3,
        respect_robots=settings.get("respect_robots", True),
    ) as sess:
        if not sess.allowed(url):
            return _fail("robots.txt가 이 경로의 수집을 금지하고 있습니다")
        resp = sess.get(url)

    print(f"응답: {resp.status_code}, {len(resp.content):,} bytes\n")

    if args.dump:
        out = Path(f"debug_{args.source}.html")
        out.write_text(resp.text, encoding="utf-8")
        print(f"HTML 저장: {out}  (브라우저로 열어 개발자도구로 셀렉터 확인)\n")

    if settings.get("mode") == "json":
        import json

        print(json.dumps(resp.json(), ensure_ascii=False, indent=2)[:3000])
        return 0

    sel = settings.get("selectors", {})
    soup = BeautifulSoup(resp.text, "lxml")
    items = soup.select(sel.get("item", ""))

    print("=" * 60)
    print(f"item 셀렉터: {sel.get('item')}  →  {len(items)}건")
    print("=" * 60)

    if not items:
        print(
            "\n0건입니다. 원인은 보통 셋 중 하나입니다:\n"
            "  1) 셀렉터가 틀렸다 → --dump 로 HTML 저장 후 실제 클래스명 확인\n"
            "  2) 페이지가 JavaScript로 목록을 그린다 → mode를 json으로 바꾸고\n"
            "     개발자도구 Network → Fetch/XHR 에서 목록 요청을 찾으세요\n"
            "  3) 로그인/봇 차단 페이지가 왔다 → 저장된 HTML 앞부분을 확인하세요"
        )
        return 1

    for item in items[:3]:
        print()
        for field, css in sel.items():
            if field in ("item", "url"):
                continue
            found = item.select_one(css) if css else None
            value = found.get_text(strip=True)[:60] if found else "❌ 못 찾음"
            print(f"  {field:16s} {value}")
        link = item.select_one(sel.get("url", ""))
        print(f"  {'url':16s} {link.get('href') if link else '❌ 못 찾음'}")

    print(f"\n(전체 {len(items)}건 중 3건만 표시)")
    return 0


def _fail(msg: str) -> int:
    print(f"오류: {msg}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
