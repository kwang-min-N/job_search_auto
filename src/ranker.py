"""Gemini로 공고를 점수화하고 한 줄 요약을 만든다.

설계 원칙: 공고 1건당 1콜이 아니라 전체를 한 번에 넘긴다.
  - 50건이면 콜 50번 vs 1번. 비용/지연이 완전히 다르다.
  - 무료 등급은 분당 요청 수 제한이 빡빡해서, 콜을 줄이는 게 곧 안정성이다.
  - 게다가 한 번에 보면 모델이 "이 중에서 상대적으로 뭐가 나은지" 비교할 수 있다.

무료 등급(AI Studio 키)에서 주의할 점 두 가지:
  1. 분당/일일 요청 한도가 있다 → 배치 사이에 간격을 둔다
  2. 모델이 기본적으로 thinking에 출력 토큰을 쓴다 → 줄이지 않으면
     max_output_tokens를 다 써버리고 본문이 빈 채로 돌아올 수 있다

thinking을 끄는 방법이 세대별로 다르다:
  - Gemini 3.x : thinking_level="low"   (thinking_budget을 주면 400)
  - Gemini 2.x : thinking_budget=0      (thinking_level을 모른다)
모델을 바꿔도 안 죽도록, 첫 호출이 400이면 thinking 설정을 빼고 한 번 재시도한 뒤
그 결과를 기억한다.
"""

from __future__ import annotations

import json
import logging
import re
import time

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from .collectors import Job

log = logging.getLogger(__name__)

# 잠깐 기다리면 풀리는 오류들. 429=한도, 500/503=서버 과부하.
_RETRYABLE = (429, 500, 503)
_BACKOFF = (8.0, 20.0)

SYSTEM = """당신은 구직자의 채용공고 선별 비서입니다.
주어진 공고 목록을 구직자 프로필과 대조해 0~100점으로 평가하고, 한국어 요약을 씁니다.

평가 기준:
- 직무 적합도 (가장 중요): 프로필의 목표 직무와 실제로 맞는가
- 지원 자격: 구직자가 지원 가능한 경력 조건인가. 지원 불가하면 40점 이하
- 도메인/기업 적합도

주의:
- 제목에 키워드가 들어갔다고 무조건 높은 점수를 주지 마세요.
  '데이터 입력', '영업', 'AI 강사' 같은 무관한 공고는 20점 이하로 냉정하게 거르세요.
- 요약(summary)은 60자 이내 한 문장. 제목을 반복하지 말고 '왜 볼 만한지'를 쓰세요.
- reason은 점수 근거 20자 이내.
- job_id는 입력에 주어진 값을 그대로 복사하세요. URL은 출력하지 마세요.

입력된 모든 공고에 대해 빠짐없이 한 항목씩 출력하세요."""

# 응답을 JSON 배열로 강제한다. 코드펜스·군더더기 설명이 애초에 안 나온다.
RESPONSE_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "job_id": {"type": "STRING"},
            "score": {"type": "INTEGER"},
            "summary": {"type": "STRING"},
            "reason": {"type": "STRING"},
        },
        "required": ["job_id", "score", "summary", "reason"],
    },
}


def _clamp_score(value: object, default: int = 50) -> int:
    """모델이 '85점', 92.5, None 같은 걸 줘도 배치 전체를 죽이지 않는다.

    여기서 예외가 새면 _parse가 실패하고 그 배치 40건이 통째로
    '자동평가 실패' 50점으로 떨어진다. 건별로 흡수하는 편이 낫다.
    """
    try:
        num = int(float(re.sub(r"[^\d.\-]", "", str(value)) or default))
    except (TypeError, ValueError):
        return default
    return max(0, min(100, num))


