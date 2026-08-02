"""카카오톡 '나에게 보내기' 발송.

이 봇이 두 달 뒤 조용히 멈추는 이유는 거의 항상 둘 중 하나다:
  1) access token 만료 (6시간)  → 매 실행마다 refresh로 새로 받으면 해결
  2) refresh token 만료 (2개월) → 카카오는 남은 유효기간이 1개월 미만일 때만
     갱신된 refresh token을 함께 내려준다. 그 값을 받으면 반드시 어딘가에
     '다시 저장'해야 한다. → refresh_token_out 파일에 써둔다.

── 왜 건당 1통인가 ────────────────────────────────────────────
리스트 템플릿(3건 묶음)을 먼저 만들어 실제로 발송까지 성공시켰지만, 묶인 항목은
눌러도 공고로 이동하는 느낌이 약했다. 알림의 목적은 '읽는 것'이 아니라 '누르는 것'이라
건당 1통 + 본문에 링크 노출로 되돌렸다.

한 통은 세 줄이다:
    [95점] (주)아이메디신
    AI 기반 의료 데이터 분석 연구원 (석사 이상)
    https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=54519931

⚠️ 링크가 열리려면 카카오 개발자 콘솔의 [앱] > [제품 링크 관리]에 도메인이
   등록돼 있어야 한다. 등록 안 된 도메인은 메시지에서 아예 동작하지 않는다.
   saramin.co.kr / wanted.co.kr / linkareer.com 을 등록할 것.

⚠️ 텍스트 템플릿은 200자 제한이다. 사람인 목록 URL은 그것만으로 239자라
   collectors 쪽에서 detail_url로 짧은 정규 URL을 만들어 넘긴다.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import requests

log = logging.getLogger(__name__)

TOKEN_URL = "https://kauth.kakao.com/oauth/token"
SEND_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/send"
TEXT_LIMIT = 200  # 카카오 기본 text 템플릿 제한
_MIN_TITLE = 20  # 제목에 최소 이만큼은 남아야 URL을 본문에 넣는다


class KakaoNotifier:
    def __init__(
        self,
        rest_api_key: str,
        refresh_token: str,
        refresh_token_out: str | Path | None = None,
    ):
        self.rest_api_key = rest_api_key
        self.refresh_token = refresh_token
        self.refresh_token_out = Path(refresh_token_out) if refresh_token_out else None
        self.access_token: str | None = None

    # --- 토큰 ---

    def authenticate(self) -> None:
        resp = requests.post(
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "client_id": self.rest_api_key,
                "refresh_token": self.refresh_token,
            },
            timeout=10,
        )
        if resp.status_code != 200:
            raise RuntimeError(
                f"카카오 토큰 갱신 실패 ({resp.status_code}): {resp.text}\n"
                "→ refresh token이 만료됐을 수 있습니다. "
                "scripts/get_kakao_token.py 로 재발급하세요."
            )
        data = resp.json()
        self.access_token = data["access_token"]

        # 유효기간이 1개월 미만 남았을 때만 새 refresh token이 함께 온다.
        new_rt = data.get("refresh_token")
        if new_rt and new_rt != self.refresh_token:
            log.warning("새 refresh token 발급됨 → .env 갱신 필요")
            self.refresh_token = new_rt
            if self.refresh_token_out:
                self.refresh_token_out.write_text(new_rt, encoding="utf-8")

    # --- 발송 ---

    def _send(self, template: dict) -> bool:
        if not self.access_token:
            self.authenticate()

        def post() -> requests.Response:
            return requests.post(
                SEND_URL,
                headers={"Authorization": f"Bearer {self.access_token}"},
                data={"template_object": json.dumps(template, ensure_ascii=False)},
                timeout=10,
            )

        resp = post()
        if resp.status_code == 401:  # 토큰이 중간에 죽은 경우 1회 재시도
            self.authenticate()
            resp = post()

        ok = resp.status_code == 200 and resp.json().get("result_code") == 0
        if not ok:
            log.error("발송 실패 (%s): %s", resp.status_code, resp.text[:300])
            # 토큰은 멀쩡한데 권한만 없는 경우가 제일 헷갈린다. 원인을 짚어준다.
            if '"code":-402' in resp.text or "insufficient scopes" in resp.text:
                log.error(
                    "→ 토큰에 talk_message 권한이 없습니다. 발급 때 '카카오톡 메시지 전송'에 "
                    "동의하지 않은 토큰입니다. scripts/get_kakao_token.py 로 재발급하세요."
                )
        return ok

    def send_text(self, text: str, link_url: str = "", button_title: str = "") -> bool:
        template: dict = {
            "object_type": "text",
            "text": self._truncate(text),
            "link": {"web_url": link_url, "mobile_web_url": link_url}
            if link_url
            else {},
        }
        if link_url and button_title:
            template["button_title"] = button_title[:14]
        return self._send(template)

    @classmethod
    def _job_text(cls, job, meta) -> str:
        """공고 한 건을 세 줄로. 200자를 넘지 않게 제목을 줄인다.

        링크는 본문에 그대로 노출한다. 버튼만 있으면 누를 수 있다는 걸 놓치기 쉽다.
        """
        head = f"[{meta['score']}점] {job.company}"[:40]
        url = job.url or ""

        # URL이 너무 길면 본문에서 뺀다. 억지로 넣으면 200자에서 잘리면서
        # 링크가 깨진 문자열이 되어 오히려 못 쓰게 된다. 버튼으로는 여전히 열린다.
        room = TEXT_LIMIT - len(head) - len(url) - 2
        if room < _MIN_TITLE:
            room = TEXT_LIMIT - len(head) - 1
            url = ""

        title = job.title if len(job.title) <= room else job.title[: max(0, room - 1)] + "…"
        return f"{head}\n{title}\n{url}" if url else f"{head}\n{title}"

    @staticmethod
    def _experience(value: str) -> str:
        """소스마다 경력 표기가 다르다. 숫자로 오면(원티드 annual_from) 말로 바꾼다."""
        v = (value or "").strip()
        if not v.isdigit():
            return v  # '신입', '경력무관' 등 이미 사람이 읽는 표기
        years = int(v)
        return "신입 가능" if years == 0 else f"{years}년+"

    @staticmethod
    def _truncate(text: str, limit: int = TEXT_LIMIT) -> str:
        return text if len(text) <= limit else text[: limit - 1] + "…"

    # --- 다이제스트 조립 ---

    def send_digest(self, date_label: str, ranked_jobs: list[tuple], total_new: int) -> int:
        """ranked_jobs: [(Job, {'score','summary','reason'}), ...] 점수 내림차순.

        반환: 실제로 발송에 성공한 공고 수.
        """
        if not ranked_jobs:
            self.send_text(f"📭 {date_label}\n조건에 맞는 새 공고가 없습니다.")
            return 0

        header = (
            f"🔔 {date_label} 채용 브리핑\n"
            f"신규 {total_new}건 중 추천 {len(ranked_jobs)}건\n"
            f"{self._headline(ranked_jobs)}"
        )
        self.send_text(header)
        time.sleep(0.5)

        sent = 0
        for job, meta in ranked_jobs:
            if self.send_text(self._job_text(job, meta), job.url, "공고 보기"):
                sent += 1
            time.sleep(0.5)  # 연속 발송 시 간격
        return sent

    @staticmethod
    def _headline(ranked_jobs: list[tuple]) -> str:
        """첫 통 상단 한 줄 요약. 최고점과 신입 지원 가능 건수를 알려준다."""
        top_score = ranked_jobs[0][1]["score"]
        rookie = sum(
            1
            for job, _ in ranked_jobs
            if not job.experience or job.experience.strip() in ("0", "신입", "경력무관")
        )
        line = f"최고 {top_score}점"
        if rookie:
            line += f" · 신입 지원 가능 {rookie}건"
        return line
