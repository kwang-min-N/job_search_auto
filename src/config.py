"""설정 로더.

원칙: 비밀값은 전부 환경변수(.env), 나머지는 config.yaml.
      config.yaml은 저장소에 커밋해도 안전해야 한다.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()  # .env → 환경변수. 이미 설정된 환경변수가 있으면 그쪽이 우선

ROOT = Path(__file__).resolve().parent.parent

# 환경변수 → config.yaml 경로 매핑 (API 소스에만 해당)
SECRET_MAP = {
    ("sources", "saramin_api", "access_key"): "SARAMIN_ACCESS_KEY",
    ("sources", "wanted_api", "api_key"): "WANTED_API_KEY",
    ("sources", "wanted_api", "client_id"): "WANTED_CLIENT_ID",
    ("sources", "work24", "auth_key"): "WORK24_AUTH_KEY",
}

CREDENTIAL_KEYS = ("access_key", "api_key", "auth_key")


def load(path: str | Path | None = None) -> dict:
    cfg_path = Path(path) if path else ROOT / "config.yaml"
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}

    for keys, env_name in SECRET_MAP.items():
        value = os.getenv(env_name)
        if not value:
            continue
        node = cfg
        for k in keys[:-1]:
            node = node.setdefault(k, {})
        node[keys[-1]] = value

    # API 소스는 키가 없으면 강제 비활성화 (조용한 빈 결과 방지).
    # 크롤링 소스는 키가 필요 없으므로 건드리지 않는다.
    for name, settings in (cfg.get("sources") or {}).items():
        if settings.get("enabled") and settings.get("type") == "api":
            if not any(settings.get(k) for k in CREDENTIAL_KEYS):
                settings["enabled"] = False

    # AI Studio(https://aistudio.google.com/apikey)에서 발급하는 무료 등급 키
    cfg["gemini_api_key"] = os.getenv("GEMINI_API_KEY", "")
    cfg["kakao_rest_api_key"] = os.getenv("KAKAO_REST_API_KEY", "")
    cfg["kakao_refresh_token"] = os.getenv("KAKAO_REFRESH_TOKEN", "")
    # service_role 키를 씁니다. RLS를 우회하므로 절대 커밋하거나 프론트에 넣지 마세요.
    cfg["supabase_url"] = os.getenv("SUPABASE_URL", "")
    cfg["supabase_key"] = os.getenv("SUPABASE_SERVICE_KEY", "")
    return cfg