class Ranker:
    def __init__(
        self,
        api_key: str,
        profile: str,
        model: str = "gemini-3.6-flash",
        request_interval: float = 4.0,
    ):
        self.client = genai.Client(api_key=api_key)
        self.profile = profile
        self.model = model
        # 무료 등급 분당 한도 회피용. 배치가 1개뿐이면 어차피 안 쓴다.
        self.request_interval = request_interval
        # 이 모델이 어떤 thinking 설정을 받아주는지. 첫 호출에서 확정된다.
        self._thinking_modes = ["level_low", "budget_zero", "default"]

    def rank(self, jobs: list[Job], batch_size: int = 40) -> dict[str, dict]:
        """{job_id: {score, summary, reason}} 반환. 배치 실패 시 중립 점수로 폴백."""
        results: dict[str, dict] = {}
        batches = [jobs[i : i + batch_size] for i in range(0, len(jobs), batch_size)]
        for idx, batch in enumerate(batches):
            if idx > 0:
                time.sleep(self.request_interval)
            try:
                results.update(self._rank_batch(batch))
            except (genai_errors.APIError, ValueError) as exc:
                log.error("선별 실패 (배치 %d): %s", idx, exc)
                # LLM이 죽어도 알림은 나가야 한다 → 중립 점수로 폴백
                for j in batch:
                    results[j.job_id] = {
                        "score": 50,
                        "summary": f"{j.company} · {j.experience or '경력무관'}",
                        "reason": "자동평가 실패",
                    }
        return results

    def _rank_batch(self, jobs: list[Job]) -> dict[str, dict]:
        listing = "\n".join(
            f"- job_id: {j.job_id}\n"
            f"  제목: {j.title}\n"
            f"  회사: {j.company}\n"
            f"  지역: {j.location} | 경력: {j.experience} | 고용형태: {j.employment_type}\n"
            f"  키워드: {j.keywords[:200]}"
            for j in jobs
        )
        contents = (
            f"# 구직자 프로필\n{self.profile}\n\n"
            f"# 오늘 수집된 공고 ({len(jobs)}건)\n{listing}"
        )
        resp = self._generate(contents)
        text = resp.text
        if not text:
            # 안전 필터에 걸리거나 토큰이 모자라면 text가 비어 온다.
            raise ValueError(f"빈 응답 (finish_reason 확인): {resp.candidates}")
        return self._parse(text)

    def _generate(self, contents: str):
        """모델이 받아주는 thinking 설정을 찾을 때까지 한 번씩 낮춰가며 시도한다.

        thinking을 켜두면 출력 토큰을 거기서 다 쓰고 본문이 비어 돌아온다.
        이 작업은 추론보다 대조·요약이라 꺼도 품질 손해가 거의 없다.
        """
        last_exc: Exception | None = None
        while self._thinking_modes:
            mode = self._thinking_modes[0]
            try:
                return self.client.models.generate_content(
                    model=self.model,
                    contents=contents,
                    config=self._config(mode),
                )
            except genai_errors.APIError as exc:
                # 400은 "이 모델이 그 설정을 모른다"는 뜻 → 다음 방식으로.
                if exc.code == 400 and len(self._thinking_modes) > 1:
                    log.info("thinking 설정 '%s' 거부됨 → 다음 방식으로 재시도", mode)
                    self._thinking_modes.pop(0)
                    last_exc = exc
                    continue
                # 503(과부하)·429(한도)는 일시적이다. 여기서 포기하면 그 배치 40건이
                # 통째로 50점 폴백이 되어 조용히 후보에서 빠진다.
                if exc.code in _RETRYABLE:
                    return self._retry(contents, mode, exc)
                raise
        raise last_exc  # 도달하지 않지만 타입상 명시

    def _retry(self, contents: str, mode: str, exc: Exception):
        """일시적 오류를 물러서며 재시도한다."""
        for attempt, wait in enumerate(_BACKOFF, start=1):
            log.warning(
                "%s → %.0f초 후 재시도 (%d/%d)", str(exc)[:60], wait, attempt, len(_BACKOFF)
            )
            time.sleep(wait)
            try:
                return self.client.models.generate_content(
                    model=self.model, contents=contents, config=self._config(mode)
                )
            except genai_errors.APIError as again:
                if again.code not in _RETRYABLE:
                    raise
                exc = again
        raise exc

    def _config(self, mode: str) -> types.GenerateContentConfig:
        thinking = {
            "level_low": types.ThinkingConfig(thinking_level="low"),  # Gemini 3.x
            "budget_zero": types.ThinkingConfig(thinking_budget=0),  # Gemini 2.x
        }.get(mode)
        return types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
            response_schema=RESPONSE_SCHEMA,
            max_output_tokens=16384,
            temperature=0.2,
            thinking_config=thinking,
        )

    @staticmethod
    def _parse(text: str) -> dict[str, dict]:
        """schema를 줘도 앞뒤에 뭔가 붙는 경우를 대비해 JSON 배열만 뽑아낸다."""
        cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE)
        match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if not match:
            raise ValueError(f"JSON 배열을 찾지 못함: {text[:200]}")
        items = json.loads(match.group())
        # URL은 모델에게 받지 않는다. Job 객체에 이미 정확한 값이 있고,
        # 모델이 지어낸 링크가 섞이면 잘못된 공고로 연결된다.
        return {
            it["job_id"]: {
                "score": _clamp_score(it.get("score")),
                "summary": str(it.get("summary", ""))[:80],
                "reason": str(it.get("reason", ""))[:40],
            }
            for it in items
            if it.get("job_id")
        }
