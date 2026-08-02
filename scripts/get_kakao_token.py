"""카카오 refresh token 최초 발급 (1회만 로컬에서 실행).

사전 준비 (developers.kakao.com):
  1. 내 애플리케이션 → 애플리케이션 추가
  2. 앱 키 → REST API 키 복사
  3. 카카오 로그인 → 활성화 ON
  4. 카카오 로그인 → Redirect URI 등록: https://localhost:3000
  5. 카카오 로그인 → 동의항목 → '카카오톡 메시지 전송(talk_message)' 사용 설정 ON
     ※ '나에게 보내기'는 별도 권한 심사가 필요 없습니다. 친구에게 보낼 때만 심사 대상.

실행:
    python scripts/get_kakao_token.py
"""

import sys
import urllib.parse

import requests

REDIRECT_URI = "https://localhost:3000"


def main() -> int:
    rest_key = input("REST API 키: ").strip()
    if not rest_key:
        print("키가 비어 있습니다.")
        return 1

    auth_url = "https://kauth.kakao.com/oauth/authorize?" + urllib.parse.urlencode(
        {
            "client_id": rest_key,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": "talk_message",
            # 이미 로그인돼 있으면 동의 화면이 통째로 건너뛰어져 talk_message에
            # 동의하지 않은 토큰이 발급된다. 그러면 발송 때 403 insufficient scopes가
            # 뜨는데, 토큰 발급 자체는 성공해서 원인을 찾기 어렵다. 매번 다시 묻게 한다.
            "prompt": "login",
        }
    )

    print("\n① 아래 주소를 브라우저에 붙여넣고 동의하세요:\n")
    print(auth_url)
    print(
        "\n   ⚠️ '카카오톡 메시지 전송' 항목을 반드시 체크하세요.\n"
        "      이걸 빠뜨리면 토큰은 발급되지만 메시지를 못 보냅니다.\n"
        "\n② 동의하면 localhost로 리다이렉트되며 페이지가 안 열립니다(정상).\n"
        "   주소창의 ?code=XXXX 부분에서 XXXX만 복사하세요.\n"
    )

    code = input("code: ").strip()
    resp = requests.post(
        "https://kauth.kakao.com/oauth/token",
        data={
            "grant_type": "authorization_code",
            "client_id": rest_key,
            "redirect_uri": REDIRECT_URI,
            "code": code,
        },
        timeout=10,
    )
    if resp.status_code != 200:
        print(f"\n발급 실패 ({resp.status_code}): {resp.text}")
        print("→ code는 1회용이라 재사용할 수 없습니다. ①부터 다시 진행하세요.")
        return 1

    tokens = resp.json()

    # 발급됐다고 끝이 아니다. talk_message에 동의하지 않은 토큰도 정상 발급된다.
    # 그 사실은 나중에 발송 403으로만 드러나므로, 여기서 확인하고 막는다.
    scopes = requests.get(
        "https://kapi.kakao.com/v2/user/scopes",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        timeout=10,
    ).json().get("scopes", [])
    agreed = any(s.get("id") == "talk_message" and s.get("agreed") for s in scopes)
    if not agreed:
        print("\n❌ talk_message 권한에 동의하지 않았습니다. 이 토큰으로는 발송이 안 됩니다.")
        print("   ①의 동의 화면에서 '카카오톡 메시지 전송'을 체크하고 다시 실행하세요.")
        print("   동의 화면에 그 항목이 아예 없다면 developers.kakao.com →")
        print("   카카오 로그인 → 동의항목 → '카카오톡 메시지 전송'을 사용 설정하세요.")
        return 1
    print("\n✅ talk_message 권한 확인됨")

    print("\n" + "=" * 60)
    print("발급 성공. 아래 두 값을 .env에 넣으세요.")
    print("=" * 60)
    print(f"KAKAO_REST_API_KEY  = {rest_key}")
    print(f"KAKAO_REFRESH_TOKEN = {tokens['refresh_token']}")
    print("=" * 60)
    print(
        f"\n(access token은 {tokens.get('expires_in', 0) // 3600}시간짜리라 저장할 필요 없습니다.\n"
        " 봇이 매 실행마다 refresh token으로 새로 받습니다.)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
