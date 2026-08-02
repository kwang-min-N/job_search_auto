╭─── Claude Code v2.1.220 ─────────────────────────────────────────────────────╮
│                                                    │ Tips for getting        │
│                 Welcome back andi!                 │ started                 │
│                                                    │ Run /init to create a … │
│                       ▐▛███▜▌                      │ ─────────────────────── │
│                      ▝▜█████▛▘                     │ What's new              │
│                        ▘▘ ▝▝                       │ Bug fixes and reliabil… │
│    Opus 5 · Claude Max · nkm199958@gmail.com's     │ Added Claude Opus 5 (`… │
│    Organization                                    │ Added `sandbox.network… │
│    ~/Desktop/ME/03_project/10_career_information   │ /release-notes for more │
╰──────────────────────────────────────────────────────────────────────────────╯

   Tackle your toughest work with Opus 5. Switch anytime with /model.

❯ 지금 프로젝트 체크해봐                                                        

⏺ I check project.

  Read 12 files, listed 1 directory, ran 1 shell command (ctrl+o to expand)

✻ Sautéed for 2m 43s

❯ 체크했어?                                                                     

⏺ 체크 끝. 코드 전부 읽었다. 지금 상태로는 안 돌아간다. 치명적 버그 4개.

  🔴 즉시 죽는 것

  1. 임포트 자체가 실패 — 파일 3개 없음
  src/collectors/__init__.py:8-10이 saramin.py, wanted.py, work24.py 임포트.
  디렉토리에 없음.
  src/collectors/  →  __init__.py, base.py, crawl_base.py, generic_crawler.py 뿐
  python -m src.main 첫 줄에서 ModuleNotFoundError. README 구조도에는 3개 다
  적혀있음.
  고치는 법: 안 쓸 거면 API_REGISTRY 비우고 임포트 3줄 삭제. type: api 소스는
  전부 enabled: false라 지금 손해 없음.

  2. search_url 포맷 KeyError
  generic_crawler.py:42 → .format(keyword=..., page=...) 만 넘김.
  근데 config.yaml:53 사람인 URL은:
  {search_area}, {search_done}, {search_optional_item}, {searchType},
  {searchword}
  {keyword} 없음. → KeyError: 'search_area'. 크롤링 전부 0건.
  사람인 실제 형태는 searchword={keyword}&recruitPage={page}.
  {searchword}→{keyword} 로 바꾸고 나머지 플레이스홀더는 실제 값 박거나 제거.

  3. linkareer URL 괄호 깨짐 — config.yaml:73
  page=(page)&q=(keyword}   ← 소괄호. {page}, {keyword} 여야 함
  지금 enabled: false라 안 터지지만 켜는 순간 사망.

  4. ranker.py:99 — url을 int로 변환
  "url": int(it.get("url", 50)),   # ← 문자열 URL에 int() → ValueError
  _parse 전체가 ValueError로 죽음 → 모든 공고 "자동평가 실패" 50점 폴백. LLM
  채점이 사실상 무효.
  SYSTEM 프롬프트(ranker.py:35)에도 , ,"url" 오타 쉼표 있음. url 필드는 애초에
  불필요 — Job에 이미 있음. 두 군데서 제거가 맞음.

  🟡 설정·환경 문제

  5. .env에 키 하나뿐
  rest_key=...
  config.py:50-52가 찾는 이름은 ANTHROPIC_API_KEY, KAKAO_REST_API_KEY,
  KAKAO_REFRESH_TOKEN. 이름 안 맞아서 전부 빈 문자열. Claude 호출·카톡 발송 둘
  다 인증 실패.

  6. .env.example 없음 — README:92가 cp .env.example .env 시킴.

  7. GitHub Actions 워크플로 없음 — README가 Secret 갱신·캐시·PAT을 길게
  설명하는데 .github/ 디렉토리 자체가 없음.

  🟢 잘 된 부분

  - crawler/session.py — 지연·robots·요청상한·403 즉시중단. 설계 깔끔하고 구현도
  맞음.
  - crawl_base.py 침묵 0건 감지 → main.py:_warn_if_unhealthy. 크롤러 실패 모드를
  제대로 짚음.
  - store.py 2단계 중복제거(job_id + dedup_hash). 배치 내 중복도 처리.
  - 배치 채점(공고당 1콜 아님) — 비용 판단 옳음.

  ---
  수정 순서: 1 → 4 → 2 → 5. 이 4개면 돌아간다. 고칠까?

✻ Cooked for 23s

※ recap: Goal: get job-alert bot running. I read all files and found 4 blockers — missing collector modules, URL format mismatch, an int(url) bug, and wrong .env key names. Next: your call whether I fix them. (disable recaps in /config)

❯ 다시 체크해봐                                                                 

  Ran 1 shell command (ctrl+o to expand)

⏺ 새 파일 3개 생김 (23:13). .env도 갱신됨. 확인.

  Read 3 files (ctrl+o to expand)

⏺ .env 세 키 다 채워짐. 수집기 3개 생김. 남은 문제 재확인.

  Ran 2 shell commands (ctrl+o to expand)

⏺ 재확인 완료. 3개 고쳐짐, 4개 남음.

  ✅ 해결됨

  ┌─────────────┬────────────────────────────────────────────────────────────┐
  │  이전 문제  │                            상태                            │
  ├─────────────┼────────────────────────────────────────────────────────────┤
  │ 수집기      │                                                            │
  │ 3파일 없음  │ 고쳐짐. saramin.py/wanted.py/work24.py 생성됨 (23:13)      │
  │ →           │                                                            │
  │ ImportError │                                                            │
  ├─────────────┼────────────────────────────────────────────────────────────┤
  │ .env 키     │ 고쳐짐.                                                    │
  │ 이름 불일치 │ KAKAO_REST_API_KEY/KAKAO_REFRESH_TOKEN/ANTHROPIC_API_KEY로 │
  │  (rest_key) │  교체                                                      │
  ├─────────────┼────────────────────────────────────────────────────────────┤
  │ 문법 오류   │ 없음. 전 파일 py_compile 통과                              │
  └─────────────┴────────────────────────────────────────────────────────────┘

  새 수집기 3개 코드 자체는 괜찮음. _dig 점표기 접근, 키 없으면 건너뛰기, 키워드
  단위 예외 격리 다 됨. work24가 자동승인이라 먼저 돌려볼 소스라는 판단도 맞음.

  🔴 아직 안 고쳐진 것

  1. .env 값 2개가 비어있음
  KAKAO_REST_API_KEY = <35자 채워짐>
  KAKAO_REFRESH_TOKEN =        ← 값 없음
  ANTHROPIC_API_KEY =          ← 값 없음
  → Claude 채점 실패(전부 50점 폴백), 카톡 발송 실패. --no-llm --dry-run만
  돌아감.
  ANTHROPIC_API_KEY는 콘솔에서, 리프레시 토큰은 python 
  scripts/get_kakao_token.py로 발급.

  참고: KAKAO_REST_API_KEY 값이 35자. 카카오 REST 키는 보통 32자 hex — 따옴표나
  공백 섞였을 수 있음. 확인 권장.

  2. ranker.py:99 — URL을 int로 변환 (그대로 남음)
  "url": int(it.get("url", 50)),   # 문자열 URL → ValueError
  _parse 전체가 죽어서 LLM 채점이 통째로 무효화됨. API 키 채워도 여기서 막힘.
  ranker.py:35 프롬프트의 , ,"url" 오타도 같이. url은 Job에 이미 있으니 두 줄 다
  제거가 맞음.

  3. config.yaml:53 사람인 search_url — KeyError (그대로)
  {search_area} {search_done} {search_optional_item} {searchType} {searchword}
  generic_crawler.py:42는 keyword, page만 넘김 → KeyError: 'search_area'.
  유일하게 enabled: true인 소스라 크롤링 전부 0건.
  {searchword} → {keyword}, 나머지 플레이스홀더는 실제 값 박거나 삭제.
  페이지네이션은 &recruitPage={page} 추가.

  4. config.yaml:73 linkareer 괄호 (그대로)
  page=(page)&q=(keyword}    ← 소괄호
  enabled: false라 지금은 잠복. 켜면 터짐.

  ---
  config.yaml 열어놨네. 2·3·4 고칠까? 1은 키 발급이라 직접 해야 함.

✻ Churned for 1m 13s

※ recap: Goal: get the job-alert bot running. Checked project twice — import errors and .env keys now fixed, but three bugs remain. Next: fix ranker.py's int(url) and the two broken search_url templates in config.yaml, if you want me to. (disable recaps in /config)

❯ ❯ python scripts/inspect_page.py saramin "데이터분석가" --dump                
  Traceback (most recent call last):                                            
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/scripts/i 
  nspect_page.py", line 111, in <module>                                        
      sys.exit(main())                                                          
               ^^^^^^                                                           
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/scripts/i 
  nspect_page.py", line 45, in main                                             
      url = settings["search_url"].format(keyword=quote(args.keyword),          
  page=args.page)                                                               
                                                                                
  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^    
  KeyError: 'search_area'                                                       

⏺ 예측한 3번. config.yaml의 플레이스홀더가 코드가 넘기는 인자와 안 맞음.
  inspect_page.py 먼저 확인.

  Read 1 file (ctrl+o to expand)

⏺ 원인 확정. config.yaml의 {search_area} 등은 코드가 채워주지 않는 이름. 실제
  값으로 박고 {keyword}/{page}만 남긴다.

⏺ Update(config.yaml)
  ⎿  Added 3 lines, removed 1 line
      50      type: crawl
      51      mode: html
      52      base_url: https://www.saramin.co.kr
      53 -    search_url: "https://www.saramin.co.kr/zf_user/search?searc
         -h_area={search_area}&search_done={search_done}&search_optional_
         -item={search_optional_item}&searchType={searchType}&searchword=
         -{searchword}"                                                  
      53 +    # 코드가 채워주는 플레이스홀더는 {keyword}, {page} 두 개뿐 
         +입니다.                                                        
      54 +    # 나머지 파라미터는 실제 값을 그대로 박아두세요 (중괄호로  
         +감싸면 KeyError).                                              
      55 +    search_url: "https://www.saramin.co.kr/zf_user/search?searc
         +h_area=main&search_done=y&search_optional_item=n&searchType=sea
         +rch&searchword={keyword}&recruitPage={page}"                   
      56      pages: 1
      57      min_delay: 4
      58      max_delay: 9

⏺ Update(config.yaml)
  ⎿  Added 1 line, removed 1 line
      72      type: crawl
      73      mode: html
      74      base_url: https://linkareer.com
      75 -    search_url: "https://linkareer.com/search?direction=DESC&pa
         -ge=(page)&q=(keyword}&sort={sort}&tab={tab}"                   
      75 +    search_url: "https://linkareer.com/search?direction=DESC&pa
         +ge={page}&q={keyword}&sort=RECENT&tab=recruit"                 
      76      pages: 1
      77      min_delay: 5
      78      max_delay: 10

  Ran 1 shell command (ctrl+o to expand)

✻ Cogitated for 38s
※ recap: Goal: get the job-alert bot running. Checked project twice — collectors and .env keys now fixed, but ranker.py:99 int(url) bug and broken search_url placeholders in config.yaml remain. Next: fix those three config/code lines, on your go-ahead. (disable recaps in /config)

❯ ❯ python scripts/inspect_page.py saramin "데이터분석가" --dump                
  요청: https://www.saramin.co.kr/zf_user/search?search_area=main&search_done=y 
  &search_optional_item=n&searchType=search&searchword=%EB%8D%B0%EC%9D%B4%ED%84 
  %B0%EB%B6%84%EC%84%9D%EA%B0%80                                                
                                                                                
  Traceback (most recent call last):                                            
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/scripts/i 
  nspect_page.py", line 111, in <module>                                        
      sys.exit(main())                                                          
               ^^^^^^                                                           
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/scripts/i 
  nspect_page.py", line 57, in main                                             
      resp = sess.get(url)                                                      
             ^^^^^^^^^^^^^                                                      
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/src/crawl 
  er/session.py", line 127, in get                                              
      resp = self.session.get(url, timeout=self.timeout, **kwargs)              
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^              
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/requests/sessions.py", line 671, in get              
      return self.request("GET", url, params=params, **kwargs)                  
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^                  
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/requests/sessions.py", line 651, in request          
      resp = self.send(prep, **send_kwargs)                                     
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^                                     
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/requests/sessions.py", line 784, in send             
      r = adapter.send(request, **kwargs)                                       
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^                                       
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/requests/adapters.py", line 696, in send             
      resp = conn.urlopen(                                                      
             ^^^^^^^^^^^^^                                                      
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/urllib3/connectionpool.py", line 788, in urlopen     
      response = self._make_request(                                            
                 ^^^^^^^^^^^^^^^^^^^                                            
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/urllib3/connectionpool.py", line 493, in             
  _make_request                                                                 
      conn.request(                                                             
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/urllib3/connection.py", line 499, in request         
      self.putheader(header, value)                                             
    File "/Users/kwangmin/Desktop/ME/03_project/10_career_information/venv/lib/ 
  python3.12/site-packages/urllib3/connection.py", line 413, in putheader       
      super().putheader(header, *values)                                        
    File                                                                        
  "/Users/kwangmin/.pyenv/versions/3.12.13/lib/python3.12/http/client.py", line 
  1331, in putheader                                                            
      values[i] = one_value.encode('latin-1')                                   
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^                                   
  UnicodeEncodeError: 'latin-1' codec can't encode characters in position       
  28-29: ordinal not in range(256)                                              

⏺ URL 통과. 새 에러는 별개 — User-Agent에 한글. HTTP 헤더는 latin-1만 됨.

  session.py:62 UA 문자열:
  "personal-job-alert-bot/1.0 (개인 구직용, 저속 수집)"
                              ↑ 28번째 문자 = '개'

  ASCII로 교체.

⏺ Update(src/crawler/session.py)
  ⎿  Added 4 lines, removed 1 line
      55  
      56          # 정직한 UA. 브라우저인 척하는 것보다 정체를 밝히는 편
          이 낫다.
      57          # 차단당하면 그건 "오지 말라"는 뜻이므로 받아들인다.
      58 +        #                                                      
      59 +        # HTTP 헤더 값은 latin-1로만 인코딩된다 (http.client 제
         +약).                                                           
      60 +        # 한글을 넣으면 요청 전에 UnicodeEncodeError로 죽으므로
         + ASCII로만 쓴다.                                               
      61          self.session = requests.Session()
      62          self.session.headers.update(
      63              {
      64                  "User-Agent": user_agent
      62 -                or "personal-job-alert-bot/1.0 (개인 구직용, 저
         -속 수집)",                                                     
      65 +                or "personal-job-alert-bot/1.0 (personal job se
         +arch, low-rate)",                                              
      66                  "Accept-Language": "ko-KR,ko;q=0.9",
      67              }
      68          )

⏺ UA 고쳤다. 다시 돌려봐.

  python scripts/inspect_page.py saramin "데이터분석가" --dump

  이제 실제 요청이 나감. 결과는 셋 중 하나:
  - N건 잡힘 → 셀렉터 맞음. 필드값 확인
  - 0건 → debug_saramin.html 열어서 실제 클래스명 확인 (.item_recruit가 사람인
  개편으로 바뀌었을 가능성 높음)
  - 403 → 세션이 즉시 중단. 우회 안 함이 설계

  ---
  옆에서 발견한 것 2개 (지금은 안 터짐, 나중에 터짐):

  config.yaml:55 — {page} 빠짐. pages: 1이라 지금은 무해. pages: 2 이상으로
  올리면 같은 1페이지를 반복 요청함. 페이지네이션 쓸 거면 &recruitPage={page}
  추가.

  config.yaml:96 — wanted detail_url에 {query}. generic_crawler.py:101은
  .format(id=job_id)만 넘김 → KeyError: 'query'. wanted 켜는 순간 터짐. {id}를
  쓰는 상세 URL로 바꿔야 함.

  그리고 ranker.py:99 int(it.get("url", 50))은 아직 그대로 — 크롤링 성공하면
  바로 다음에 막히는 지점.

✻ Crunched for 27s

※ recap: Goal: get the job-alert bot running. Fixed the saramin search URL and the Korean User-Agent that crashed requests. Next: run `python scripts/inspect_page.py saramin "데이터분석가" --dump` and tell me how many items it finds.

❯ 해결해봐                                                                      

⏺ 3개 다 고친다.

⏺ Update(config.yaml)
  ⎿  Added 1 line, removed 1 line
      52      base_url: https://www.saramin.co.kr
      53      # 코드가 채워주는 플레이스홀더는 {keyword}, {page} 두 개뿐
          입니다.
      54      # 나머지 파라미터는 실제 값을 그대로 박아두세요 (중괄호로 
          감싸면 KeyError).
      55 -    search_url: "https://www.saramin.co.kr/zf_user/search?searc
         -h_area=main&search_done=y&search_optional_item=n&searchType=sea
         -rch&searchword={keyword}"                                      
      55 +    search_url: "https://www.saramin.co.kr/zf_user/search?searc
         +h_area=main&search_done=y&search_optional_item=n&searchType=sea
         +rch&searchword={keyword}&recruitPage={page}"                   
      56      pages: 1
      57      min_delay: 4
      58      max_delay: 9

⏺ Update(config.yaml)
  ⎿  Added 2 lines, removed 1 line
       93      # 그 URL을 그대로 붙여넣고 검색어·페이지 부분만 {keyword},
            {page}로 바꾸세요.
       94      search_url: ""
       95      items_path: "data"
       96 -    detail_url: "https://www.wanted.co.kr/search?query={query}
          -&search_method=direct&tab=overview"                           
       96 +    # 공고 상세 URL. 코드가 채워주는 값은 {id} 하나뿐입니다 (f
          +ield_map.id에서 뽑은 값).                                     
       97 +    detail_url: "https://www.wanted.co.kr/wd/{id}"            
       98      pages: 1
       99      min_delay: 4
      100      max_delay: 8

⏺ Now ranker.py — 프롬프트 오타와 int(url) 둘 다.

⏺ Update(src/ranker.py)
  ⎿  Added 2 lines, removed 1 line
      32  - reason은 점수 근거 20자 이내.
      33  
      34  반드시 아래 JSON 배열만 출력하세요. 설명, 마크다운 코드펜스 없
          이 JSON만.
      35 -[{"job_id": "...", "score": 0-100, ,"url": "...", "summary": ".
         -..", "reason": "..."}]"""                                      
      35 +job_id는 입력에 주어진 값을 그대로 복사하세요. URL은 출력하지  
         +마세요.                                                        
      36 +[{"job_id": "...", "score": 0-100, "summary": "...", "reason": 
         +"..."}]"""                                                     
      37  
      38  
      39  class Ranker:

⏺ Update(src/ranker.py)
  ⎿  Added 3 lines, removed 2 lines
       94          if not match:
       95              raise ValueError(f"JSON 배열을 찾지 못함: {text[:2
           00]}")
       96          items = json.loads(match.group())
       97 +        # URL은 모델에게 받지 않는다. Job 객체에 이미 정확한  
          +값이 있고,                                                    
       98 +        # 모델이 지어낸 링크가 섞이면 잘못된 공고로 연결된다. 
       99          return {
      100              it["job_id"]: {
       99 -                "score": int(it.get("score", 50)),            
      100 -                "url": int(it.get("url", 50)),                
      101 +                "score": _clamp_score(it.get("score")),       
      102                  "summary": str(it.get("summary", ""))[:80],
      103                  "reason": str(it.get("reason", ""))[:40],
      104              }

⏺ _clamp_score 추가 — 모델이 "85점"이나 92.5를 뱉으면 int()가 ValueError를 내고
  배치 전체가 50점 폴백으로 날아간다.

⏺ Update(src/ranker.py)
  ⎿  Added 13 lines
      36  [{"job_id": "...", "score": 0-100, "summary": "...", "reason": 
          "..."}]"""
      37  
      38  
      39 +def _clamp_score(value: object, default: int = 50) -> int:     
      40 +    """모델이 '85점', 92.5, None 같은 걸 줘도 배치 전체를 죽이 
         +지 않는다.                                                     
      41 +                                                               
      42 +    여기서 예외가 새면 _parse가 실패하고 그 배치 40건이 통째로 
      43 +    '자동평가 실패' 50점으로 떨어진다. 건별로 흡수하는 편이 낫 
         +다.                                                            
      44 +    """                                                        
      45 +    try:                                                       
      46 +        num = int(float(re.sub(r"[^\d.\-]", "", str(value)) or 
         +default))                                                      
      47 +    except (TypeError, ValueError):                            
      48 +        return default                                         
      49 +    return max(0, min(100, num))                               
      50 +                                                               
      51 +                                                               
      52  class Ranker:
      53      def __init__(self, api_key: str, profile: str, model: str =
           "claude-sonnet-5"):
      54          self.client = anthropic.Anthropic(api_key=api_key)

  Ran 1 shell command (ctrl+o to expand)

⏺ 4개 다 고치고 검증 통과.

  ┌─────────────────────────┬─────────────────────────┬─────────────────────┐
  │          문제           │          수정           │        검증         │
  ├─────────────────────────┼─────────────────────────┼─────────────────────┤
  │ UA 한글 →               │ session.py:62 ASCII로   │ latin-1 인코딩 통과 │
  │ UnicodeEncodeError      │ 교체                    │                     │
  ├─────────────────────────┼─────────────────────────┼─────────────────────┤
  │ saramin 페이지네이션    │ config.yaml:55          │ recruitPage=1       │
  │ 없음                    │ &recruitPage={page}     │ 채워짐              │
  ├─────────────────────────┼─────────────────────────┼─────────────────────┤
  │ wanted detail_url의     │ config.yaml:96 →        │ .../wd/12345        │
  │ {query} → KeyError      │ /wd/{id}                │                     │
  ├─────────────────────────┼─────────────────────────┼─────────────────────┤
  │ ranker.py int(url) →    │ url 제거 + _clamp_score │ "85점"→85, 92.7→92, │
  │ 배치 전체 폴백          │  추가                   │  null→50, 150→100   │
  └─────────────────────────┴─────────────────────────┴─────────────────────┘

  _clamp_score를 추가한 이유: 원래 int(it.get("score", 50))는 모델이 "85점"을
  뱉으면 ValueError → _parse 전체 실패 → 그 배치 40건이 전부 "자동평가 실패"
  50점. 한 건의 형식 흔들림이 배치를 죽이면 안 됨. 이제 건별로 흡수하고
  0~100으로 클램프.

  프롬프트에서도 url 필드를 뺐다. 모델이 링크를 지어내면 엉뚱한 공고로 연결되고,
  정확한 URL은 Job.url에 이미 있음.

  ---
  다음:
  python scripts/inspect_page.py saramin "데이터분석가" --dump
  이게 통과하면 셀렉터 검증 단계. 0건 나오면 debug_saramin.html의 실제 클래스명
  확인 — .item_recruit는 사람인 개편으로 바뀌었을 가능성 있음.

  남은 것 하나: .env의 ANTHROPIC_API_KEY, KAKAO_REFRESH_TOKEN이 아직 빈 값.
  발급은 직접 해야 함. 그전까진 --no-llm --dry-run만 됨.

✻ Crunched for 1m 2s

※ recap: Goal: get the job-alert bot running. Fixed the four crashers (UA encoding, saramin URL, wanted detail_url, ranker score parsing) and verified them. Next: run inspect_page.py on saramin to check whether the selectors actually match.

❯ 제미나이 api키 무료 버전으로 갈게, 그리고 kakao_refresh_token 발급 방법       
  알려줘                                                                        

⏺ Gemini로 갈아끼운다. 먼저 현재 파일 확인.

  Read 3 files (ctrl+o to expand)

⏺ Gemini로 교체. ranker.py 재작성.

⏺ Write(src/ranker.py)
  ⎿  Added 65 lines, removed 26 lines
       1 -"""Claude로 공고를 점수화하고 한 줄 요약을 만든다.             
       1 +"""Gemini로 공고를 점수화하고 한 줄 요약을 만든다.             
       2  
       3  설계 원칙: 공고 1건당 1콜이 아니라 전체를 한 번에 넘긴다.
       4    - 50건이면 콜 50번 vs 1번. 비용/지연이 완전히 다르다.
       5 +  - 무료 등급은 분당 요청 수 제한이 빡빡해서, 콜을 줄이는 게 곧
         + 안정성이다.                                                   
       6    - 게다가 한 번에 보면 모델이 "이 중에서 상대적으로 뭐가 나은
          지" 비교할 수 있다.
       7 +                                                               
       8 +무료 등급(AI Studio 키)에서 주의할 점 두 가지:                 
       9 +  1. 분당/일일 요청 한도가 있다 → 배치 사이에 간격을 둔다      
      10 +  2. Gemini 2.5 계열은 기본적으로 thinking에 출력 토큰을 쓴다 →
         + 끄지 않으면                                                   
      11 +     max_output_tokens를 다 써버리고 본문이 빈 채로 돌아올 수  
         +있다                                                           
      12  """
      13  
      14  from __future__ import annotations
     ...
      16  import json
      17  import logging
      18  import re
      19 +import time                                                    
      20  
      14 -import anthropic                                               
      21 +from google import genai                                       
      22 +from google.genai import errors as genai_errors                
      23 +from google.genai import types                                 
      24  
      25  from .collectors import Job
      26  
     ...
      39    '데이터 입력', '영업', 'AI 강사' 같은 무관한 공고는 20점 이하
          로 냉정하게 거르세요.
      40  - 요약(summary)은 60자 이내 한 문장. 제목을 반복하지 말고 '왜 
          볼 만한지'를 쓰세요.
      41  - reason은 점수 근거 20자 이내.
      42 +- job_id는 입력에 주어진 값을 그대로 복사하세요. URL은 출력하지
         + 마세요.                                                       
      43  
      34 -반드시 아래 JSON 배열만 출력하세요. 설명, 마크다운 코드펜스 없 
         -이 JSON만.                                                     
      35 -job_id는 입력에 주어진 값을 그대로 복사하세요. URL은 출력하지  
         -마세요.                                                        
      36 -[{"job_id": "...", "score": 0-100, "summary": "...", "reason": 
         -"..."}]"""                                                     
      44 +입력된 모든 공고에 대해 빠짐없이 한 항목씩 출력하세요."""      
      45  
      46 +# 응답을 JSON 배열로 강제한다. 코드펜스·군더더기 설명이 애초에 
         +안 나온다.                                                     
      47 +RESPONSE_SCHEMA = {                                            
      48 +    "type": "ARRAY",                                           
      49 +    "items": {                                                 
      50 +        "type": "OBJECT",                                      
      51 +        "properties": {                                        
      52 +            "job_id": {"type": "STRING"},                      
      53 +            "score": {"type": "INTEGER"},                      
      54 +            "summary": {"type": "STRING"},                     
      55 +            "reason": {"type": "STRING"},                      
      56 +        },                                                     
      57 +        "required": ["job_id", "score", "summary", "reason"],  
      58 +    },                                                         
      59 +}                                                              
      60  
      61 +                                                               
      62  def _clamp_score(value: object, default: int = 50) -> int:
      63      """모델이 '85점', 92.5, None 같은 걸 줘도 배치 전체를 죽이
          지 않는다.
      64  
     ...
       73  
       74  
       75  class Ranker:
       53 -    def __init__(self, api_key: str, profile: str, model: str 
          -= "claude-sonnet-5"):                                         
       54 -        self.client = anthropic.Anthropic(api_key=api_key)    
       76 +    def __init__(                                             
       77 +        self,                                                 
       78 +        api_key: str,                                         
       79 +        profile: str,                                         
       80 +        model: str = "gemini-2.5-flash",                      
       81 +        request_interval: float = 4.0,                        
       82 +    ):                                                        
       83 +        self.client = genai.Client(api_key=api_key)           
       84          self.profile = profile
       85          self.model = model
       86 +        # 무료 등급 분당 한도 회피용. 배치가 1개뿐이면 어차피 
          +안 쓴다.                                                      
       87 +        self.request_interval = request_interval              
       88  
       89      def rank(self, jobs: list[Job], batch_size: int = 40) -> d
           ict[str, dict]:
       59 -        """{job_id: {score, summary, reason}} 반환. 실패 시 빈
          - dict."""                                                     
       90 +        """{job_id: {score, summary, reason}} 반환. 배치 실패 
          +시 중립 점수로 폴백."""                                       
       91          results: dict[str, dict] = {}
       61 -        for i in range(0, len(jobs), batch_size):             
       62 -            batch = jobs[i : i + batch_size]                  
       92 +        batches = [jobs[i : i + batch_size] for i in range(0, 
          +len(jobs), batch_size)]                                       
       93 +        for idx, batch in enumerate(batches):                 
       94 +            if idx > 0:                                       
       95 +                time.sleep(self.request_interval)             
       96              try:
       97                  results.update(self._rank_batch(batch))
       65 -            except (anthropic.APIError, ValueError) as exc:   
       66 -                log.error("선별 실패 (배치 %d): %s", i // batc
          -h_size, exc)                                                  
       98 +            except (genai_errors.APIError, ValueError) as exc:
       99 +                log.error("선별 실패 (배치 %d): %s", idx, exc)
      100                  # LLM이 죽어도 알림은 나가야 한다 → 중립 점수
           로 폴백
      101                  for j in batch:
      102                      results[j.job_id] = {
     ...
      115              f"  키워드: {j.keywords[:200]}"
      116              for j in jobs
      117          )
       85 -        msg = self.client.messages.create(                    
      118 +        resp = self.client.models.generate_content(           
      119              model=self.model,
       87 -            max_tokens=4000,                                  
       88 -            system=SYSTEM,                                    
       89 -            messages=[                                        
       90 -                {                                             
       91 -                    "role": "user",                           
       92 -                    "content": (                              
       93 -                        f"# 구직자 프로필\n{self.profile}\n\n"
       94 -                        f"# 오늘 수집된 공고 ({len(jobs)}건)\n
          -{listing}"                                                    
       95 -                    ),                                        
       96 -                }                                             
       97 -            ],                                                
      120 +            contents=(                                        
      121 +                f"# 구직자 프로필\n{self.profile}\n\n"        
      122 +                f"# 오늘 수집된 공고 ({len(jobs)}건)\n{listing
          +}"                                                            
      123 +            ),                                                
      124 +            config=types.GenerateContentConfig(               
      125 +                system_instruction=SYSTEM,                    
      126 +                response_mime_type="application/json",        
      127 +                response_schema=RESPONSE_SCHEMA,              
      128 +                max_output_tokens=8192,                       
      129 +                temperature=0.2,                              
      130 +                # thinking을 켜두면 출력 토큰을 거기서 다 쓰고
          + 본문이 비어 돌아온다.                                        
      131 +                # 이 작업은 추론보다 대조·요약이라 꺼도 품질  
          +손해가 거의 없다.                                             
      132 +                thinking_config=types.ThinkingConfig(thinking_
          +budget=0),                                                    
      133 +            ),                                                
      134          )
       99 -        text = "".join(b.text for b in msg.content if b.type =
          -= "text")                                                     
      135 +        text = resp.text                                      
      136 +        if not text:                                          
      137 +            # 안전 필터에 걸리거나 토큰이 모자라면 text가 비어
          + 온다.                                                        
      138 +            raise ValueError(f"빈 응답 (finish_reason 확인): {
          +resp.candidates}")                                            
      139          return self._parse(text)
      140  
      141      @staticmethod
      142      def _parse(text: str) -> dict[str, dict]:
      104 -        """모델이 코드펜스를 붙이거나 앞뒤에 말을 얹어도 JSON 
          -만 뽑아낸다."""                                               
      143 +        """schema를 줘도 앞뒤에 뭔가 붙는 경우를 대비해 JSON  
          +배열만 뽑아낸다."""                                           
      144          cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip
           (), flags=re.MULTILINE)
      145          match = re.search(r"\[.*\]", cleaned, re.DOTALL)
      146          if not match:

⏺ Ranker 호출부·설정·의존성 정리.
⏺ Update(src/config.py)
  ⎿  Added 2 lines, removed 1 line
      47              if not any(settings.get(k) for k in CREDENTIAL_KEYS
          ):
      48                  settings["enabled"] = False
      49  
      50 -    cfg["anthropic_api_key"] = os.getenv("ANTHROPIC_API_KEY", "
         -")                                                             
      50 +    # AI Studio(https://aistudio.google.com/apikey)에서 발급하 
         +는 무료 등급 키                                                
      51 +    cfg["gemini_api_key"] = os.getenv("GEMINI_API_KEY", "")    
      52      cfg["kakao_rest_api_key"] = os.getenv("KAKAO_REST_API_KEY",
           "")
      53      cfg["kakao_refresh_token"] = os.getenv("KAKAO_REFRESH_TOKEN
          ", "")
      54      cfg["db_path"] = str(ROOT / cfg.get("db_path", "data/jobs.d
          b"))

⏺ Update(src/main.py)
  ⎿  Added 2 lines, removed 2 lines
      78              }
      79          else:
      80              ranker = Ranker(
      81 -                api_key=cfg["anthropic_api_key"],              
      81 +                api_key=cfg["gemini_api_key"],                 
      82                  profile=cfg["profile"],
      83 -                model=cfg.get("model", "claude-sonnet-5"),     
      83 +                model=cfg.get("model", "gemini-2.5-flash"),    
      84              )
      85              meta = ranker.rank(new_jobs)
      86  

⏺ Update(config.yaml)
  ⎿  Added 1 line, removed 1 line
      1  # 비밀값은 여기 넣지 마세요. 전부 환경변수(GitHub Secrets)로 갑
         니다.
      2  
      3  db_path: data/jobs.db
      4 -model: claude-sonnet-5      # 비용 아끼려면 claude-haiku-4-5-202
        -51001                                                           
      4 +model: gemini-2.5-flash     # 무료 등급. 한도가 빡빡하면 gemini-
        +2.5-flash-lite                                                  
      5  min_score: 60               # 이 점수 미만은 발송 안 함
      6  max_notify: 5               # 하루 최대 발송 건수 (카톡 도배 방
         지)
      7  

⏺ Update(requirements.txt)
  ⎿  Added 1 line, removed 1 line
      3  lxml>=5.0
      4  PyYAML>=6.0
      5  python-dotenv>=1.0
      6 -anthropic>=0.40                                                 
      6 +google-genai>=1.0                                               

  Ran 4 shell commands (ctrl+o to expand)

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
      89  ### 3. 실행
      90  
      91  ```bash
      92 -cp .env.example .env      # ANTHROPIC_API_KEY, 카카오 값 채우기
      92 +cp .env.example .env      # GEMINI_API_KEY, 카카오 값 채우기   
      93  python -m src.main --no-llm --dry-run   # 수집만 확인
      94  python -m src.main --dry-run            # 선별까지, 카톡은 안 
          감
      95  python -m src.main                      # 실제 발송

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
       6  ```
       7  수집                중복제거·저장        선별·요약            
          발송
       8  크롤링 (사람인 등) ─┐
       9 -                   ├─→ SQLite ────→ Claude API ────→ 카톡 나에 
         -게 보내기                                                      
       9 +                   ├─→ SQLite ────→ Gemini API ────→ 카톡 나에 
         +게 보내기                                                      
      10  공식 API (선택)  ──┘   (job_id +      (0~100점 +        (200자 
          × N통)
      11                          회사+제목)      한 줄 요약)
      12  ```

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
      118  알림 품질은 사실상 `config.yaml`의 `profile` 문단 품질과 같습
           니다.
      119  - 원하지 않는 공고가 오면 → "관심 낮음" 목록에 추가
      120  - 너무 적게 오면 → `min_score` 낮추기, `keywords` 추가
      121 -- 비용이 부담되면 → `model: claude-haiku-4-5-20251001`        
      121 +- 무료 등급 한도에 걸리면 → `model: gemini-2.5-flash-lite`    
      122  
      123  ## 구조
      124  

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
      133      wanted.py              공식 API 수집기
      134      work24.py              워크넷 공공데이터 API
      135    store.py                 SQLite, 2단계 중복제거
      136 -  ranker.py                Claude 배치 채점·요약              
      136 +  ranker.py                Gemini 배치 채점·요약              
      137    notifier.py              카톡 발송 + 토큰 갱신
      138    main.py                  파이프라인
      139  scripts/

⏺ .env.example이 없어서 README의 cp 안내가 안 먹힌다. 생성.

⏺ Write(.env.example)
  ⎿  Wrote 17 lines to .env.example
       1 # 이 파일을 .env로 복사해서 값을 채우세요. .env는 .gitignore에 
         있습니다.
       2 #   cp .env.example .env
       3 
       4 # Gemini (무료 등급) — https://aistudio.google.com/apikey
       6 
       7 # 카카오 — developers.kakao.com에서 앱 생성 후 REST API 키 복사
       8 KAKAO_REST_API_KEY=
       9 # 아래는 직접 입력하지 말고 스크립트로 발급받으세요:
      10 #   python scripts/get_kakao_token.py
     … +8 lines (ctrl+o to expand)

⏺ Gemini 교체 완료, 임포트 체인 검증됨.

  ┌──────────────────┬───────────────────────────────────────────────────────┐
  │       파일       │                         변경                          │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ src/ranker.py    │ anthropic → google-genai. JSON 스키마 강제, thinking  │
  │                  │ 끔                                                    │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ src/config.py    │ ANTHROPIC_API_KEY → GEMINI_API_KEY                    │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ src/main.py      │ 기본 모델 gemini-2.5-flash                            │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ config.yaml:4    │ model: gemini-2.5-flash                               │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ requirements.txt │ google-genai>=1.0 (2.16.0 설치됨)                     │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ .env             │ 키 이름 변경 (값은 그대로, 아직 비어있음)             │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ .env.example     │ 새로 생성 — README가 참조하는데 없었음                │
  ├──────────────────┼───────────────────────────────────────────────────────┤
  │ README.md        │ Claude → Gemini 표기 4곳                              │
  └──────────────────┴───────────────────────────────────────────────────────┘

  Gemini 쪽에서 두 가지를 미리 막았다.

  thinking 끔 — gemini-2.5-flash는 기본으로 thinking에 출력 토큰을 쓴다. 안 끄면
  max_output_tokens를 추론에 다 쓰고 본문이 빈 채로 돌아와서 40건이 통째로
  폴백된다. 이 작업은 프로필 대조·요약이라 추론 예산이 필요 없다.

  응답 스키마 강제 — response_schema로 배열 구조를 고정. 코드펜스·군더더기가
  애초에 안 나온다. _parse의 정규식은 보험으로 남겨뒀다.

  무료 등급은 분당 요청 한도가 있어서 배치 사이에 4초 간격을 넣었다. 배치 1개면
  안 쓴다. 40건씩 묶으니 하루 100건 수집해도 3콜.

  참고: KAKAO_REST_API_KEY는 정상이다. 32자 hex로 카카오 REST 키 형식에 맞는다 —
  앞서 35자로 의심한 건 내 측정 오류였다.

  ---
  카카오 refresh token 발급

  스크립트가 이미 있다. 준비 → 실행 순서다.

  1단계: 카카오 개발자 콘솔 설정 (한 번만)

  developers.kakao.com 로그인 후:

  1. 내 애플리케이션 → 애플리케이션 추가하기 — 앱 이름·사업자명 아무거나
  2. 앱 키 메뉴 → REST API 키 복사 (.env에 이미 들어있는 그 값)
  3. 카카오 로그인 메뉴 → 활성화 설정 ON
  4. 같은 화면 아래 Redirect URI 등록 → https://localhost:3000 입력 후 저장
    - 스크립트의 REDIRECT_URI 값과 글자 하나까지 같아야 한다. 다르면 KOE006 에러
  5. 카카오 로그인 → 동의항목 → 카카오톡 메시지 전송(talk_message) 을 "이용 중
  동의"로 설정

  talk_message는 '나에게 보내기'만 쓸 거면 권한 심사가 필요 없다. 친구에게 보낼
  때만 심사 대상이다.

  2단계: 스크립트 실행

  python scripts/get_kakao_token.py

  진행 순서:

  1. REST API 키 입력 — 2단계에서 복사한 값
  2. 스크립트가 인증 URL을 출력한다 → 브라우저에 붙여넣고 동의
  3. 동의하면 https://localhost:3000/?code=XXXXX로 리다이렉트된다.
  페이지는 안 열린다 (정상) — 로컬에 서버가 없으니 연결 실패 화면이 뜬다.
  주소창의 code= 뒤 문자열만 복사
  4. 터미널에 code 붙여넣기 → KAKAO_REFRESH_TOKEN 출력됨

  3단계: .env에 넣기

  KAKAO_REFRESH_TOKEN=출력된값

  막히면

  - KOE006 — Redirect URI 불일치. 콘솔 등록값과 스크립트의
  https://localhost:3000 비교
  - KOE320 / invalid_grant — code는 1회용에 수명 10분. 2단계부터 다시
  - 동의 화면에 메시지 항목이 없음 — 1단계 5번 동의항목 설정 누락

  이후 운영

  발급된 refresh token은 2개월짜리다. 카카오는 남은 기간이 1개월 미만일 때만 새
  토큰을 함께 내려준다. notifier.py가 그걸 받으면 new_refresh_token.txt에
  쓰지만, 지금은 그 파일을 .env로 되돌리는 사람이 없다. 로컬 cron으로 돌릴 거면
  두 달에 한 번 이 스크립트를 다시 실행하거나, 파일을 .env에 반영하는 단계를
  추가해야 한다.

  ---
  Gemini 키는 aistudio.google.com/apikey에서 즉시 발급된다. 둘 다 채우면:

  python -m src.main --dry-run    # 채점까지 확인, 카톡은 안 감

✻ Sautéed for 3m 0s

※ recap: Goal: fix the job-alert bot so it runs. Crawler bugs fixed and the ranker now uses Gemini free tier. Next: fill GEMINI_API_KEY and KAKAO_REFRESH_TOKEN in .env, then run `python -m src.main --dry-run`.

❯ ❯ python -m src.main --dry-run                                                
  2026-08-01 23:56:56,383 [INFO] job-alert-bot: 수집기: ['saramin']             
  2026-08-01 23:56:56,473 [INFO] src.crawler.session: [www.saramin.co.kr]       
  robots.txt 없음 (307)                                                         
  2026-08-01 23:56:57,612 [INFO] src.collectors.crawl_base: [saramin] '데이터   
  분석가' → 40건                                                                
  2026-08-01 23:57:04,835 [INFO] src.collectors.crawl_base: [saramin] '데이터   
  엔지니어' → 40건                                                              
  2026-08-01 23:57:11,801 [INFO] src.collectors.crawl_base: [saramin] 'LLM      
  엔지니어' → 40건                                                              
  2026-08-01 23:57:19,702 [INFO] src.collectors.crawl_base: [saramin] 'AI       
  엔지니어' → 40건                                                              
  2026-08-01 23:57:19,702 [INFO] src.crawler.session: [www.saramin.co.kr] 총    
  4회 요청                                                                      
  2026-08-01 23:57:19,703 [INFO] job-alert-bot: 총 160건 수집                   
  2026-08-01 23:57:19,707 [INFO] job-alert-bot: 신규 43건 (중복 117건 제외)     
  2026-08-01 23:57:19,727 [INFO] google_genai.models: AFC is enabled with max   
  remote calls: 10.                                                             
  2026-08-01 23:57:20,490 [INFO] httpx: HTTP Request: POST https://generativela 
  nguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent          
  "HTTP/1.1 404 Not Found"                                                      
  2026-08-01 23:57:20,491 [ERROR] src.ranker: 선별 실패 (배치 0): 404           
  NOT_FOUND. {'error': {'code': 404, 'message': 'This model                     
  models/gemini-2.5-flash is no longer available to new users. Please update    
  your code to use a newer model for the latest features and improvements.',    
  'status': 'NOT_FOUND'}}                                                       
  2026-08-01 23:57:24,496 [INFO] google_genai.models: AFC is enabled with max   
  remote calls: 10.                                                             
  2026-08-01 23:57:24,798 [INFO] httpx: HTTP Request: POST https://generativela 
  nguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent          
  "HTTP/1.1 404 Not Found"                                                      
  2026-08-01 23:57:24,799 [ERROR] src.ranker: 선별 실패 (배치 1): 404           
  NOT_FOUND. {'error': {'code': 404, 'message': 'This model                     
  models/gemini-2.5-flash is no longer available to new users. Please update    
  your code to use a newer model for the latest features and improvements.',    
  'status': 'NOT_FOUND'}}                                                       
  2026-08-01 23:57:24,799 [INFO] job-alert-bot: 60점 이상 0건 → 상위 0건 발송   

⏺ 크롤링 성공 — 160건 수집, 43건 신규. 셀렉터 맞았다.

  gemini-2.5-flash가 신규 사용자에게 막힘. 키로 실제 사용 가능한 모델 조회.

  Ran 1 shell command (ctrl+o to expand)

⏺ gemini-2.5-flash는 목록엔 있지만 신규 키로는 호출 불가. Gemini 3 계열이 나와
  있다. 실제 호출로 후보 검증 — Gemini 3는 thinking 설정 방식이 달라졌을 수 있어
  그것까지 같이 본다.

  Ran 1 shell command (ctrl+o to expand)

⏺ gemini-3.6-flash + thinking_level="low" 조합이 정답. 확인된 사실:

  - gemini-3.6-flash는 thinking_budget=0을 거부한다 (400). Gemini 3에서
  thinking_level로 바뀜
  - thinking_level="low"로 주면 thinking 토큰 0, 응답 정상
  - gemini-2.0-flash는 무료 한도 소진(429) — 구세대라 후보에서 제외

  코드는 두 방식 모두 견디게 만든다. 모델을 바꿨을 때 또 400으로 죽으면 안
  되니까.

⏺ Update(src/ranker.py)
  ⎿  Added 7 lines, removed 1 line
       7  
       8  무료 등급(AI Studio 키)에서 주의할 점 두 가지:
       9    1. 분당/일일 요청 한도가 있다 → 배치 사이에 간격을 둔다
      10 -  2. Gemini 2.5 계열은 기본적으로 thinking에 출력 토큰을 쓴다 →
         - 끄지 않으면                                                   
      10 +  2. 모델이 기본적으로 thinking에 출력 토큰을 쓴다 → 줄이지 않 
         +으면                                                           
      11       max_output_tokens를 다 써버리고 본문이 빈 채로 돌아올 수 
          있다
      12 +                                                               
      13 +thinking을 끄는 방법이 세대별로 다르다:                        
      14 +  - Gemini 3.x : thinking_level="low"   (thinking_budget을 주면
         + 400)                                                          
      15 +  - Gemini 2.x : thinking_budget=0      (thinking_level을 모른 
         +다)                                                            
      16 +모델을 바꿔도 안 죽도록, 첫 호출이 400이면 thinking 설정을 빼고
         + 한 번 재시도한 뒤                                             
      17 +그 결과를 기억한다.                                            
      18  """
      19  
      20  from __future__ import annotations

⏺ Update(src/ranker.py)
  ⎿  Added 3 lines, removed 1 line
      83          self,
      84          api_key: str,
      85          profile: str,
      86 -        model: str = "gemini-2.5-flash",                       
      86 +        model: str = "gemini-3.6-flash",                       
      87          request_interval: float = 4.0,
      88      ):
      89          self.client = genai.Client(api_key=api_key)
     ...
      91          self.model = model
      92          # 무료 등급 분당 한도 회피용. 배치가 1개뿐이면 어차피 
          안 쓴다.
      93          self.request_interval = request_interval
      94 +        # 이 모델이 어떤 thinking 설정을 받아주는지. 첫 호출에 
         +서 확정된다.                                                   
      95 +        self._thinking_modes = ["level_low", "budget_zero", "de
         +fault"]                                                        
      96  
      97      def rank(self, jobs: list[Job], batch_size: int = 40) -> di
          ct[str, dict]:
      98          """{job_id: {score, summary, reason}} 반환. 배치 실패 
          시 중립 점수로 폴백."""
⏺ Update(src/ranker.py)
  ⎿  Added 43 lines, removed 16 lines
      123              f"  키워드: {j.keywords[:200]}"
      124              for j in jobs
      125          )
      126 -        resp = self.client.models.generate_content(           
      127 -            model=self.model,                                 
      128 -            contents=(                                        
      129 -                f"# 구직자 프로필\n{self.profile}\n\n"        
      130 -                f"# 오늘 수집된 공고 ({len(jobs)}건)\n{listing
          -}"                                                            
      131 -            ),                                                
      132 -            config=types.GenerateContentConfig(               
      133 -                system_instruction=SYSTEM,                    
      134 -                response_mime_type="application/json",        
      135 -                response_schema=RESPONSE_SCHEMA,              
      136 -                max_output_tokens=8192,                       
      137 -                temperature=0.2,                              
      138 -                # thinking을 켜두면 출력 토큰을 거기서 다 쓰고
          - 본문이 비어 돌아온다.                                        
      139 -                # 이 작업은 추론보다 대조·요약이라 꺼도 품질  
          -손해가 거의 없다.                                             
      140 -                thinking_config=types.ThinkingConfig(thinking_
          -budget=0),                                                    
      141 -            ),                                                
      126 +        contents = (                                          
      127 +            f"# 구직자 프로필\n{self.profile}\n\n"            
      128 +            f"# 오늘 수집된 공고 ({len(jobs)}건)\n{listing}"  
      129          )
      130 +        resp = self._generate(contents)                       
      131          text = resp.text
      132          if not text:
      133              # 안전 필터에 걸리거나 토큰이 모자라면 text가 비어
            온다.
      134              raise ValueError(f"빈 응답 (finish_reason 확인): {
           resp.candidates}")
      135          return self._parse(text)
      136  
      137 +    def _generate(self, contents: str):                       
      138 +        """모델이 받아주는 thinking 설정을 찾을 때까지 한 번씩
          + 낮춰가며 시도한다.                                           
      139 +                                                              
      140 +        thinking을 켜두면 출력 토큰을 거기서 다 쓰고 본문이 비
          +어 돌아온다.                                                  
      141 +        이 작업은 추론보다 대조·요약이라 꺼도 품질 손해가 거의
          + 없다.                                                        
      142 +        """                                                   
      143 +        last_exc: Exception | None = None                     
      144 +        while self._thinking_modes:                           
      145 +            mode = self._thinking_modes[0]                    
      146 +            try:                                              
      147 +                return self.client.models.generate_content(   
      148 +                    model=self.model,                         
      149 +                    contents=contents,                        
      150 +                    config=self._config(mode),                
      151 +                )                                             
      152 +            except genai_errors.APIError as exc:              
      153 +                # 400은 "이 모델이 그 설정을 모른다"는 뜻 → 다
          +음 방식으로.                                                  
      154 +                # 그 외(429 한도, 5xx 등)는 그대로 올려서 폴백
          + 처리에 맡긴다.                                               
      155 +                if exc.code != 400 or len(self._thinking_modes
          +) == 1:                                                       
      156 +                    raise                                     
      157 +                log.info("thinking 설정 '%s' 거부됨 → 다음 방 
          +식으로 재시도", mode)                                         
      158 +                self._thinking_modes.pop(0)                   
      159 +                last_exc = exc                                
      160 +        raise last_exc  # 도달하지 않지만 타입상 명시         
      161 +                                                              
      162 +    def _config(self, mode: str) -> types.GenerateContentConfi
          +g:                                                            
      163 +        thinking = {                                          
      164 +            "level_low": types.ThinkingConfig(thinking_level="
          +low"),  # Gemini 3.x                                          
      165 +            "budget_zero": types.ThinkingConfig(thinking_budge
          +t=0),  # Gemini 2.x                                           
      166 +        }.get(mode)                                           
      167 +        return types.GenerateContentConfig(                   
      168 +            system_instruction=SYSTEM,                        
      169 +            response_mime_type="application/json",            
      170 +            response_schema=RESPONSE_SCHEMA,                  
      171 +            max_output_tokens=16384,                          
      172 +            temperature=0.2,                                  
      173 +            thinking_config=thinking,                         
      174 +        )                                                     
      175 +                                                              
      176      @staticmethod
      177      def _parse(text: str) -> dict[str, dict]:
      178          """schema를 줘도 앞뒤에 뭔가 붙는 경우를 대비해 JSON 
           배열만 뽑아낸다."""

⏺ Update(config.yaml)
  ⎿  Added 1 line, removed 1 line
      1  # 비밀값은 여기 넣지 마세요. 전부 환경변수(GitHub Secrets)로 갑
         니다.
      2  
      3  db_path: data/jobs.db
      4 -model: gemini-2.5-flash     # 무료 등급. 한도가 빡빡하면 gemini-
        -2.5-flash-lite                                                  
      4 +model: gemini-3.6-flash     # 무료 등급. 한도에 걸리면 gemini-3.
        +5-flash-lite                                                    
      5  min_score: 60               # 이 점수 미만은 발송 안 함
      6  max_notify: 5               # 하루 최대 발송 건수 (카톡 도배 방
         지)
      7  

⏺ Update(src/main.py)
  ⎿  Added 1 line, removed 1 line
      80              ranker = Ranker(
      81                  api_key=cfg["gemini_api_key"],
      82                  profile=cfg["profile"],
      83 -                model=cfg.get("model", "gemini-2.5-flash"),    
      83 +                model=cfg.get("model", "gemini-3.6-flash"),    
      84              )
      85              meta = ranker.rank(new_jobs)
      86  

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
      118  알림 품질은 사실상 `config.yaml`의 `profile` 문단 품질과 같습
           니다.
      119  - 원하지 않는 공고가 오면 → "관심 낮음" 목록에 추가
      120  - 너무 적게 오면 → `min_score` 낮추기, `keywords` 추가
      121 -- 무료 등급 한도에 걸리면 → `model: gemini-2.5-flash-lite`    
      121 +- 무료 등급 한도에 걸리면 → `model: gemini-3.5-flash-lite`    
      122  
      123  ## 구조
      124  

⏺ Ranker 직접 검증 — DB에 저장된 실제 공고로.

  Ran 2 shell commands (ctrl+o to expand)

⏺ Gemini 붙었고 실제 공고로 채점까지 확인.

  [ 80] (주)퍼플아카데미   | 데이터 분석가채용 (경력 1~3년)   | 경력 1년 이상
  조건으로 석사 지원 가능
  [ 75] (주)미리디        | [미리디]데이터 분석가            | 경력 2년 이상으로
  석사 신입 비벼볼 만함
  [ 35] (주)우아한형제들   | 마케팅데이터 분석가(3년 이상)     | 3년 이상 경력
  필요 및 마케팅 직무
  [ 30] (주)온택트헬스     | 심장 CT 영상데이터 분석가        | 방사선사 직무로
  전공 부합도 낮음
  8/8 채점, 폴백 0건. 경력 조건과 "관심 낮음" 항목이 실제로 점수에 반영된다.
  프로필 문단이 작동한다는 뜻.

  모델 선정 근거 — gemini-3.6-flash + thinking_level="low":
  - gemini-2.5-flash는 신규 키로 호출 불가 (목록엔 뜨지만 404)
  - gemini-3.6-flash는 thinking_budget=0을 거부(400). Gemini 3에서
  thinking_level로 바뀜
  - thinking_level="low" → thinking 토큰 0, 정상 응답
  - gemini-2.0-flash는 이미 429

  _generate()가 level_low → budget_zero → 기본 순으로 낮춰가며 시도한다. 400일
  때만 다음으로 넘어가고, 429·5xx는 그대로 올려서 폴백에 맡긴다. 나중에 모델을
  2.x로 바꿔도 안 죽는다.

  ---
  지금 발견한 문제: 43건이 영구 미아

  전체 저장: 43   발송된 것: 0   미발송: 43

  방금 --dry-run이 이걸 만들었다. main.py:63이 채점·발송 전에 store.save()를
  호출하는데, store.filter_new()는 존재 여부만 보고 notified_at은 안 본다.
  그래서:

  1. 수집 → 저장 (43건)
  2. 채점 실패 / dry-run 종료
  3. 다음 실행 → 43건 전부 "중복"으로 걸러짐 → 영원히 발송 안 됨

  dry-run뿐 아니라 실제 운영에서도 터진다. 발송 직전에 네트워크가 끊기거나
  카카오 토큰이 만료되면 그날 공고가 통째로 사라진다. 재시도해도 안 나온다.

  고치는 방향 두 가지:

  A. filter_new가 미발송 건을 다시 후보로 올린다 — notified_at IS NULL이면
  신규로 취급. 발송 성공이 곧 "처리 완료"가 되어 크래시에 안전해진다. 다만 점수
  미달로 안 보낸 건도 매번 재채점된다 → score IS NULL 조건을 같이 걸면 해결.

  B. dry-run일 때는 저장하지 않는다 — 한 줄로 끝나지만 운영 중 크래시는 그대로.

  A가 맞다. B는 증상만 가린다.

  지금 쌓인 43건은 어느 쪽이든 별도 처리가 필요하다 — A를 넣으면 자동으로
  되살아나고, 아니면 data/jobs.db 삭제로 초기화.

  고칠까?

✻ Brewed for 2m 45s

❯ ❯ python -m src.main --no-llm --dry-run                                       
  2026-08-02 00:30:00,837 [INFO] job-alert-bot: 수집기: ['wanted']              
  2026-08-02 00:30:00,945 [INFO] src.crawler.session: [www.wanted.co.kr]        
  robots.txt 없음 (403)                                                         
  2026-08-02 00:30:00,945 [ERROR] src.collectors.crawl_base: [wanted] '데이터   
  분석가 신입' 처리 실패: Invalid URL '': No scheme supplied. Perhaps you meant 
  https://?                                                                     
  2026-08-02 00:30:08,236 [ERROR] src.collectors.crawl_base: [wanted] '데이터   
  엔지니어 신입' 처리 실패: Invalid URL '': No scheme supplied. Perhaps you     
  meant https://?                                                               
  2026-08-02 00:30:14,826 [ERROR] src.collectors.crawl_base: [wanted] 'LLM      
  엔지니어 신입' 처리 실패: Invalid URL '': No scheme supplied. Perhaps you     
  meant https://?                                                               
  2026-08-02 00:30:19,739 [ERROR] src.collectors.crawl_base: [wanted] 'AI       
  엔지니어 신입' 처리 실패: Invalid URL '': No scheme supplied. Perhaps you     
  meant https://?                                                               
  2026-08-02 00:30:19,739 [INFO] src.crawler.session: [www.wanted.co.kr] 총 4회 
  요청                                                                          
  2026-08-02 00:30:19,739 [ERROR] src.collectors.crawl_base: [wanted] 전체 0건  
  — 수집이 실패했을 가능성이높습니다 (공고가 정말 없는 게 아니라)               
  2026-08-02 00:30:19,740 [INFO] job-alert-bot: 총 0건 수집                     
  2026-08-02 00:30:19,740 [WARNING] job-alert-bot: 수집 이상 신호 4건:          
  ["wanted: '데이터 분석가 신입' 파싱오류", "wanted: '데이터 엔지니어 신입'     
  파싱 오류", "wanted: 'LLM 엔지니어 신입' 파싱 오류", "wanted: 'AI엔지니어     
  신입' 파싱 오류"]                                                             
  2026-08-02 00:30:19,744 [INFO] job-alert-bot: 신규 0건 (중복 0건 제외) 원티드 
  부분이 잘 안되네                                                              

⏺ 원인 명확: config.yaml:94 search_url: "" — 비어있는데 enabled: true로 켰다. 빈
  문자열을 그대로 requests에 넘겨서 Invalid URL ''.

  문제가 두 겹이다. 빈 URL인 걸 요청 직전에야 알아채서, 키워드마다 4~8초씩 
  기다린 뒤 실패했다 (총 26초 낭비, 요청 카운터도 4 증가). 먼저 그것부터 막는다.

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 7 lines
      36          self.mode = settings.get("mode", "html")
      37  
      38      def crawl_keyword(self, sess: PoliteSession, keyword: str) 
          -> list[Job]:
      39 +        # 설정이 덜 채워진 건 요청을 보내기 전에 알아야 한다.  
      40 +        # 안 그러면 키워드마다 지연 시간을 다 기다린 뒤에야 같 
         +은 오류를 반복한다.                                            
      41 +        if not self.settings.get("search_url"):                
      42 +            raise ValueError(                                  
      43 +                f"[{self.name}] config.yaml에 search_url이 비어
         + 있습니다. "                                                   
      44 +                "enabled를 켜기 전에 먼저 채우세요."           
      45 +            )                                                  
      46          pages = self.settings.get("pages", 1)
      47          jobs: list[Job] = []
      48          for page in range(1, pages + 1):

⏺ 이제 원티드 JSON 엔드포인트를 찾아야 한다. 후보 몇 개를 정중한 세션으로 소량만
  확인한다 (요청 3회, 간격 3초). 403이 오면 거기서 멈춘다.

  Ran 1 shell command (ctrl+o to expand)

⏺ /api/v4/jobs가 정답. data 배열에 20건. 필드명 확정하려면 항목 하나를 온전히
  봐야 한다 — 요청 1회 더.

  Ran 1 shell command (ctrl+o to expand)

⏺ 엔드포인트·필드 확정. 페이지네이션이 offset 기반이라 {page}만으로는 안 맞는다
  — 크롤러에 {offset}을 추가한다.

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 7 lines, removed 1 line
      44                  "enabled를 켜기 전에 먼저 채우세요."
      45              )
      46          pages = self.settings.get("pages", 1)
      47 +        page_size = self.settings.get("page_size", 20)         
      48          jobs: list[Job] = []
      49          for page in range(1, pages + 1):
      50 +            # 사이트마다 페이지를 세는 방식이 다르다. 쪽수를 쓰
         +는 곳({page})도 있고                                           
      51 +            # 건너뛸 건수를 쓰는 곳({offset})도 있어서 둘 다 준
         +다.                                                            
      52              url = self.settings["search_url"].format(
      50 -                keyword=quote(keyword), page=page              
      53 +                keyword=quote(keyword),                        
      54 +                page=page,                                     
      55 +                offset=(page - 1) * page_size,                 
      56 +                limit=page_size,                               
      57              )
      58              resp = sess.get(url)
      59              batch = (

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 4 lines
      114                      url=url_tpl.format(id=job_id) if url_tpl e
           lse "",
      115                      location=str(self._dig_path(item, fm.get("
           location", "")) or ""),
      116                      experience=str(self._dig_path(item, fm.get
           ("experience", "")) or ""),
      117 +                    employment_type=str(                      
      118 +                        self._dig_path(item, fm.get("employmen
          +t_type", "")) or ""                                           
      119 +                    ),                                        
      120                      keywords=keyword,
      121 +                    expires_at=str(self._dig_path(item, fm.get
          +("deadline", "")) or ""),                                     
      122                      raw=item,
      123                  )
      124              )

⏺ Update(config.yaml)
  ⎿  Added 10 lines, removed 6 lines
       85        deadline: ".d-day"
       86  
       87    wanted:
       88 -    enabled: true        # SPA라 HTML 파싱이 안 됩니다. 아래  
          -설명 참고                                                     
       88 +    enabled: true         # SPA지만 목록을 그리는 JSON을 직접 
          +받으므로 안정적입니다                                         
       89      type: crawl
       90      mode: json
       91      base_url: https://www.wanted.co.kr
       92 -    # 개발자도구 → Network → Fetch/XHR 에서 목록을 그리는 요청
          -을 찾아                                                       
       93 -    # 그 URL을 그대로 붙여넣고 검색어·페이지 부분만 {keyword},
          - {page}로 바꾸세요.                                           
       94 -    search_url: ""                                            
       92 +    # 페이지가 내부적으로 호출하는 목록 API. HTML 파싱보다 요 
          +청 수도 적고 안 깨집니다.                                     
       93 +    # 페이지 넘김은 쪽수가 아니라 건너뛸 건수({offset}) 방식입
          +니다.                                                         
       94 +    search_url: "https://www.wanted.co.kr/api/v4/jobs?country=
          +kr&query={keyword}&job_sort=job.latest_order&locations=all&yea
          +rs=-1&limit={limit}&offset={offset}"                          
       95      items_path: "data"
       96      # 공고 상세 URL. 코드가 채워주는 값은 {id} 하나뿐입니다 (f
           ield_map.id에서 뽑은 값).
       97 -    detail_url: "https://www.wanted.co.kr/search?query={query}
          -&search_method=direct&tab=overview"                           
       97 +    detail_url: "https://www.wanted.co.kr/wd/{id}"            
       98      pages: 1
       99 +    page_size: 20         # {limit}/{offset} 계산에 쓰입니다  
      100      min_delay: 4
      101      max_delay: 8
      102      max_requests: 20
     ...
      104        id: id
      105        title: position
      106        company: company.name
      106 -      location: address.location                              
      107 +      location: address.full_location                         
      108 +      deadline: due_time                                      
      109 +      # annual_from은 "최소 요구 경력(년)"입니다. 0이면 신입  
          +지원 가능.                                                    
      110 +      experience: annual_from                                 
      111  
      112    # 승인이 나면 크롤링 대신 이쪽을 켜세요. 훨씬 안정적입니다.
      113    work24:

  Ran 1 shell command (ctrl+o to expand)

⏺ 요청은 성공(4회), 파싱도 정상, 결과가 진짜 0건. 키워드 때문일 가능성 — 앞선
  테스트는 데이터 엔지니어로 20건 나왔다. 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 원인 확정. 원티드 검색은 모든 단어를 AND로 매칭한다. 공고 텍스트에
  "신입"이라는 단어가 없으면 탈락한다.

  데이터 엔지니어 신입  →  0건
  데이터 엔지니어      → 20건
  데이터 분석가        → 20건
  AI 엔지니어         → 20건

  키워드에 "신입"을 넣는 건 역효과다. 신입 공고 대부분은 제목에 "신입"이라 안
  쓰고 "경력 무관", "0~3년"으로 쓴다. 검색어로 거르면 오히려 그런 공고를 다
  놓친다.

  경력 필터링은 이미 두 겹으로 되어 있다 — field_map의 annual_from(최소 요구
  경력)과 profile의 "경력 3년 이상 공고는 지원 불가". 검색은 넓게, 거르기는
  채점에서.

⏺ Update(config.yaml)  ⎿  Added 8 lines, removed 4 lines
       5  min_score: 60               # 이 점수 미만은 발송 안 함
       6  max_notify: 5               # 하루 최대 발송 건수 (카톡 도배 방
          지)
       7  
       8 +# 직무명만 넣으세요. '신입' 같은 조건어를 붙이면 검색이 AND 매 
         +칭이라                                                         
       9 +# 공고 본문에 그 단어가 없는 신입 공고까지 통째로 놓칩니다     
      10 +# (원티드 기준: '데이터 엔지니어' 20건 → '데이터 엔지니어 신입'
         + 0건).                                                         
      11 +# 경력 거르기는 검색어가 아니라 profile과 점수로 합니다.       
      12  keywords:
       9 -  - 데이터 분석가 신입                                         
      10 -  - 데이터 엔지니어 신입                                       
      11 -  - LLM 엔지니어 신입                                          
      12 -  - AI 엔지니어 신입                                           
      13 +  - 데이터 분석가                                              
      14 +  - 데이터 엔지니어                                            
      15 +  - LLM 엔지니어                                               
      16 +  - AI 엔지니어                                                
      17  
      18  # Claude가 공고를 채점할 때 기준으로 삼는 프로필.
      19  # 알림 품질 = 이 문단의 품질. 여기가 이 봇의 성능을 결정합니다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 원티드 62건 수집. 필드가 제대로 채워졌는지 DB로 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 원티드 붙었다. 62건 수집, URL·회사·제목·지역 전부 채워짐.

  고친 것

  1. search_url 비어있는데 enabled: true — 진짜 원인. 빈 문자열을 requests에
  넘겨 Invalid URL ''.

  실제 엔드포인트를 찾아 채웠다:
  https://www.wanted.co.kr/api/v4/jobs?country=kr&query={keyword}
    &job_sort=job.latest_order&locations=all&years=-1&limit={limit}&offset={offs
  et}
  후보 3개를 요청 3회로 확인했다. /api/v4/search는 422,
  /api/chaos/search/v1/results는 200이지만 공고 배열이 아닌 통합검색 결과,
  /api/v4/jobs가 data에 공고 20건을 준다.

  2. 페이지네이션 방식이 안 맞음 — 원티드는 쪽수가 아니라 offset(건너뛸 건수)을
  쓴다. {page}를 그대로 넣으면 1페이지에서 첫 항목을 건너뛴다. 크롤러에
  {offset}·{limit}을 추가했다 (page_size 설정으로 계산).

  3. 빈 설정을 늦게 발견 — 키워드마다 4~8초를 다 기다린 뒤 같은 오류로 실패했다
  (26초 낭비, 요청 카운터 4 증가). 이제 요청 전에 즉시 중단한다.

  4. JSON 모드가 마감일·고용형태를 버림 — HTML 모드엔 있는데 JSON 모드엔 없었다.
  _parse_json에 추가.

  5. 키워드의 "신입" — 이게 마지막 0건의 원인이었다. 원티드 검색은 AND 매칭이라:
  데이터 엔지니어 신입 → 0건
  데이터 엔지니어    → 20건
  신입 공고 대부분은 제목에 "신입"이라 안 쓰고 "0~3년", "경력무관"으로 쓴다.
  검색어로 거르면 그 공고들을 전부 놓친다. 직무명만 남기고, 경력 거르기는
  annual_from과 프로필 채점에 맡기도록 되돌렸다. 의도적으로 넣으신 거면 되돌려도
  된다 — 다만 원티드에선 결과가 0이 된다.

  남은 것

  expires_at 48/62 비어있음 — 원티드는 상시채용 공고에 due_time을 안 준다.
  정상이다.

  robots.txt 403 — 원티드가 robots.txt 자체를 403으로 막는다. 표준(RFC 9309)상
  4xx는 "제한 없음"으로 해석하므로 현재 동작이 맞다. 다만 공고 API는 200을
  정상적으로 준다.

  43건 미아 문제는 그대로 — 아까 지적한 것에 원티드 62건이 더해져 지금 105건이
  저장됐지만 발송 이력은 0이다. filter_new가 notified_at을 안 봐서, 실제 발송을
  켜도 이 105건은 영영 안 나간다.

  다음은 이거 고치는 게 맞다. 고칠까?

✻ Cogitated for 4m 15s

❯ 아니 이거 내가 체크한다고 채워놔서 jobs.db는 따로 지울거야. 그리고 이거 카톡  
  메시지 발송을 주단위로 수정되나?                                              

⏺ 주단위, 된다. 다만 어디를 주단위로 바꾸느냐에 따라 결과가 꽤 다르다.

  먼저 현황: 이 저장소엔 스케줄러가 아예 없다. .github/workflows도 cron 설정도
  없어서 지금은 수동 실행만 하고 있다. "주단위"는 스케줄 + 코드 양쪽을 건드려야
  한다.

  방식 A — 파이프라인 전체를 주 1회

  cron을 0 9 * * 1(매주 월요일 9시)로 두고 끝. 코드는 _label()만 손보면 된다
  (지금은 "08월 02일 (Sun)" 형식이라 주간 브리핑엔 안 맞음).

  문제는 크롤링이 스냅샷이라는 점이다. 실행 시점에 목록에 떠 있는 공고만 보인다.
  화요일에 올라와서 금요일에 마감된 공고는 다음 월요일 실행 때 이미 사라져
  있다. 주 1회로 돌리면 그런 공고를 통째로 놓친다. 채용공고는 회전이 빠른 편이라
  이 손실이 작지 않다.

  방식 B — 수집은 매일, 발송만 주 1회

  매일 돌면서 DB에 쌓아두고, 월요일에만 그 주치를 묶어 보낸다. 놓치는 공고가
  없다.

  이건 아까 말씀드린 "105건 미아" 문제와 같은 지점을 건드린다.
  store.filter_new()가 존재 여부만 보고 notified_at을 안 보기 때문에, 지금
  구조로는 "저장은 했지만 아직 안 보낸" 상태를 표현할 수 없다. B로 가면 그
  상태가 버그가 아니라 정상 동작이 된다. 미발송 큐가 곧 주간 다이제스트다.

  필요한 작업:
  - main.py에 --collect-only / --notify-only 플래그
  - store에 "채점됐지만 미발송" 조회 메서드
  - 크론 2개 (매일 수집, 월요일 발송)
  - _label()을 기간 표기로

  ---
  참고로 어느 쪽이든 발송량을 다시 봐야 한다. 카카오 텍스트 템플릿이 200자
  제한이라 공고 1건 = 메시지 1통이다. 지금 max_notify: 5는 하루 기준이라
  주간으로 바꾸면 5건은 너무 적을 수 있고, 그렇다고 20으로 올리면 월요일 아침에
  21통이 연달아 온다. 주간이면 10~12건 정도가 현실적이다.

  어느 쪽으로 갈지 정해주시면 구현한다.

⏺ User answered Claude's questions:
  ⎿  · 주단위 발송, 어느 방식으로 구현할까? → 전체를 주 1회로 하고 크롤링으로 
     모이는 데이터 supabase 데이터 베이스에 넣고 싶어
     · 주간 발송이면 한 번에 최대 몇 건까지? → 메시지를 건당 보내는게 아니라 한 
     메시지 안에 정리요약 1건과  공고 10건 

⏺ 주 1회 + Supabase + 한 통에 몰아 보내기. 세 번째가 걸린다 — 카카오 기본 텍스트
  템플릿은 200자 제한이라 공고 10건이 안 들어간다. 다른 템플릿의 한도를 먼저
  확인해야 설계가 정해진다.

⏺ Fetch(https://developers.kakao.com/docs/latest/ko/message/message-template)
  ⎿  Received 789 bytes (302 Found)

⏺ Web Search("카카오 나에게 보내기 텍스트 템플릿 200자 제한 리스트 템플릿 최대
            개수")
  ⎿  Did 1 search in 6s

⏺ Fetch(https://developers.kakao.com/docs/ko/message-template/default)
  ⎿  Received 993.2KB (200 OK)

⏺ 확인했다. 카카오 제약상 10건을 한 통에 넣는 건 불가능하다.

  공식 문서 기준 기본 템플릿 한도:

  ┌────────┬─────────────────────────────────────────────────┐
  │ 템플릿 │                      한도                       │
  ├────────┼─────────────────────────────────────────────────┤
  │ 텍스트 │ text 최대 200자                                 │
  ├────────┼─────────────────────────────────────────────────┤
  │ 리스트 │ header_title 200자 + 항목 2~3개 (항목별 링크 O) │
  ├────────┼─────────────────────────────────────────────────┤
  │ 피드   │ item_content.items 최대 5개, 각 항목 6~16자     │
  └────────┴─────────────────────────────────────────────────┘

  공고 1건을 [85] 쿠팡 | 데이터 엔지니어 수준으로 최소 표기해도 20자다. 10건이면
  200자를 그대로 다 쓴다. 요약 1건을 더하면 초과한다.

  더 중요한 문제가 있다. 텍스트 템플릿은 링크를 1개만 붙일 수 있다. 10건을 한
  통에 몰면 개별 공고 링크가 사라져서, 알림을 봐도 클릭해서 지원할 수가 없다.
  지금 건당 1통 방식의 유일한 장점이 그거였다.

  리스트 템플릿은 항목마다 링크가 붙지만 한 통에 3개까지다.

  현실적인 선택지 3개:

  A. 리스트 템플릿 4통 — 요약을 첫 통 header_title에 넣고 3건씩. 10건이면 4통.
  링크 전부 유지. 11통 → 4통으로 줄어듦.

  B. 텍스트 2통, 링크 포기 — 1통에 요약+1~5위, 2통에 6~10위. 회사·직무·점수만.
  공고를 보려면 직접 검색해야 함.

  C. 텍스트 1통 + 웹 링크 — 요약과 상위 3건만 카톡으로, 전체 10건은 Supabase에
  넣고 웹페이지로. 페이지 호스팅(GitHub Pages 등)이 추가로 필요.

  출처: 카카오 기본 템플릿 문서 · 메시지 템플릿 이해하기

⏺ User answered Claude's questions:
  ⎿  · 10건 한 통은 카카오 200자 제한으로 불가능하다. 어느 방식으로 갈까? → 
     리스트 템플릿 4통 (권장)
     · Supabase로 옮길 때 SQLite는 어떻게 할까? → Supabase로 교체 (권장)

⏺ 리스트 템플릿은 필드 구조가 까다롭다(항목별 이미지 필수 여부 등). 스펙 먼저
  확인.

⏺ Fetch(https://developers.kakao.com/docs/ko/message-template/default)
  ⎿  Received 993.2KB (200 OK)

⏺ 스펙 확인됨. 두 가지가 설계에 영향을 준다.

  - contents는 최소 2개, 최대 3개 — 10건을 3+3+3+1로 쪼개면 마지막 통이 1건이라
  API가 거부한다. 3+3+2+2로 나눠야 한다
  - 항목마다 image_url 필수 — 원티드 응답엔 회사 로고가 있지만 지금 크롤러가
  버리고 있다

  먼저 Supabase 클라이언트 설치하고 API 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 스펙 확정. 구현 시작 — Supabase 스키마부터.

⏺ Write(sql/schema.sql)
  ⎿  Wrote 53 lines to sql/schema.sql
       1 -- Supabase SQL Editor에 그대로 붙여넣고 한 번만 실행하세요.
       2 -- (Dashboard → SQL Editor → New query → 붙여넣기 → Run)
       3 
       5     job_id          text primary key,          -- 'source:id'. 
         중복 발송 방지의 핵심 키
       6     dedup_hash      text not null,             -- 회사+제목 해시
         . 사이트가 달라도 같은 공고면 같은 값
       8     source_job_id   text not null,
       9     title           text not null,
      10     company         text not null,
     … +51 lines (ctrl+o to expand)

⏺ Write(src/store.py)
  ⎿  Added 97 lines, removed 91 lines
       1 -"""SQLite 저장소.                                              
       1 +"""Supabase(Postgres) 저장소.                                  
       2  
       3 -이 봇에서 가장 중요한 파일이다. 여기가 없으면 매일 아침 같은 공
         -고를 다시 받는다.                                              
       3 +이 봇에서 가장 중요한 파일이다. 여기가 없으면 매주 같은 공고를 
         +다시 받는다.                                                   
       4  
       5  두 단계로 중복을 막는다:
       6    1) job_id (source:id)  — 같은 사이트의 같은 공고
       7    2) dedup_hash (회사+제목) — 사람인에도 원티드에도 올라온 같은
           공고
       8 +                                                               
       9 +SQLite 대신 Supabase를 쓰는 이유: 로컬 파일이 아니라 원격 DB라 
         +어느 기기에서                                                  
      10 +돌려도 중복 판정 결과가 같다. 대신 네트워크가 안 되면 실행 자체
         +가 불가능하다.                                                 
      11 +                                                               
      12 +스키마는 sql/schema.sql 을 Supabase SQL Editor에서 한 번 실행해
         + 만든다.                                                       
      13  """
      14  
      15  from __future__ import annotations
      16  
      12 -import json                                                    
      17  import logging
      14 -import sqlite3                                                 
      18  from datetime import datetime, timezone
      16 -from pathlib import Path                                       
      17 -from typing import Iterable                                    
      19 +from typing import Iterable, Sequence                          
      20  
      21 +from supabase import Client, create_client                     
      22 +                                                               
      23  from .collectors import Job
      24  
      25  log = logging.getLogger(__name__)
      26  
      23 -SCHEMA = """                                                   
      24 -CREATE TABLE IF NOT EXISTS jobs (                              
      25 -    job_id          TEXT PRIMARY KEY,                          
      26 -    dedup_hash      TEXT NOT NULL,                             
      27 -    source          TEXT NOT NULL,                             
      28 -    source_job_id   TEXT NOT NULL,                             
      29 -    title           TEXT NOT NULL,                             
      30 -    company         TEXT NOT NULL,                             
      31 -    url             TEXT NOT NULL,                             
      32 -    location        TEXT,                                      
      33 -    experience      TEXT,                                      
      34 -    employment_type TEXT,                                      
      35 -    keywords        TEXT,                                      
      36 -    salary          TEXT,                                      
      37 -    posted_at       TEXT,                                      
      38 -    expires_at      TEXT,                                      
      39 -    first_seen_at   TEXT NOT NULL,                             
      40 -    notified_at     TEXT,                                      
      41 -    score           INTEGER,                                   
      42 -    summary         TEXT                                       
      43 -);                                                             
      44 -CREATE INDEX IF NOT EXISTS idx_jobs_dedup   ON jobs(dedup_hash)
         -;                                                              
      45 -CREATE INDEX IF NOT EXISTS idx_jobs_notified ON jobs(notified_a
         -t);                                                            
      27 +# URL 길이 제한이 있어서 in_() 조회는 잘라서 보낸다.           
      28 +_QUERY_CHUNK = 200                                             
      29  
      47 -CREATE TABLE IF NOT EXISTS runs (                              
      48 -    run_at       TEXT PRIMARY KEY,                             
      49 -    collected    INTEGER,                                      
      50 -    new_jobs     INTEGER,                                      
      51 -    notified     INTEGER,                                      
      52 -    error        TEXT                                          
      53 -);                                                             
      54 -"""                                                            
      30  
      56 -                                                               
      31  def _now() -> str:
      32      return datetime.now(timezone.utc).isoformat(timespec="secon
          ds")
      33  
      34  
      35 +def _chunks(seq: Sequence, size: int):                         
      36 +    for i in range(0, len(seq), size):                         
      37 +        yield seq[i : i + size]                                
      38 +                                                               
      39 +                                                               
      40  class Store:
      62 -    def __init__(self, path: str | Path):                      
      63 -        self.path = Path(path)                                 
      64 -        self.path.parent.mkdir(parents=True, exist_ok=True)    
      65 -        self.conn = sqlite3.connect(self.path)                 
      66 -        self.conn.row_factory = sqlite3.Row                    
      67 -        self.conn.executescript(SCHEMA)                        
      68 -        self.conn.commit()                                     
      41 +    def __init__(self, url: str, key: str):                    
      42 +        if not url or not key:                                 
      43 +            raise RuntimeError(                                
      44 +                "SUPABASE_URL / SUPABASE_SERVICE_KEY가 비어 있 
         +습니다. "                                                      
      45 +                ".env를 확인하세요 (.env.example 참고)."       
      46 +            )                                                  
      47 +        self.client: Client = create_client(url, key)          
      48  
      49      def close(self) -> None:
      71 -        self.conn.close()                                      
      50 +        # supabase-py는 명시적 종료가 필요 없다. 인터페이스만  
         +맞춰둔다.                                                      
      51 +        pass                                                   
      52  
      53      def __enter__(self) -> "Store":
      54          return self
     ...
      59      # --- 신규 공고 판별 ---
      60  
      61      def filter_new(self, jobs: Iterable[Job]) -> list[Job]:
      82 -        """이미 저장된 적 없는 공고만 골라낸다 (같은 배치 안의 
         -중복도 제거)."""                                               
      83 -        cur = self.conn.cursor()                               
      84 -        seen_ids = {r[0] for r in cur.execute("SELECT job_id FR
         -OM jobs")}                                                     
      85 -        seen_hashes = {r[0] for r in cur.execute("SELECT dedup_
         -hash FROM jobs")}                                              
      62 +        """이미 저장된 적 없는 공고만 골라낸다 (같은 배치 안의 
         +중복도 제거).                                                  
      63  
      64 +        전체 테이블을 끌어오지 않고, 이번에 수집한 것들만 물어 
         +본다.                                                          
      65 +        공고가 쌓일수록 전체 조회는 느려지지만 이 방식은 그대로
         +다.                                                            
      66 +        """                                                    
      67 +        jobs = list(jobs)                                      
      68 +        if not jobs:                                           
      69 +            return []                                          
      70 +                                                               
      71 +        ids = sorted({j.job_id for j in jobs})                 
      72 +        hashes = sorted({j.dedup_hash for j in jobs})          
      73 +                                                               
      74 +        seen_ids: set[str] = set()                             
      75 +        for part in _chunks(ids, _QUERY_CHUNK):                
      76 +            res = self.client.table("jobs").select("job_id").in
         +_("job_id", part).execute()                                    
      77 +            seen_ids.update(r["job_id"] for r in res.data)     
      78 +                                                               
      79 +        seen_hashes: set[str] = set()                          
      80 +        for part in _chunks(hashes, _QUERY_CHUNK):             
      81 +            res = (                                            
      82 +                self.client.table("jobs")                      
      83 +                .select("dedup_hash")                          
      84 +                .in_("dedup_hash", part)                       
      85 +                .execute()                                     
      86 +            )                                                  
      87 +            seen_hashes.update(r["dedup_hash"] for r in res.dat
         +a)                                                             
      88 +                                                               
      89          new: list[Job] = []
      90          for job in jobs:
      91              if job.job_id in seen_ids or job.dedup_hash in seen
          _hashes:
     ...
       96          return new
       97  
       98      def save(self, jobs: Iterable[Job]) -> int:
       97 -        """신규 공고를 저장. notified_at은 아직 NULL (발송 성 
          -공 후 채운다)."""                                             
       98 -        rows = []                                             
       99 -        for j in jobs:                                        
      100 -            rows.append(                                      
      101 -                (                                             
      102 -                    j.job_id, j.dedup_hash, j.source, j.source
          -_job_id,                                                      
      103 -                    j.title, j.company, j.url, j.location, j.e
          -xperience,                                                    
      104 -                    j.employment_type, j.keywords, j.salary,  
      105 -                    j.posted_at, j.expires_at, _now(),        
      106 -                )                                             
       99 +        """신규 공고를 저장. notified_at은 아직 null (발송 성 
          +공 후 채운다)."""                                             
      100 +        rows = [{**j.to_dict(), "first_seen_at": _now()} for j
          + in jobs]                                                     
      101 +        if not rows:                                          
      102 +            return 0                                          
      103 +        saved = 0                                             
      104 +        for part in _chunks(rows, _QUERY_CHUNK):              
      105 +            res = (                                           
      106 +                self.client.table("jobs")                     
      107 +                .upsert(part, on_conflict="job_id", ignore_dup
          +licates=True)                                                 
      108 +                .execute()                                    
      109              )
      108 -        cur = self.conn.executemany(                          
      109 -            """INSERT OR IGNORE INTO jobs                     
      110 -               (job_id, dedup_hash, source, source_job_id, tit
          -le, company, url,                                             
      111 -                location, experience, employment_type, keyword
          -s, salary,                                                    
      112 -                posted_at, expires_at, first_seen_at)         
      113 -               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",     
      114 -            rows,                                             
      115 -        )                                                     
      116 -        self.conn.commit()                                    
      117 -        return cur.rowcount                                   
      110 +            saved += len(res.data)                            
      111 +        return saved                                          
      112  
      113      def mark_notified(self, job_id: str, score: int, summary: 
           str) -> None:
      120 -        self.conn.execute(                                    
      121 -            "UPDATE jobs SET notified_at=?, score=?, summary=?
          - WHERE job_id=?",                                             
      122 -            (_now(), score, summary, job_id),                 
      123 -        )                                                     
      124 -        self.conn.commit()                                    
      114 +        self.client.table("jobs").update(                     
      115 +            {"notified_at": _now(), "score": score, "summary":
          + summary}                                                     
      116 +        ).eq("job_id", job_id).execute()                      
      117  
      118      def log_run(self, collected: int, new_jobs: int, notified:
            int, error: str = "") -> None:
      127 -        self.conn.execute(                                    
      128 -            "INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?)", 
      129 -            (_now(), collected, new_jobs, notified, error),   
      130 -        )                                                     
      131 -        self.conn.commit()                                    
      119 +        self.client.table("runs").insert(                     
      120 +            {                                                 
      121 +                "run_at": _now(),                             
      122 +                "collected": collected,                       
      123 +                "new_jobs": new_jobs,                         
      124 +                "notified": notified,                         
      125 +                "error": error or None,                       
      126 +            }                                                 
      127 +        ).execute()                                           
      128  
      129      # --- 분석용 (포트폴리오에서 이 부분이 은근히 쓸모 있다) -
           --
      130  
      131 +    def pending(self, limit: int = 200) -> list[dict]:        
      132 +        """아직 발송하지 않은 공고. 발송 직전에 죽었을 때 확인
          +용."""                                                        
      133 +        res = (                                               
      134 +            self.client.table("jobs")                         
      135 +            .select("*")                                      
      136 +            .is_("notified_at", "null")                       
      137 +            .order("first_seen_at", desc=True)                
      138 +            .limit(limit)                                     
      139 +            .execute()                                        
      140 +        )                                                     
      141 +        return res.data                                       
      142 +                                                              
      143      def stats(self) -> dict:
      144          """누적 통계. 나중에 '내가 본 공고 시장'을 SQL로 분석
           할 수 있다."""
      137 -        cur = self.conn.cursor()                              
      138 -        total = cur.execute("SELECT COUNT(*) FROM jobs").fetch
          -one()[0]                                                      
      139 -        by_source = dict(                                     
      140 -            cur.execute("SELECT source, COUNT(*) FROM jobs GRO
          -UP BY source").fetchall()                                     
      145 +        total = (                                             
      146 +            self.client.table("jobs").select("job_id", count="
          +exact").limit(1).execute()                                    
      147          )
      142 -        return {"total": total, "by_source": by_source}       
      143 -                                                              
      144 -    def export_json(self, path: str | Path) -> None:          
      145 -        """DB 스냅샷을 JSON으로. 나중에 pandas로 바로 읽기 좋 
          -다."""                                                        
      146 -        rows = [dict(r) for r in self.conn.execute("SELECT * F
          -ROM jobs")]                                                   
      147 -        Path(path).write_text(                                
      148 -            json.dumps(rows, ensure_ascii=False, indent=2), en
          -coding="utf-8"                                                
      148 +        notified = (                                          
      149 +            self.client.table("jobs")                         
      150 +            .select("job_id", count="exact")                  
      151 +            .not_.is_("notified_at", "null")                  
      152 +            .limit(1)                                         
      153 +            .execute()                                        
      154          )
      155 +        return {"total": total.count, "notified": notified.cou
          +nt}                                                           

⏺ Job에 이미지 필드 추가하고, 크롤러가 로고를 뽑도록.
⏺ Update(src/collectors/base.py)
  ⎿  Added 1 line
      27      employment_type: str = ""  # '정규직', '인턴' 등
      28      keywords: str = ""
      29      salary: str = ""
      30 +    image_url: str = ""  # 회사 로고 등. 카카오 리스트 템플릿이
         + 항목마다 요구한다                                             
      31      posted_at: str = ""  # ISO8601
      32      expires_at: str = ""  # ISO8601
      33      raw: dict[str, Any] = field(default_factory=dict, repr=Fals
          e)

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 1 line
      91                      experience=self.text_of(item, sel.get("expe
          rience", "")),
      92                      employment_type=self.text_of(item, sel.get(
          "employment_type", "")),
      93                      keywords=keyword,
      94 +                    image_url=self.attr_of(item, sel.get("image
         +", ""), "src"),                                                
      95                      expires_at=self.text_of(item, sel.get("dead
          line", "")),
      96                  )
      97              )

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 1 line
      119                          self._dig_path(item, fm.get("employmen
           t_type", "")) or ""
      120                      ),
      121                      keywords=keyword,
      122 +                    image_url=str(self._dig_path(item, fm.get(
          +"image", "")) or ""),                                         
      123                      expires_at=str(self._dig_path(item, fm.get
           ("deadline", "")) or ""),
      124                      raw=item,
      125                  )

⏺ 이제 notifier.py — 리스트 템플릿 발송.

⏺ Write(src/notifier.py)
  ⎿  Added 115 lines, removed 41 lines
       1  """카카오톡 '나에게 보내기' 발송.
       2  
       3 -이 봇이 한 달 뒤 조용히 멈추는 이유는 거의 항상 둘 중 하나다:  
       3 +이 봇이 두 달 뒤 조용히 멈추는 이유는 거의 항상 둘 중 하나다:  
       4    1) access token 만료 (6시간)  → 매 실행마다 refresh로 새로 받
          으면 해결
       5    2) refresh token 만료 (2개월) → 카카오는 남은 유효기간이 1개
          월 미만일 때만
       6       갱신된 refresh token을 함께 내려준다. 그 값을 받으면 반드
          시 어딘가에
       7 -     '다시 저장'해야 한다. GitHub Actions에서는 Secret을 갱신하
         -는 방식.                                                       
       8 -     → refresh_token_out 파일에 써두면 워크플로가 이어받아 Secr
         -et을 업데이트한다.                                             
       7 +     '다시 저장'해야 한다. → refresh_token_out 파일에 써둔다.  
       8  
      10 -텍스트 템플릿은 200자 제한이 있다. 공고 여러 건을 한 통에 우겨 
         -넣을 수 없으므로                                               
      11 -헤더 1통 + 공고별 1통씩 나눠 보낸다.                           
       9 +── 왜 리스트 템플릿인가 ───────────────────────────────────────
         +─                                                              
      10 +카카오 기본 템플릿의 한도가 설계를 결정한다.                   
      11 +  - 텍스트 : text 200자, 링크 1개  → 공고를 여러 건 담으면 개별
         + 링크가 사라진다                                               
      12 +  - 리스트 : 항목 2~3개, 항목마다 링크  → 3건씩 묶어도 클릭해서
         + 지원할 수 있다                                                
      13 +  - 피드   : 항목 5개지만 각 6~16자  → 회사명도 안 들어간다    
      14 +                                                               
      15 +그래서 3건씩 리스트로 묶는다. 10건이면 4통. 건당 1통(11통)보다 
         +훨씬 조용하다.                                                 
      16 +                                                               
      17 +주의: contents는 **최소 2개**다. 3건씩 자르면 10건이 3+3+3+1이 
         +되어 마지막 통이                                               
      18 +거부당한다. 그래서 뒤쪽을 3+3+2+2로 재배분한다.                
      19  """
      20  
      21  from __future__ import annotations
     ...
      32  TOKEN_URL = "https://kauth.kakao.com/oauth/token"
      33  SEND_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/sen
          d"
      34  TEXT_LIMIT = 200  # 카카오 기본 text 템플릿 제한
      35 +LIST_MAX = 3  # 리스트 템플릿 contents 최대                    
      36 +LIST_MIN = 2  # 리스트 템플릿 contents 최소                    
      37  
      38  
      39 +def _group(items: list, size: int = LIST_MAX, minimum: int = LI
         +ST_MIN) -> list[list]:                                         
      40 +    """리스트 템플릿에 넣을 수 있게 자른다. 크기 1짜리 묶음을  
         +만들지 않는다."""                                              
      41 +    groups = [items[i : i + size] for i in range(0, len(items),
         + size)]                                                        
      42 +    if len(groups) > 1 and len(groups[-1]) < minimum:          
      43 +        # 마지막이 1건이면 앞 묶음에서 하나 빌려와 2+2로 만든다
         +.                                                              
      44 +        groups[-1].insert(0, groups[-2].pop())                 
      45 +    return groups                                              
      46 +                                                               
      47 +                                                               
      48  class KakaoNotifier:
      49      def __init__(
      50          self,
      51          rest_api_key: str,
      52          refresh_token: str,
      53          refresh_token_out: str | Path | None = None,
      54 +        fallback_image: str = "",                              
      55      ):
      56          self.rest_api_key = rest_api_key
      57          self.refresh_token = refresh_token
      58          self.refresh_token_out = Path(refresh_token_out) if ref
          resh_token_out else None
      59 +        self.fallback_image = fallback_image                   
      60          self.access_token: str | None = None
      61  
      62      # --- 토큰 ---
     ...
       83          # 유효기간이 1개월 미만 남았을 때만 새 refresh token이
            함께 온다.
       84          new_rt = data.get("refresh_token")
       85          if new_rt and new_rt != self.refresh_token:
       66 -            log.warning("새 refresh token 발급됨 → 저장소 갱신
          - 필요")                                                       
       86 +            log.warning("새 refresh token 발급됨 → .env 갱신  
          +필요")                                                        
       87              self.refresh_token = new_rt
       88              if self.refresh_token_out:
       89                  self.refresh_token_out.write_text(new_rt, enco
           ding="utf-8")
       90  
       91      # --- 발송 ---
       92  
       73 -    def send_text(self, text: str, link_url: str = "", button_
          -title: str = "") -> bool:                                     
       93 +    def _send(self, template: dict) -> bool:                  
       94          if not self.access_token:
       95              self.authenticate()
       96  
       97 +        def post() -> requests.Response:                      
       98 +            return requests.post(                             
       99 +                SEND_URL,                                     
      100 +                headers={"Authorization": f"Bearer {self.acces
          +s_token}"},                                                   
      101 +                data={"template_object": json.dumps(template, 
          +ensure_ascii=False)},                                         
      102 +                timeout=10,                                   
      103 +            )                                                 
      104 +                                                              
      105 +        resp = post()                                         
      106 +        if resp.status_code == 401:  # 토큰이 중간에 죽은 경우
          + 1회 재시도                                                   
      107 +            self.authenticate()                               
      108 +            resp = post()                                     
      109 +                                                              
      110 +        ok = resp.status_code == 200 and resp.json().get("resu
          +lt_code") == 0                                                
      111 +        if not ok:                                            
      112 +            log.error("발송 실패 (%s): %s", resp.status_code, 
          +resp.text[:300])                                              
      113 +        return ok                                             
      114 +                                                              
      115 +    def send_text(self, text: str, link_url: str = "", button_
          +title: str = "") -> bool:                                     
      116          template: dict = {
      117              "object_type": "text",
      118              "text": self._truncate(text),
     ...
      122          }
      123          if link_url and button_title:
      124              template["button_title"] = button_title[:14]
      125 +        return self._send(template)                           
      126  
       87 -        resp = requests.post(                                 
       88 -            SEND_URL,                                         
       89 -            headers={"Authorization": f"Bearer {self.access_to
          -ken}"},                                                       
       90 -            data={"template_object": json.dumps(template, ensu
          -re_ascii=False)},                                             
       91 -            timeout=10,                                       
       92 -        )                                                     
       93 -        if resp.status_code == 401:  # 토큰이 중간에 죽은 경우
          - 1회 재시도                                                   
       94 -            self.authenticate()                               
       95 -            resp = requests.post(                             
       96 -                SEND_URL,                                     
       97 -                headers={"Authorization": f"Bearer {self.acces
          -s_token}"},                                                   
       98 -                data={"template_object": json.dumps(template, 
          -ensure_ascii=False)},                                         
       99 -                timeout=10,                                   
      127 +    def send_list(self, header: str, entries: list[tuple]) -> 
          +bool:                                                         
      128 +        """entries: [(Job, meta), ...] 2~3건. 항목마다 개별 링
          +크가 붙는다."""                                               
      129 +        contents = []                                         
      130 +        for job, meta in entries:                             
      131 +            link = {"web_url": job.url, "mobile_web_url": job.
          +url}                                                          
      132 +            contents.append(                                  
      133 +                {                                             
      134 +                    "title": f"[{meta['score']}점] {job.compan
          +y}"[:60],                                                     
      135 +                    "description": self._describe(job, meta), 
      136 +                    # 이미지는 필수 필드다. 소스가 로고를 안  
          +주면 대체 이미지를 쓴다.                                      
      137 +                    "image_url": job.image_url or self.fallbac
          +k_image,                                                      
      138 +                    "link": link,                             
      139 +                }                                             
      140              )
      101 -        ok = resp.status_code == 200 and resp.json().get("resu
          -lt_code") == 0                                                
      102 -        if not ok:                                            
      103 -            log.error("발송 실패 (%s): %s", resp.status_code, 
          -resp.text[:300])                                              
      104 -        return ok                                             
      141 +        first_url = entries[0][0].url                         
      142 +        template = {                                          
      143 +            "object_type": "list",                            
      144 +            "header_title": header[:200],                     
      145 +            "header_link": {"web_url": first_url, "mobile_web_
          +url": first_url},                                             
      146 +            "contents": contents,                             
      147 +        }                                                     
      148 +        return self._send(template)                           
      149  
      150      @staticmethod
      151 +    def _describe(job, meta) -> str:                          
      152 +        """항목 본문. 제목 + 조건 한 줄."""                   
      153 +        cond = " · ".join(                                    
      154 +            p for p in (job.location.split(",")[0][:18], job.e
          +xperience) if p                                               
      155 +        )                                                     
      156 +        body = job.title[:52]                                 
      157 +        return f"{body}\n{cond}" if cond else body            
      158 +                                                              
      159 +    @staticmethod                                             
      160      def _truncate(text: str, limit: int = TEXT_LIMIT) -> str:
      161          return text if len(text) <= limit else text[: limit - 
           1] + "…"
      162  
     ...
      171              self.send_text(f"📭 {date_label}\n조건에 맞는 새 
           공고가 없습니다.")
      172              return 0
      173  
      121 -        header = (                                            
      122 -            f"🔔 {date_label} 채용 브리핑\n"                  
      123 -            f"신규 {total_new}건 중 추천 {len(ranked_jobs)}건\
          -n"                                                            
      124 -            f"────────────"                                   
      125 -        )                                                     
      126 -        self.send_text(header)                                
      127 -        time.sleep(0.5)                                       
      128 -                                                              
      129 -        sent = 0                                              
      130 -        for idx, (job, meta) in enumerate(ranked_jobs, start=1
          -):                                                            
      174 +        # 리스트 템플릿은 2건 이상이어야 한다. 1건뿐이면 텍스 
          +트로 보낸다.                                                  
      175 +        if len(ranked_jobs) == 1:                             
      176 +            job, meta = ranked_jobs[0]                        
      177              body = (
      132 -                f"[{idx}] {meta['score']}점 · {job.source}\n" 
      133 -                f"{job.company}\n"                            
      134 -                f"{job.title}\n"                              
      135 -                f"📍{job.location or '미기재'} | {job.experien
          -ce or '경력무관'}\n"                                          
      136 -                f"💡{meta['summary']}"                        
      178 +                f"🔔 {date_label} 채용 브리핑\n"              
      179 +                f"신규 {total_new}건 중 추천 1건\n\n"         
      180 +                f"[{meta['score']}점] {job.company}\n{job.titl
          +e}\n💡{meta['summary']}"                                      
      181              )
      138 -            if self.send_text(body, link_url=job.url, button_t
          -itle="공고 보기"):                                            
      139 -                sent += 1                                     
      182 +            return 1 if self.send_text(body, job.url, "공고 보
          +기") else 0                                                   
      183 +                                                              
      184 +        groups = _group(ranked_jobs)                          
      185 +        sent = 0                                              
      186 +        rank = 1                                              
      187 +        for idx, group in enumerate(groups):                  
      188 +            last = rank + len(group) - 1                      
      189 +            if idx == 0:                                      
      190 +                header = (                                    
      191 +                    f"🔔 {date_label} 채용 브리핑\n"          
      192 +                    f"신규 {total_new}건 중 추천 {len(ranked_j
          +obs)}건\n"                                                    
      193 +                    f"{self._headline(ranked_jobs)}"          
      194 +                )                                             
      195 +            else:                                             
      196 +                header = f"🔔 {date_label} · {rank}~{last}위" 
      197 +            if self.send_list(header, group):                 
      198 +                sent += len(group)                            
      199 +            rank = last + 1                                   
      200              time.sleep(0.5)  # 연속 발송 시 간격
      201          return sent
      202 +                                                              
      203 +    @staticmethod                                             
      204 +    def _headline(ranked_jobs: list[tuple]) -> str:           
      205 +        """첫 통 상단 한 줄 요약. 최고점과 신입 지원 가능 건수
          +를 알려준다."""                                               
      206 +        top_score = ranked_jobs[0][1]["score"]                
      207 +        rookie = sum(                                         
      208 +            1                                                 
      209 +            for job, _ in ranked_jobs                         
      210 +            if not job.experience or job.experience.strip() in
          + ("0", "신입", "경력무관")                                    
      211 +        )                                                     
      212 +        line = f"최고 {top_score}점"                          
      213 +        if rookie:                                            
      214 +            line += f" · 신입 지원 가능 {rookie}건"           
      215 +        return line                                           

⏺ main.py 주간 라벨 + Supabase 배선, 설정 파일들.

⏺ Update(src/main.py)
  ⎿  Added 1 line, removed 1 line
      10  import argparse
      11  import logging
      12  import sys
      13 -from datetime import datetime                                  
      13 +from datetime import datetime, timedelta                       
      14  from zoneinfo import ZoneInfo
      15  
      16  from . import config

⏺ Update(src/main.py)
  ⎿  Added 1 line, removed 1 line
      56      if health:
      57          log.warning("수집 이상 신호 %d건: %s", len(health), hea
          lth)
      58  
      59 -    with Store(cfg["db_path"]) as store:                       
      59 +    with Store(cfg["supabase_url"], cfg["supabase_key"]) as sto
         +re:                                                            
      60          # 2) 신규만 추리기 ------------------------------------
          -----------
      61          new_jobs = store.filter_new(collected)
      62          log.info("신규 %d건 (중복 %d건 제외)", len(new_jobs), l
          en(collected) - len(new_jobs))

⏺ Update(src/main.py)
  ⎿  Added 1 line
      120          rest_api_key=cfg["kakao_rest_api_key"],
      121          refresh_token=cfg["kakao_refresh_token"],
      122          refresh_token_out="new_refresh_token.txt",
      123 +        fallback_image=cfg.get("fallback_image", ""),         
      124      )
      125  
      126  

⏺ Update(src/main.py)
  ⎿  Added 4 lines, removed 1 line
      138  
      139  
      140  def _label() -> str:
      141 -    return datetime.now(KST).strftime("%m월 %d일 (%a)")       
      141 +    """주 1회 실행 기준. 지난 7일을 한 구간으로 표기한다."""  
      142 +    today = datetime.now(KST)                                 
      143 +    start = today - timedelta(days=6)                         
      144 +    return f"{start.month}월 {start.day}일~{today.month}월 {to
          +day.day}일"                                                   
      145  
      146  
      147  if __name__ == "__main__":

⏺ Update(src/config.py)
  ⎿  Added 3 lines, removed 1 line
      51      cfg["gemini_api_key"] = os.getenv("GEMINI_API_KEY", "")
      52      cfg["kakao_rest_api_key"] = os.getenv("KAKAO_REST_API_KEY",
           "")
      53      cfg["kakao_refresh_token"] = os.getenv("KAKAO_REFRESH_TOKEN
          ", "")
      54 -    cfg["db_path"] = str(ROOT / cfg.get("db_path", "data/jobs.d
         -b"))                                                           
      54 +    # service_role 키를 씁니다. RLS를 우회하므로 절대 커밋하거 
         +나 프론트에 넣지 마세요.                                       
      55 +    cfg["supabase_url"] = os.getenv("SUPABASE_URL", "")        
      56 +    cfg["supabase_key"] = os.getenv("SUPABASE_SERVICE_KEY", "")
      57      return cfg

⏺ Update(config.yaml)
  ⎿  Added 5 lines, removed 2 lines
       1  # 비밀값은 여기 넣지 마세요. 전부 환경변수(GitHub Secrets)로 갑
          니다.
       2  
       3 -db_path: data/jobs.db                                          
       3  model: gemini-3.6-flash     # 무료 등급. 한도에 걸리면 gemini-3
          .5-flash-lite
       4  min_score: 60               # 이 점수 미만은 발송 안 함
       6 -max_notify: 5               # 하루 최대 발송 건수 (카톡 도배 방
         -지)                                                            
       5 +max_notify: 10              # 주 1회 발송 기준. 3건씩 리스트로 
         +묶여 4통이 갑니다                                              
       6  
       7 +# 카카오 리스트 템플릿은 항목마다 이미지가 필수입니다. 소스가  
         +회사 로고를                                                    
       8 +# 안 주는 경우(사람인 등)에 대신 쓸 이미지 주소를 넣으세요.    
       9 +fallback_image: "https://placehold.co/640x640/eeeeee/555555/png
         +?text=JOB"                                                     
      10 +                                                               
      11  # 직무명만 넣으세요. '신입' 같은 조건어를 붙이면 검색이 AND 매
          칭이라
      12  # 공고 본문에 그 단어가 없는 신입 공고까지 통째로 놓칩니다
      13  # (원티드 기준: '데이터 엔지니어' 20건 → '데이터 엔지니어 신입'
           0건).

⏺ Update(config.yaml)
  ⎿  Added 1 line
      113        company: company.name
      114        location: address.full_location
      115        deadline: due_time
      116 +      image: logo_img.origin      # 회사 로고. 카카오 리스트  
          +템플릿 항목 이미지로 씁니다                                   
      117        # annual_from은 "최소 요구 경력(년)"입니다. 0이면 신입 
           지원 가능.
      118        experience: annual_from
      119  

⏺ Update(.env.example)
  ⎿  Added 8 lines
       4  # Gemini (무료 등급) — https://aistudio.google.com/apikey
       5  GEMINI_API_KEY=
       6  
       7 +# Supabase — Dashboard → Project Settings → API                
       8 +#   SUPABASE_URL  : Project URL (https://xxxx.supabase.co)     
       9 +#   SUPABASE_SERVICE_KEY : service_role 키                     
      10 +# ⚠️ service_role 키는 RLS를 우회하는 관리자 키입니다.         
      11 +#    .env는 .gitignore에 있지만, 절대 커밋하거나 브라우저 코드 
         +에 넣지 마세요.                                                
      12 +SUPABASE_URL=                                                  
      13 +SUPABASE_SERVICE_KEY=                                          
      14 +                                                               
      15  # 카카오 — developers.kakao.com에서 앱 생성 후 REST API 키 복사
      16  KAKAO_REST_API_KEY=
      17  # 아래는 직접 입력하지 말고 스크립트로 발급받으세요:

⏺ Update(requirements.txt)
  ⎿  Added 1 line
      4  PyYAML>=6.0
      5  python-dotenv>=1.0
      6  google-genai>=1.0
      7 +supabase>=2.0                                                   

⏺ Update(.gitignore)
  ⎿  Added 4 lines
      1  data/
      2  .env
      3 +venv/                                                           
      4 +__pycache__/                                                    
      5 +debug_*.html                                                    
      6 +new_refresh_token.txt                                           

⏺ 검증 — 묶음 계산과 실제 템플릿 JSON 구조.

  Ran 1 shell command (ctrl+o to expand)

⏺ description에 경력이 0으로 그대로 노출된다. 원티드 annual_from은 숫자라서
  "0"이 신입인데 그대로 보이면 못 읽는다. 사람이 읽는 표기로 변환.

⏺ Update(src/notifier.py)
  ⎿  Added 14 lines, removed 3 lines
      147          }
      148          return self._send(template)
      149  
      150 -    @staticmethod                                             
      151 -    def _describe(job, meta) -> str:                          
      150 +    @classmethod                                              
      151 +    def _describe(cls, job, meta) -> str:                     
      152          """항목 본문. 제목 + 조건 한 줄."""
      153          cond = " · ".join(
      154 -            p for p in (job.location.split(",")[0][:18], job.e
          -xperience) if p                                               
      154 +            p                                                 
      155 +            for p in (job.location.split(",")[0][:18], cls._ex
          +perience(job.experience))                                     
      156 +            if p                                              
      157          )
      158          body = job.title[:52]
      159          return f"{body}\n{cond}" if cond else body
      160  
      161      @staticmethod
      162 +    def _experience(value: str) -> str:                       
      163 +        """소스마다 경력 표기가 다르다. 숫자로 오면(원티드 ann
          +ual_from) 말로 바꾼다."""                                     
      164 +        v = (value or "").strip()                             
      165 +        if not v.isdigit():                                   
      166 +            return v  # '신입', '경력무관' 등 이미 사람이 읽는
          + 표기                                                         
      167 +        years = int(v)                                        
      168 +        return "신입 가능" if years == 0 else f"{years}년+"   
      169 +                                                              
      170 +    @staticmethod                                             
      171      def _truncate(text: str, limit: int = TEXT_LIMIT) -> str:
      172          return text if len(text) <= limit else text[: limit - 
           1] + "…"
      173  

  Ran 1 shell command (ctrl+o to expand)

⏺ README를 새 구조에 맞춘다.
⏺ Update(README.md)
  ⎿  Added 5 lines, removed 5 lines
       1  # 채용공고 일일 브리핑 봇
       2  
       3 -매일 아침 9시, 새로 올라온 채용공고를 수집해 Claude가 내 프로필
         - 기준으로 점수를 매기고,                                       
       4 -상위 몇 건만 카카오톡으로 보내주는 봇.                         
       3 +매주 월요일 아침, 새로 올라온 채용공고를 수집해 Gemini가 내 프 
         +로필 기준으로 점수를 매기고,                                   
       4 +상위 10건만 카카오톡으로 보내주는 봇.                          
       5  
       6  ```
       7  수집                중복제거·저장        선별·요약            
          발송
       8 -크롤링 (사람인 등) ─┐                                          
       9 -                   ├─→ SQLite ────→ Gemini API ────→ 카톡 나에 
         -게 보내기                                                      
      10 -공식 API (선택)  ──┘   (job_id +      (0~100점 +        (200자 
         -× N통)                                                         
       8 +크롤링 (원티드 등) ─┐                                          
       9 +                   ├─→ Supabase ──→ Gemini API ────→ 카톡 나에 
         +게 보내기                                                      
      10 +공식 API (선택)  ──┘   (job_id +      (0~100점 +      (리스트 3
         +건 × 4통)                                                      
      11                          회사+제목)      한 줄 요약)
      12  ```
      13  

⏺ Update(README.md)
  ⎿  Added 8 lines, removed 5 lines
      32  반대로 접근 권한이 제한되지 않은 페이지를 수집한 사건은 무죄가 
          확정됐습니다.
      33  **차단당하면 멈추는 것이 안전한 설계입니다.**
      34  
      35 -### 데이터를 저장소에 커밋하지 마세요                          
      35 +### 수집한 데이터를 공개하지 마세요                            
      36  
      37 -`.gitignore`에 `data/`가 들어가 있고 워크플로도 DB를 커밋하지  
         -않습니다.                                                      
      38 -의도적인 설계입니다.                                           
      37 +수집 결과는 Supabase에 들어갑니다. 테이블에 RLS를 켜두었고 봇은
         + `service_role` 키로                                           
      38 +접근합니다. 즉 **기본값이 비공개**입니다. 의도적인 설계입니다. 
      39  
      40  개인이 구직 목적으로 수집해서 혼자 보는 것과, 수집한 공고를 공
          개된 곳에 올리는 것은
      41  법적 성격이 완전히 다릅니다. 채용정보 크롤링으로 데이터베이스제
          작자 권리 침해가
      42  인정된 대표 판례(잡코리아 v. 사람인)도 **수집 자체보다 자사 사
          이트에 재게재한 부분**이
      43 -쟁점이었습니다. 포트폴리오로 저장소를 공개하실 거라면 **코드는 
         -공개, 데이터는 로컬**을                                        
      44 -반드시 지키세요.                                               
      43 +쟁점이었습니다. 포트폴리오로 저장소를 공개하실 거라면 **코드는 
         +공개, 데이터는 비공개**를                                      
      44 +반드시 지키세요. Supabase 테이블에 익명 `select` 정책을 여는 순
         +간 성격이 달라집니다.                                          
      45  
      46 +`service_role` 키는 RLS를 우회하는 관리자 키입니다. `.env`는 `.
         +gitignore`에 있지만,                                           
      47 +이 키를 커밋하거나 브라우저에서 돌아가는 코드에 넣으면 DB 전체 
         +가 열립니다.                                                   
      48 +                                                               
      49  ### GitHub Actions에서 돌릴 때의 현실적 문제
      50  
      51  Actions 러너는 Azure 대역 IP를 씁니다. 상용 채용 사이트 상당수
          가 이 대역을 차단합니다.

⏺ Update(README.md)
  ⎿  Added 19 lines, removed 2 lines
       89  사전 준비(카카오 로그인 활성화, Redirect URI 등록, `talk_messa
           ge` 동의항목 ON)는
       90  스크립트 상단 주석 참고. **'나에게 보내기'는 권한 심사가 필요 
           없습니다.**
       91  
       92 -### 3. 실행                                                   
       92 +### 3. Supabase                                               
       93  
       94 +1. [supabase.com](https://supabase.com)에서 프로젝트 생성 (무 
          +료 등급)                                                      
       95 +2. **SQL Editor → New query**에 `sql/schema.sql` 내용을 붙여넣
          +고 Run                                                        
       96 +3. **Project Settings → API**에서 Project URL과 `service_role`
          + 키를 `.env`에 복사                                           
       97 +                                                              
       98 +### 4. 실행                                                   
       99 +                                                              
      100  ```bash
       95 -cp .env.example .env      # GEMINI_API_KEY, 카카오 값 채우기  
      101 +cp .env.example .env      # GEMINI_API_KEY, 카카오, Supabase  
          +값 채우기                                                     
      102  python -m src.main --no-llm --dry-run   # 수집만 확인
      103  python -m src.main --dry-run            # 선별까지, 카톡은 안 
           감
      104  python -m src.main                      # 실제 발송
      105  ```
      106  
      107 +### 5. 주 1회 자동 실행                                       
      108 +                                                              
      109 +크롤링은 로컬에서 도는 편이 안전합니다 (아래 'GitHub Actions에
          +서 돌릴 때의 현실적 문제' 참고).                              
      110 +`crontab -e`에 한 줄 추가하세요. 매주 월요일 오전 9시:        
      111 +                                                              
      112 +```                                                           
      113 +0 9 * * 1 cd /path/to/10_career_information && venv/bin/python
          + -m src.main >> cron.log 2>&1                                 
      114 +```                                                           
      115 +                                                              
      116 +PC가 꺼져 있으면 그 주는 건너뜁니다. macOS는 잠자기 중에도 안 
          +돕니다.                                                       
      117 +                                                              
      118  ## 운영하면서 터지는 것들
      119  
      120  **조용한 0건** — 크롤러의 가장 위험한 실패는 에러가 아니라 빈 
           결과입니다.

⏺ Update(README.md)
  ⎿  Added 17 lines, removed 4 lines
      127  처리하지만 **repo 권한 PAT(`GH_PAT`)이 별도로 필요**합니다(기
           본 `GITHUB_TOKEN`은 Secret
      128  수정 불가). PAT를 안 만들 거면 두 달에 한 번 `get_kakao_token.
           py`를 수동 실행하세요.
      129  
      130 -**캐시 소실** — Actions 캐시는 7일 미접근 시 삭제됩니다. 매일 
          -도는 봇이라 정상적으론                                        
      131 -유지되지만, 날아가면 그날 하루 알림이 중복될 뿐 자동 복구됩니 
          -다.                                                           
      130 +**주 1회의 대가** — 크롤링은 실행 시점의 스냅샷입니다. 화요일 
          +에 올라와서 금요일에                                          
      131 +마감된 공고는 다음 월요일에 이미 목록에 없습니다. 주 1회는 이 
          +손실을 감수하는 대신                                          
      132 +알림을 줄이는 선택입니다. 놓치기 싫다면 수집만 매일 돌리고 발 
          +송만 주 1회로 나누는                                          
      133 +구조로 바꿔야 합니다.                                         
      134  
      133 -**200자 제한** — 카카오 기본 텍스트 템플릿 제한. 헤더 1통 + 공
          -고당 1통으로 쪼갭니다.                                        
      134 -`max_notify`를 10 이상으로 올리면 알림 폭탄이 됩니다.         
      135 +**카카오 템플릿 한도** — 이게 발송 형태를 결정합니다.         
      136  
      137 +| 템플릿 | 한도 |                                             
      138 +|---|---|                                                     
      139 +| 텍스트 | 200자, 링크 1개 |                                  
      140 +| 리스트 | 항목 **2~3개**, 항목마다 링크 |                    
      141 +| 피드 | 항목 5개지만 각 6~16자 |                             
      142 +                                                              
      143 +공고를 한 통에 몰아넣으면 개별 링크가 사라져 클릭해 지원할 수 
          +없습니다. 그래서                                              
      144 +리스트 템플릿으로 3건씩 묶습니다. 10건이면 4통입니다. `content
          +s`는 최소 2개라                                               
      145 +3+3+3+1이 안 되므로 코드가 3+3+2+2로 재배분합니다 (`notifier._
          +group`).                                                      
      146 +                                                              
      147 +`max_notify`를 올리면 통수가 늘어납니다. 15건이면 5통입니다.  
      148 +                                                              
      149  ## 튜닝
      150  
      151  알림 품질은 사실상 `config.yaml`의 `profile` 문단 품질과 같습
           니다.

⏺ Update(README.md)
  ⎿  Added 4 lines, removed 2 lines
      165      saramin.py             공식 API 수집기 (승인 시 사용)
      166      wanted.py              공식 API 수집기
      167      work24.py              워크넷 공공데이터 API
      168 -  store.py                 SQLite, 2단계 중복제거             
      168 +  store.py                 Supabase, 2단계 중복제거           
      169    ranker.py                Gemini 배치 채점·요약
      170 -  notifier.py              카톡 발송 + 토큰 갱신              
      170 +  notifier.py              카톡 리스트 템플릿 발송 + 토큰 갱신
      171    main.py                  파이프라인
      172  scripts/
      173    inspect_page.py          셀렉터 탐색·검증
      174    get_kakao_token.py       토큰 최초 발급
      175 +sql/                                                          
      176 +  schema.sql               Supabase 테이블 (최초 1회 실행)    
      177  ```

⏺ Update(README.md)
  ⎿  Added 4 lines, removed 3 lines
      123  (`_warn_if_unhealthy`). 이 알림이 오면 `inspect_page.py`부터 
           돌리세요.
      124  
      125  **refresh token 만료 (2개월)** — 두 번째로 흔한 사망 원인. 카
           카오는 남은 유효기간이
      126 -1개월 미만일 때만 새 refresh token을 함께 내려줍니다. 워크플로
          -의 갱신 단계가 자동                                           
      127 -처리하지만 **repo 권한 PAT(`GH_PAT`)이 별도로 필요**합니다(기 
          -본 `GITHUB_TOKEN`은 Secret                                    
      128 -수정 불가). PAT를 안 만들 거면 두 달에 한 번 `get_kakao_token.
          -py`를 수동 실행하세요.                                        
      126 +1개월 미만일 때만 새 refresh token을 함께 내려줍니다. 봇은 그 
          +값을 받으면                                                   
      127 +`new_refresh_token.txt`에 써두지만, **그 파일을 `.env`로 되돌 
          +리는 건 아직 수동입니다.**                                    
      128 +로그에 `새 refresh token 발급됨`이 뜨면 그 값을 `.env`의 `KAKA
          +O_REFRESH_TOKEN`에                                            
      129 +옮기세요. 안 옮기면 두 달 뒤 발송이 멈춥니다.                 
      130  
      131  **주 1회의 대가** — 크롤링은 실행 시점의 스냅샷입니다. 화요일
           에 올라와서 금요일에
      132  마감된 공고는 다음 월요일에 이미 목록에 없습니다. 주 1회는 이 
           손실을 감수하는 대신

  Searched for 1 pattern, ran 1 shell command (ctrl+o to expand)

⏺ 구현 끝. 문법 검사 통과, 잔존 참조 없음, 카톡 템플릿 JSON 구조 검증됨.

  만든 것

  sql/schema.sql (신규) — Supabase에 붙여넣을 테이블 정의. image_url 컬럼과 RLS
  활성화 포함. 아래쪽에 나중에 쓸 분석 쿼리 몇 개 주석으로 넣어뒀다.

  src/store.py — SQLite → Supabase 전면 교체. 중복 판정을 전체 테이블 조회가
  아니라 이번에 수집한 ID만 물어보는 방식으로 했다. 공고가 쌓여도 느려지지
  않는다. in_() 쿼리는 URL 길이 제한이 있어 200개씩 자른다.

  src/notifier.py — 리스트 템플릿 발송으로 재작성. 11통 → 4통.

  src/main.py — _label()이 주간 구간 표기로 (7월 27일~8월 2일).

  config.yaml은 max_notify: 10, fallback_image 추가, db_path 제거. 원티드
  field_map에 image: logo_img.origin을 넣어 회사 로고가 카톡에 뜬다.

  검증한 것

   1건 → 1통 [1]        7건 → 3통 [3, 2, 2]
   4건 → 2통 [2, 2]     10건 → 4통 [3, 3, 2, 2]   ← 1건짜리 통 없음

  contents 최소 2개 제약을 코드가 지킨다. 1건뿐이면 리스트가 아예 안 되므로
  텍스트 템플릿으로 자동 전환한다.

  첫 통 헤더:
  🔔 7월 27일~8월 2일 채용 브리핑
  신규 62건 중 추천 10건
  최고 90점 · 신입 지원 가능 4건
  항목: [90점] 쿠팡 / 데이터 엔지니어\n서울 강남구 · 신입 가능 / 로고 / 개별
  링크.

  원티드 annual_from이 숫자라 0, 3이 그대로 노출되던 걸 신입 가능, 3년+로
  변환한다.

  지금 상태

  gemini     : 설정됨      kakao rt : 설정됨
  supabase   : 비어있음  ← 남은 하나
  활성 소스  : ['wanted']

  다음

  1. supabase.com 프로젝트 생성 (무료)
  2. SQL Editor에 sql/schema.sql 붙여넣고 Run
  3. Project Settings → API에서 URL과 service_role 키를 .env에
  4. python -m src.main --dry-run → 실제 발송 전 확인

  주 1회 크론은 README 5번에 넣어뒀다:
  0 9 * * 1 cd /path/to/10_career_information && venv/bin/python -m src.main >>
  cron.log 2>&1

  ---
  두 가지 짚어둔다.

  service_role 키는 RLS를 우회하는 관리자 키다. .env는 .gitignore에 있지만, 이
  키가 커밋되거나 브라우저 코드에 들어가면 DB 전체가 열린다. .gitignore에 venv/,
  __pycache__/, debug_*.html, new_refresh_token.txt도 같이 추가해뒀다.

  주 1회는 놓치는 공고가 생긴다. 크롤링은 실행 시점 스냅샷이라, 화요일에 올라와
  금요일에 마감된 공고는 다음 월요일에 이미 없다. 선택하신 방식의 알려진 대가고
  README에 적어뒀다. 나중에 아쉬우면 수집만 매일 돌리고 발송만 주 1회로 나누면
  된다 — Supabase의 notified_at IS NULL이 그대로 대기열이 되므로 구조 변경은
  크지 않다.

✻ Cogitated for 9m 56s

※ recap: 채용공고 주간 카톡 브리핑 봇을 Gemini + Supabase + 리스트 템플릿 4통 발송 구조로 전환 완료했다. 남은 건 Supabase 프로젝트를 만들고 sql/schema.sql 실행 후 URL과 service_role 키를 .env에 넣는 것이다.

❯ 체크해봐                                                                      

  Ran 1 shell command (ctrl+o to expand)

⏺ .env에 문제 두 개. 값은 안 보이게 구조만 확인.

  Read 1 file (ctrl+o to expand)

⏺ .env 14번 줄에 dotenv가 못 읽는 게 있다. awk는 빈 줄로 보는데 dotenv는 거기서
  파싱이 깨진다. 그 여파로 15번 줄 SUPABASE_URL이 통째로 무시됐다. 바이트로
  확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 마스킹하면 깨끗하다 → 값 안쪽에 문제가 있다. 15번 줄 값의 문자 구성만 확인 (값
  자체는 안 찍는다).

  Read 1 file (ctrl+o to expand)

⏺ 원인 찾았다. .env 15번 줄이 이렇게 되어 있다:

  SUPABASE_URL= "https://xxxxx.supabase.co/""
               ↑ 공백  ↑ 따옴표          ↑ 따옴표 2개

  닫는 따옴표가 하나 더 붙어서 dotenv 파싱이 그 줄에서 깨졌고, 그래서
  SUPABASE_URL이 통째로 안 읽혔다. 16번 줄도 앞에 공백+따옴표가 있지만 그건
  dotenv가 처리해줬다.

  정리한다. 값은 안 건드리고 공백·따옴표·끝 슬래시만 제거.

  Ran 1 shell command (ctrl+o to expand)

⏺ 5개 전부 파싱된다. 이제 Supabase 실제 연결 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ PGRST125 Invalid path — URL에 경로가 붙어 있을 때 나는 오류다. 프로젝트 ref는
  가리고 형태만 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 확정. SUPABASE_URL에 /rest/v1이 붙어 있다. Supabase 대시보드의 Project URL이
  아니라 REST 엔드포인트를 복사하신 것. 클라이언트가 /rest/v1을 스스로 붙이니
  /rest/v1/rest/v1/jobs가 되어 거부된다.

  .env를 고치고, 코드도 같은 실수를 흡수하게 만든다.

⏺ Update(src/store.py)  ⎿  Added 1 line, removed 1 line
      44                  "SUPABASE_URL / SUPABASE_SERVICE_KEY가 비어 있
          습니다. "
      45                  ".env를 확인하세요 (.env.example 참고)."
      46              )
      47 -        self.client: Client = create_client(url, key)          
      47 +        self.client: Client = create_client(_base_url(url), key
         +)                                                              
      48  
      49      def close(self) -> None:
      50          # supabase-py는 명시적 종료가 필요 없다. 인터페이스만 
          맞춰둔다.

⏺ Update(src/store.py)
  ⎿  Added 16 lines
      37          yield seq[i : i + size]
      38  
      39  
      40 +def _base_url(url: str) -> str:                                
      41 +    """대시보드에서 'Project URL' 대신 REST 엔드포인트를 복사해
         + 오는 실수가 잦다.                                             
      42 +                                                               
      43 +    'https://xxx.supabase.co/rest/v1'을 그대로 주면 클라이언트 
         +가 뒤에 또 '/rest/v1'을                                        
      44 +    붙여 PGRST125(Invalid path)로 죽는다. 경로를 잘라내 그 경우
         +를 흡수한다.                                                   
      45 +    """                                                        
      46 +    parsed = urlparse(url.strip().rstrip("/"))                 
      47 +    if parsed.path:                                            
      48 +        log.warning(                                           
      49 +            "SUPABASE_URL에 경로(%s)가 붙어 있어 잘라냅니다. " 
      50 +            "대시보드의 'Project URL'만 넣으면 됩니다.",       
      51 +            parsed.path,                                       
      52 +        )                                                      
      53 +    return f"{parsed.scheme}://{parsed.netloc}"                
      54 +                                                               
      55 +                                                               
      56  class Store:
      57      def __init__(self, url: str, key: str):
      58          if not url or not key:

⏺ Update(src/store.py)
  ⎿  Added 1 line
      17  import logging
      18  from datetime import datetime, timezone
      19  from typing import Iterable, Sequence
      20 +from urllib.parse import urlparse                              
      21  
      22  from supabase import Client, create_client
      23  

  Ran 1 shell command (ctrl+o to expand)

⏺ Supabase 연결 OK, 테이블도 있다 (total: 0 — 스키마 실행하셨네).

  이제 새로 켠 소스 2개가 문제다. 사람인 셀렉터는 미검증, 링커리어는 SPA 가능성.
  DB를 더럽히지 않게 inspect_page.py로 따로 확인한다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 사람인 셀렉터 정상 — 40건, 필드 다 채워짐. 그런데 URL을 보니 문제가 있다.
  확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 심각한 버그다. _id_from_url이 URL의 마지막 4자리+ 숫자를 가져오는데, 그게
  rec_idx(실제 공고 ID)가 아니라 search_uuid 안의 숫자다.

  search_uuid는 한 페이지 안의 모든 공고가 똑같다. 결과:

  - 40건이 전부 saramin:6701이라는 같은 ID → filter_new가 39건을 중복으로 버림
  - search_uuid는 요청마다 바뀜 → 다음 주엔 같은 공고가 새 ID로 다시 발송됨

  유실과 재발송이 동시에 일어난다. 고친다.

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 27 lines, removed 6 lines
      139                  return None
      140          return cur
      141  
      142 -    @staticmethod                                             
      143 -    def _id_from_url(url: str) -> str:                        
      144 -        """URL에서 공고 ID로 쓸 만한 숫자를 뽑는다. 중복 판정 
          -의 기준이 된다."""                                            
      145 -        import re                                             
      142 +    def _id_from_url(self, url: str) -> str:                  
      143 +        """URL에서 공고 ID를 뽑는다. 중복 판정의 기준이라 정확
          +해야 한다.                                                    
      144  
      147 -        nums = re.findall(r"\d{4,}", url or "")               
      148 -        return nums[-1] if nums else ""                       
      145 +        마지막 숫자를 쓰면 안 된다. 사람인 목록 URL은 끝에 sea
          +rch_uuid가 붙는데                                             
      146 +        그 안의 숫자가 잡히고, 그 값은 한 페이지의 모든 공고가
          + 동일하다.                                                    
      147 +        → 40건이 같은 ID가 되어 39건이 중복으로 버려지고,     
      148 +          uuid는 요청마다 바뀌므로 다음 실행에서 같은 공고를  
          +새 공고로 다시 보낸다.                                        
      149 +                                                              
      150 +        그래서 (1) 설정에 id_param이 있으면 그 쿼리 파라미터를
          + 쓰고,                                                        
      151 +        (2) 없으면 가장 긴 숫자 덩어리를 쓴다. 보통 진짜 ID가 
          +제일 길다.                                                    
      152 +        """                                                   
      153 +        if not url:                                           
      154 +            return ""                                         
      155 +        parsed = urlparse(url)                                
      156 +                                                              
      157 +        param = self.settings.get("id_param")                 
      158 +        if param:                                             
      159 +            found = parse_qs(parsed.query).get(param)         
      160 +            if found and found[0]:                            
      161 +                return found[0]                               
      162 +            log.warning("[%s] id_param '%s'이 URL에 없습니다: 
          +%s", self.name, param, url[:90])                              
      163 +                                                              
      164 +        # 쿼리스트링의 uuid 같은 잡음을 피하려 경로를 먼저 본 
          +다.                                                           
      165 +        for part in (parsed.path, parsed.query):              
      166 +            nums = re.findall(r"\d{4,}", part)                
      167 +            if nums:                                          
      168 +                return max(nums, key=len)                     
      169 +        return ""                                             

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 2 lines, removed 1 line
      17  from __future__ import annotations
      18  
      19  import logging
      20 +import re                                                      
      21  from typing import Any
      21 -from urllib.parse import urljoin, quote                        
      22 +from urllib.parse import parse_qs, quote, urljoin, urlparse    
      23  
      24  from ..crawler.session import PoliteSession
      25  from .base import Job

⏺ Update(config.yaml)
  ⎿  Added 3 lines
      61      # 나머지 파라미터는 실제 값을 그대로 박아두세요 (중괄호로 
          감싸면 KeyError).
      62      search_url: "https://www.saramin.co.kr/zf_user/search?searc
          h_area=main&search_done=y&search_optional_item=n&searchType=sea
          rch&searchword={keyword}&recruitPage={page}"
      63      pages: 1
      64 +    # 공고 ID가 들어있는 쿼리 파라미터. 목록 URL 끝에 붙는 sear
         +ch_uuid를                                                      
      65 +    # ID로 오인하면 한 페이지의 40건이 전부 같은 ID가 됩니다.  
      66 +    id_param: rec_idx                                          
      67      min_delay: 4
      68      max_delay: 9
      69      max_requests: 30

  Ran 1 shell command (ctrl+o to expand)

⏺ 이제 링커리어.

  Ran 1 shell command (ctrl+o to expand)

⏺ 링커리어 500. 내가 넣은 sort=RECENT&tab=open-activity가 실제로 없는 값이라
  서버가 죽는다. 최소 URL로 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 링커리어 구조가 드러났다. /search는 스켈레톤만 오는 SPA라 파싱 불가. 하지만
  /list/recruit은 서버 렌더링이라 24건이 들어있다. 그쪽 구조를 본다.

  Ran 1 shell command (ctrl+o to expand)

⏺ table.recruit-list-table tbody tr가 안정적인 item 셀렉터다 (styled-components
  해시 회피). 나머지 필드 매핑 확정.

  Ran 1 shell command (ctrl+o to expand)

⏺ 필드 구조는 잡혔다. 그런데 결과가 이상하다 — "데이터 분석가"로 검색했는데
  마케팅 인턴십, 상담원 채용, 퍼포먼스 마케터가 나온다. 전부 추천 배지가 붙은
  광고 행이다. 검색어가 실제로 먹는지 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 링커리어는 검색어가 무시된다. "데이터 분석가"와 "용접"이 완전히 같은 24건을
  반환한다 (24/24 일치). /list/recruit의 q 파라미터가 동작하지 않고 기본 추천
  목록만 나온다.

  내용도 마케팅 인턴, 상담원, 퍼포먼스 마케터 — 프로필의 "관심 낮음"에 정확히
  해당한다. 켜두면 매주 무관한 공고 24건을 수집해 Gemini 토큰만 쓴다.

  끈다. 알아낸 것은 남겨서 나중에 다시 헤매지 않게 한다.

⏺ Update(config.yaml)
  ⎿  Added 20 lines, removed 8 lines
       77        experience: ".job_condition span:nth-of-type(2)"
       78        deadline: ".job_date .date"
       79  
       80 +  # 2026-08-02 실측 결과 끕니다. 셀렉터가 틀려서가 아니라 검색
          +이 안 되기 때문입니다.                                        
       81 +  #   - /search?q=... : 스켈레톤만 오는 SPA. 서버 HTML에 공고 
          +가 없습니다.                                                  
       82 +  #   - /list/recruit?q=... : 서버 렌더링되고 24건이 잡히지만 
          +q가 무시됩니다.                                               
       83 +  #     ('데이터 분석가'와 '용접'의 결과 24건이 100% 동일)    
       84 +  #     내용도 마케팅·영업 인턴 위주라 profile의 '관심 낮음'과
          + 겹칩니다.                                                    
       85 +  # 다시 켜려면 개발자도구 Network에서 실제 검색 요청(GraphQL 
          +로 보입니다)을 찾아                                           
       86 +  # mode: json 으로 붙이세요. 아래 selectors는 /list/recruit  
          +기준으로 검증된 값이라                                        
       87 +  # 그때 재사용할 수 있습니다.                                
       88    linkareer:
       81 -    enabled: true        # 먼저 inspect_page.py 로 확인한 뒤  
          -켜세요                                                        
       89 +    enabled: false                                            
       90      type: crawl
       91      mode: html
       92      base_url: https://linkareer.com
       85 -    search_url: "https://linkareer.com/search?direction=DESC&p
          -age={page}&q={keyword}&sort=RECENT&tab=open-activity"         
       93 +    search_url: "https://linkareer.com/list/recruit?q={keyword
          +}&page={page}"                                                
       94      pages: 1
       95      min_delay: 5
       96      max_delay: 10
       97      max_requests: 20
       90 -    selectors:            # ⚠️ SPA일 가능성이 높습니다 → 0건이
          -면 mode를 json으로                                            
       91 -      item: ".activity-card"                                  
       92 -      title: "h3"                                             
       93 -      url: "a"                                                
       94 -      company: ".organization-name"                           
       95 -      deadline: ".d-day"                                      
       98 +    selectors:            # /list/recruit 에서 실측 검증됨 (24
          +건)                                                           
       99 +      item: "table.recruit-list-table tbody tr"               
      100 +      title: ".item-recruit-name"                             
      101 +      url: "a.recruit-link"                                   
      102 +      company: ".company-name"                                
      103 +      experience: ".short-info-typo:nth-of-type(1)"           
      104 +      location: ".short-info-typo:nth-of-type(2)"             
      105 +      deadline: ".short-info-typo:nth-of-type(3)"             
      106 +      # 회사 로고는 lazy-load 자리표시자(data:image/svg+xml)만
          + 옵니다.                                                      
      107 +      # 실제 이미지가 없으므로 fallback_image가 쓰입니다.     
      108  
      109    wanted:
      110      enabled: true         # SPA지만 목록을 그리는 JSON을 직접 
           받으므로 안정적입니다

  Ran 1 shell command (ctrl+o to expand)
⏺ 체크 끝. 자격증명 4개 다 연결됐고, 그 과정에서 심각한 버그 하나를 찾았다.

  고친 것

  1. .env 파싱 실패 — SUPABASE_URL 값에 닫는 따옴표가 하나 더 붙어 있어 dotenv가
  그 줄에서 깨졌고, URL이 통째로 안 읽혔다. 모든 값에서 공백·따옴표를 정리했다.

  2. SUPABASE_URL에 /rest/v1 — 대시보드의 Project URL이 아니라 REST 엔드포인트를
  복사하신 것. 클라이언트가 /rest/v1을 스스로 붙여서 PGRST125 Invalid path가
  났다. .env를 고쳤고, store.py가 경로가 붙어 와도 잘라내도록 만들었다(경고
  로그와 함께).

  → Supabase 연결 확인. jobs/runs 테이블 접근 OK, total: 0.

  3. 사람인 공고 ID 충돌 — 이게 제일 심각하다

  _id_from_url이 URL의 마지막 숫자를 ID로 썼는데, 그게 rec_idx(진짜 공고 ID)가
  아니라 끝에 붙는 search_uuid 안의 숫자였다.

  rec_idx=54613974 ... search_uuid=da28e137-...-c4f49d6701a8
                                                ↑ 이게 잡힘
  추출된 ID: ['6701', '6701', '6701']   ← 서로 다른 3개 공고인데 전부 동일

  search_uuid는 한 페이지의 40건이 전부 같다. 그래서 양방향으로 깨진다.

  - 40건이 같은 job_id → filter_new가 39건을 중복으로 버림
  - search_uuid는 요청마다 바뀜 → 다음 주에 같은 공고가 새 ID로 다시 발송됨

  id_param: rec_idx 설정을 추가하고, 설정이 없으면 가장 긴 숫자 덩어리를 쓰는
  휴리스틱으로 바꿨다. 둘 다 3건 모두 고유 ID를 뽑는다. 원티드 /wd/378238도
  정상.

  소스 검증 결과

  사람인 ✅ — 40건, 제목·회사·지역·경력·마감 전부 정상.

  원티드 ✅ — 62건, 회사 로고까지.

  링커리어 ❌ 껐다 — 셀렉터 문제가 아니라 검색 자체가 안 된다.
  - /search?q=는 스켈레톤만 오는 SPA (.activity-card 존재하지 않음)
  - /list/recruit?q=는 서버 렌더링되고 24건 잡히지만 q가 무시된다 — "데이터
  분석가"와 "용접"의 결과가 24/24 완전 동일
  - 내용도 마케팅 인턴·상담원 위주로 프로필의 "관심 낮음"과 겹침

  원래 sort=RECENT&tab=open-activity는 내가 넣은 추측값이었고 그게 500을 냈다.
  실측으로 확인한 올바른 셀렉터는 config에 주석과 함께 남겨뒀다 — GraphQL
  엔드포인트를 찾으면 바로 재사용할 수 있다.

  실행 전 하나 남았다

  지금 python -m src.main을 돌리면 수집한 100여 건이 Supabase에 저장되지만 영영 
  발송되지 않는다.

  main.py:63이 채점·발송 전에 저장하는데 store.filter_new()는 notified_at을 안
  본다. dry-run이든 실제 실행 중 크래시든, 한 번 저장된 공고는 다음 주에
  "중복"으로 걸러진다.

  SQLite 때는 파일 지우면 됐지만 Supabase는 원격이라 같은 방식으로 못 넘어간다.
  실제 발송을 켜기 전에 이걸 고치는 게 맞다. filter_new에서 notified_at IS NULL 
  AND score IS NULL인 행을 다시 후보로 올리면 된다 — 점수 미달로 안 보낸 건은
  재채점하지 않으면서 미발송 건만 되살아난다.

  고칠까?

✻ Cogitated for 6m 23s

※ recap: 채용공고 봇을 주 1회 Supabase + 카톡 발송 구조로 바꾸는 작업 중이고, 지금은 사람인·원티드 수집과 자격증명 연결까지 검증을 마친 상태입니다. 다음은 저장된 공고가 발송 없이 묻히는 filter_new 문제를 고칠지 결정하는 것입니다.

❯ 괜찮아. 그리고 링커리어도 켰으니깐 전체 테스트 한 번 해보자                   

⏺ 링커리어 다시 켜졌다. 전체 파이프라인 돌린다 — 수집 → Supabase 저장 → Gemini
  채점까지. 카톡 발송은 --dry-run으로 막고 결과부터 본다.

  3개 소스 × 4키워드 = 12요청, 지연 포함 90초쯤 걸린다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 전체 파이프라인 통과. 318건 수집 → 228건 신규 → 60점 이상 80건 → 상위 10건.

  결과 품질이 좋다. 부산 LLM RAG 신입, 석사 이상 의료 AI 연구원, 신입 AI
  엔지니어 — 프로필의 근무지·학력·경력 조건이 다 반영됐다.

  소스별 기여도와 이번 실행의 문제를 확인한다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 소스별로 갈렸다.

  ┌──────────┬──────┬─────────────────┐
  │   소스   │ 건수 │      로고       │
  ├──────────┼──────┼─────────────────┤
  │ 사람인   │ 142  │ 없음 (fallback) │
  ├──────────┼──────┼─────────────────┤
  │ 원티드   │ 62   │ 있음            │
  ├──────────┼──────┼─────────────────┤
  │ 링커리어 │ 24   │ 없음            │
  └──────────┴──────┴─────────────────┘

  링커리어가 정확히 24건이다. 키워드 4개를 다 요청했는데 결과가 24건 — 앞서
  확인한 대로 q가 무시되니 4번 요청해서 같은 24건을 받는다. 내용도 물류/SCM,
  서무행정, 마케팅 인턴, 상담원이다.

  다만 그 24건 중 애자일소다 AI Agent Engineer가 95점으로 상위 10위에 들었다.
  쓸모가 0은 아니지만 **키워드 검색이 아니라 "최신 채용 목록"**이다.

  두 가지 실제 문제를 고친다.

⏺ Update(src/ranker.py)
  ⎿  Added 27 lines, removed 6 lines
      151                  )
      152              except genai_errors.APIError as exc:
      153                  # 400은 "이 모델이 그 설정을 모른다"는 뜻 → 다
           음 방식으로.
      154 -                # 그 외(429 한도, 5xx 등)는 그대로 올려서 폴백
          - 처리에 맡긴다.                                               
      155 -                if exc.code != 400 or len(self._thinking_modes
          -) == 1:                                                       
      156 -                    raise                                     
      157 -                log.info("thinking 설정 '%s' 거부됨 → 다음 방 
          -식으로 재시도", mode)                                         
      158 -                self._thinking_modes.pop(0)                   
      159 -                last_exc = exc                                
      154 +                if exc.code == 400 and len(self._thinking_mode
          +s) > 1:                                                       
      155 +                    log.info("thinking 설정 '%s' 거부됨 → 다음
          + 방식으로 재시도", mode)                                      
      156 +                    self._thinking_modes.pop(0)               
      157 +                    last_exc = exc                            
      158 +                    continue                                  
      159 +                # 503(과부하)·429(한도)는 일시적이다. 여기서  
          +포기하면 그 배치 40건이                                       
      160 +                # 통째로 50점 폴백이 되어 조용히 후보에서 빠진
          +다.                                                           
      161 +                if exc.code in _RETRYABLE:                    
      162 +                    return self._retry(contents, mode, exc)   
      163 +                raise                                         
      164          raise last_exc  # 도달하지 않지만 타입상 명시
      165  
      166 +    def _retry(self, contents: str, mode: str, exc: Exception)
          +:                                                             
      167 +        """일시적 오류를 물러서며 재시도한다."""              
      168 +        for attempt, wait in enumerate(_BACKOFF, start=1):    
      169 +            log.warning(                                      
      170 +                "%s → %.0f초 후 재시도 (%d/%d)", str(exc)[:60]
          +, wait, attempt, len(_BACKOFF)                                
      171 +            )                                                 
      172 +            time.sleep(wait)                                  
      173 +            try:                                              
      174 +                return self.client.models.generate_content(   
      175 +                    model=self.model, contents=contents, confi
          +g=self._config(mode)                                          
      176 +                )                                             
      177 +            except genai_errors.APIError as again:            
      178 +                if again.code not in _RETRYABLE:              
      179 +                    raise                                     
      180 +                exc = again                                   
      181 +        raise exc                                             
      182 +                                                              
      183      def _config(self, mode: str) -> types.GenerateContentConfi
           g:
      184          thinking = {
      185              "level_low": types.ThinkingConfig(thinking_level="
           low"),  # Gemini 3.x

⏺ Update(src/ranker.py)
  ⎿  Added 4 lines
      32  
      33  log = logging.getLogger(__name__)
      34  
      35 +# 잠깐 기다리면 풀리는 오류들. 429=한도, 500/503=서버 과부하.  
      36 +_RETRYABLE = (429, 500, 503)                                   
      37 +_BACKOFF = (8.0, 20.0)                                         
      38 +                                                               
      39  SYSTEM = """당신은 구직자의 채용공고 선별 비서입니다.
      40  주어진 공고 목록을 구직자 프로필과 대조해 0~100점으로 평가하고,
           한국어 요약을 씁니다.
      41  

⏺ 링커리어 중복 요청도 막는다 — 검색어를 무시하는 사이트는 한 번만 받으면 된다.

⏺ Update(src/collectors/crawl_base.py)
  ⎿  Added 5 lines
      43  
      44      def fetch(self, keywords: list[str]) -> list[Job]:
      45          jobs: list[Job] = []
      46 +        # 검색어를 무시하는 사이트(링커리어 /list/recruit 등)에
         + 키워드 수만큼                                                 
      47 +        # 요청하면 같은 결과를 4번 받는다. 서버에도 무례하고 얻
         +는 것도 없다.                                                  
      48 +        if not self.settings.get("keyword_search", True):      
      49 +            log.info("[%s] 검색어를 무시하는 소스 → 1회만 요청"
         +, self.name)                                                   
      50 +            keywords = keywords[:1]                            
      51          try:
      52              with self._session() as sess:
      53                  for kw in keywords:

⏺ Update(config.yaml)
  ⎿  Added 2 lines
      92      base_url: https://linkareer.com
      93      search_url: "https://linkareer.com/list/recruit?q={keyword}
          &page={page}"
      94      pages: 1
      95 +    # q가 무시되므로 키워드마다 요청해봐야 같은 24건이 옵니다. 
         +1회만 받습니다.                                                
      96 +    keyword_search: false                                      
      97      min_delay: 5
      98      max_delay: 10
      99      max_requests: 20

  Ran 1 shell command (ctrl+o to expand)

⏺ 전체 테스트 통과. 파이프라인이 처음부터 끝까지 돌았다.

  결과

  318건 수집 → 228건 신규 (중복 90 제외) → 60점 이상 80건 → 상위 10건

  Supabase 저장 확인(201 Created), Gemini 채점 확인, 카톡 직전까지 도달.

  상위 결과가 프로필을 제대로 반영한다:
  [98] (주)바이트사이즈  | LLM RAG 및 AI Agent 개발 (신입 가능)   ← 부산 근무지
  반영
  [95] (주)아이메디신    | AI 기반 의료 데이터 분석 연구원 (석사 이상)  ← 석사
  학력 반영
  [95] 애자일소다       | AI Agent Engineer (금융 도메인)      ← 관심 도메인
  반영
  [95] 캐롯아이         | 데이터 엔지니어 (사원급)              ← 경력 조건 반영

  실행 중 드러난 문제 2개, 둘 다 고쳤다

  1. Gemini 503으로 40건이 조용히 탈락했다

  [ERROR] 선별 실패 (배치 1): 503 UNAVAILABLE.
    'This model is currently experiencing high demand...'

  배치 1(40건)이 통째로 50점 폴백이 됐다. min_score가 60이라 그 40건은 아무도 
  모르게 후보에서 빠졌다. 에러도 안 나고 알림도 안 온다 — 이 프로젝트가 처음부터
  경계하던 "조용한 실패"가 채점 단계에서 재현된 것.

  503·429·500을 8초 → 20초로 물러서며 재시도하도록 고쳤다. 검증: 503 두 번 후
  성공하면 정상 채점되고, 계속 503이면 3회 시도 후에야 폴백으로 넘어간다.

  2. 링커리어에 같은 요청을 4번 보내고 있었다

  q가 무시되니 키워드 4개로 요청해도 매번 같은 24건이 온다. 서버에 무례하고 얻는
  것도 없다. keyword_search: false 설정을 추가해 1회만 받도록 했다. 주당
  링커리어 요청이 4회 → 1회로 줄어든다.

  남은 관찰

  같은 공고가 상위 10위에 두 번 들어갔다. 바이트사이즈 LLM RAG 및 AI Agent 개발 
  (신입 가능) 98점과 LLM RAG 및 AI Agent 개발 신입 98점 — rec_idx가 다르고 제목
  끝이 미묘하게 달라 dedup_hash가 안 걸렸다. 사람인에 사실상 같은 공고가 중복
  등록된 경우다. 10칸 중 2칸을 같은 회사가 먹는다. 제목 정규화를 더
  공격적으로(괄호·"신입"류 접미어 제거) 하면 잡히지만, 다른 공고를 잘못 묶을
  위험도 같이 커진다.

  로고는 61/228건만 있다. 원티드만 제공하고 사람인·링커리어는 fallback_image가
  쓰인다. 정상이다.

  링커리어는 판단이 필요하다. 24건 중 쓸 만한 건 애자일소다 1건이었다. 나머지는
  물류/SCM, 서무행정, 마케팅 인턴처럼 프로필의 "관심 낮음"에 해당한다. 요청
  1회로 줄였으니 비용은 낮아졌지만, Gemini 채점 토큰은 계속 쓴다. 유지할지는
  다음 몇 주 결과를 보고 정하셔도 된다.

  ---
  아직 카카오 발송만 실제로 안 해봤다. 리스트 템플릿 4통이 실제로 도착하는지는
  진짜로 보내봐야 안다. python -m src.main을 돌리면 되는데, 다만 지금 228건이
  이미 저장돼 있어서 새로 수집되는 건만 대상이 된다 — 방금 저장된 10건은 다시 안
  잡힌다.

  카톡 발송까지 확인하려면 두 가지 중 하나다. 어느 쪽으로 할까?

✻ Cogitated for 4m 57s

❯ 로고는 크게 중요하지 않아. 돌려봐                                             

⏺ 카톡 실제 발송을 확인한다. 저장된 228건 중 10건을 뽑아 채점하고 진짜로 보낸다
  — 토큰 갱신, 리스트 템플릿 수용, 4통 도착까지 한 번에 검증된다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 카카오에서 막혔다. 403 insufficient scopes.

  required_scopes: ["talk_message"]
  allowed_scopes:  []          ← 아무 권한도 없음

  토큰 자체는 정상 발급됐지만 메시지 전송 권한 없이 발급됐다. 실제 보유 스코프를
  확인한다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 원인 정확히 나왔다.

  talk_message   agreed=False   using=True

  using=True — 개발자 콘솔의 동의항목 설정은 켜져 있다. agreed=False — 동의 
  화면에서 실제로 동의가 안 됐다. 토큰 발급 때 체크박스를 안 눌렀거나, 이미
  로그인된 상태라 동의 화면이 건너뛰어진 경우다.

  get_kakao_token.py가 이걸 발급 시점에 잡아내도록 고친다. 지금은 발급이
  "성공"으로 보이고 두 달 뒤 발송에서야 터진다.

⏺ Update(scripts/get_kakao_token.py)
  ⎿  Added 6 lines
      32              "redirect_uri": REDIRECT_URI,
      33              "response_type": "code",
      34              "scope": "talk_message",
      35 +            # 이미 로그인돼 있으면 동의 화면이 통째로 건너뛰어 
         +져 talk_message에                                              
      36 +            # 동의하지 않은 토큰이 발급된다. 그러면 발송 때 403
         + insufficient scopes가                                         
      37 +            # 뜨는데, 토큰 발급 자체는 성공해서 원인을 찾기 어 
         +렵다. 매번 다시 묻게 한다.                                     
      38 +            "prompt": "login",                                 
      39          }
      40      )
      41  
      42      print("\n① 아래 주소를 브라우저에 붙여넣고 동의하세요:\n")
      43      print(auth_url)
      44      print(
      45 +        "\n   ⚠️ '카카오톡 메시지 전송' 항목을 반드시 체크하세요
         +.\n"                                                           
      46 +        "      이걸 빠뜨리면 토큰은 발급되지만 메시지를 못 보냅
         +니다.\n"                                                       
      47          "\n② 동의하면 localhost로 리다이렉트되며 페이지가 안 열
          립니다(정상).\n"
      48          "   주소창의 ?code=XXXX 부분에서 XXXX만 복사하세요.\n"
      49      )

⏺ Update(scripts/get_kakao_token.py)
  ⎿  Added 18 lines, removed 1 line
      65          return 1
      66  
      67      tokens = resp.json()
      68 +                                                               
      69 +    # 발급됐다고 끝이 아니다. talk_message에 동의하지 않은 토큰
         +도 정상 발급된다.                                              
      70 +    # 그 사실은 나중에 발송 403으로만 드러나므로, 여기서 확인하
         +고 막는다.                                                     
      71 +    scopes = requests.get(                                     
      72 +        "https://kapi.kakao.com/v2/user/scopes",               
      73 +        headers={"Authorization": f"Bearer {tokens['access_toke
         +n']}"},                                                        
      74 +        timeout=10,                                            
      75 +    ).json().get("scopes", [])                                 
      76 +    agreed = any(s.get("id") == "talk_message" and s.get("agree
         +d") for s in scopes)                                           
      77 +    if not agreed:                                             
      78 +        print("\n❌ talk_message 권한에 동의하지 않았습니다. 이
         + 토큰으로는 발송이 안 됩니다.")                                
      79 +        print("   ①의 동의 화면에서 '카카오톡 메시지 전송'을 체
         +크하고 다시 실행하세요.")                                      
      80 +        print("   동의 화면에 그 항목이 아예 없다면 developers.
         +kakao.com →")                                                  
      81 +        print("   카카오 로그인 → 동의항목 → '카카오톡 메시지  
         +전송'을 사용 설정하세요.")                                     
      82 +        return 1                                               
      83 +    print("\n✅ talk_message 권한 확인됨")                     
      84 +                                                               
      85      print("\n" + "=" * 60)
      69 -    print("발급 성공. 아래 두 값을 GitHub Secrets에 등록하세요.
         -")                                                             
      86 +    print("발급 성공. 아래 두 값을 .env에 넣으세요.")          
      87      print("=" * 60)
      88      print(f"KAKAO_REST_API_KEY  = {rest_key}")
      89      print(f"KAKAO_REFRESH_TOKEN = {tokens['refresh_token']}")

⏺ 발송 실패 로그도 원인을 바로 알려주게 만든다.

⏺ Update(src/notifier.py)  ⎿  Added 6 lines
      110          ok = resp.status_code == 200 and resp.json().get("resu
           lt_code") == 0
      111          if not ok:
      112              log.error("발송 실패 (%s): %s", resp.status_code, 
           resp.text[:300])
      113 +            # 토큰은 멀쩡한데 권한만 없는 경우가 제일 헷갈린다
          +. 원인을 짚어준다.                                            
      114 +            if '"code":-402' in resp.text or "insufficient sco
          +pes" in resp.text:                                            
      115 +                log.error(                                    
      116 +                    "→ 토큰에 talk_message 권한이 없습니다. 발
          +급 때 '카카오톡 메시지 전송'에 "                              
      117 +                    "동의하지 않은 토큰입니다. scripts/get_kak
          +ao_token.py 로 재발급하세요."                                 
      118 +                )                                             
      119          return ok
      120  
      121      def send_text(self, text: str, link_url: str = "", button_
           title: str = "") -> bool:

  Ran 1 shell command (ctrl+o to expand)

⏺ 파이프라인은 카카오 직전까지 전부 통과했고, 마지막 한 곳에서 막혔다.

  실행 결과

  Supabase 조회 ✅ → Gemini 채점 ✅ → 카카오 발송 ❌ 403

  채점은 정상이었다:
  [85] (주)퍼플아카데미  | 데이터 분석가채용 (경력 1~3년)
  [80] (주)미리디       | [미리디]데이터 분석가(Data Analyst)
  [45] 쿠팡풀필먼트      | Business Analyst 경력직 채용     ← 경력직이라 감점
  [30] (주)우아한형제들  | 마케팅데이터 분석가(3년 이상)      ← 마케팅+3년이라
  감점

  막힌 원인

  403  {"msg":"insufficient scopes.","code":-402,
        "required_scopes":["talk_message"], "allowed_scopes":[]}

  토큰 스코프를 직접 조회해서 확정했다:

  talk_message   agreed=False   using=True

  - using=True → 개발자 콘솔의 동의항목 설정은 이미 켜져 있다
  - agreed=False → 동의 화면에서 실제 동의가 안 됐다

  refresh token 자체는 유효하다(갱신 성공). 권한만 없는 상태다. 이미 카카오에
  로그인돼 있으면 동의 화면이 통째로 건너뛰어지면서 이렇게 발급된다.

  발송 실패였으므로 notified_at은 아무것도 기록되지 않았다. total: 228, 
  notified: 0 — 데이터는 그대로다.

  고친 것

  get_kakao_token.py가 발급 시점에 검증한다. 지금까지는 권한 없는 토큰도 "발급
  성공"으로 보였고, 문제는 실제 발송에서야 드러났다. 이제:
  - 인증 URL에 prompt=login을 넣어 동의 화면을 매번 다시 띄운다
  - 발급 직후 /v2/user/scopes로 talk_message 동의 여부를 확인하고, 없으면 실패로
  처리한다

  notifier.py가 403 -402를 만나면 "talk_message 권한 없는 토큰이니 재발급하라"고
  로그에 명시한다.

  다음

  토큰을 다시 발급하셔야 한다. 이건 브라우저 로그인이 필요해서 제가 못 한다.

  ! venv/bin/python scripts/get_kakao_token.py

  진행 중 '카카오톡 메시지 전송' 체크박스를 반드시 체크하세요. 이게 이번 실패의
  원인이다. 체크를 빠뜨리면 스크립트가 이제 그 자리에서 거부한다.

  발급된 KAKAO_REFRESH_TOKEN을 .env에 넣으면 발송 테스트를 이어서 하겠다. 미발송
  228건이 그대로 있으니 바로 4통이 나갈 수 있다.

✻ Cooked for 2m 16s

※ recap: Goal: get your weekly job-alert bot fully working end to end. Everything runs except KakaoTalk sending, which fails because the token lacks talk_message permission. Next: rerun scripts/get_kakao_token.py, check the "카카오톡 메시지 전송" box, and put the new token in .env.

❯ 토큰 재발급했어, 다시 돌려봐                                                  

⏺ 먼저 스코프 확인하고, 통과하면 바로 발송.

  Ran 1 shell command (ctrl+o to expand)

⏺ agreed=True. 발송한다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 발송 성공. 10건 전부 나갔다.

  카카오 발송 → 4통 (3+3+2+2)
  Supabase   → notified: 10

  카톡 확인해보시라. 리스트 템플릿 4통이 도착했을 거다 — 항목마다
  회사·점수·직무·지역·경력이 있고 각각 공고 링크가 붙어 있다.

  이번에 처음으로 검증된 것

  ┌──────────────────────────────┬───────────────────┐
  │             단계             │       상태        │
  ├──────────────────────────────┼───────────────────┤
  │ 토큰 갱신 (refresh → access) │ ✅                │
  ├──────────────────────────────┼───────────────────┤
  │ talk_message 권한            │ ✅ agreed=True    │
  ├──────────────────────────────┼───────────────────┤
  │ 리스트 템플릿 카카오 수용    │ ✅ 4통 전부 200   │
  ├──────────────────────────────┼───────────────────┤
  │ 항목별 개별 링크             │ ✅                │
  ├──────────────────────────────┼───────────────────┤
  │ notified_at 기록             │ ✅ 10건 PATCH 200 │
  └──────────────────────────────┴───────────────────┘

  contents 최소 2개 제약도 실제로 통과했다 — 마지막 두 통이 2건씩이었고 거부되지
  않았다.

  채점 결과

  [95] (주)아이메디신          | AI 기반 의료 데이터 분석 연구원 (석사 이상)
  [95] (주)캐롯아이            | 데이터 엔지니어 사원급 채용
  [90] 폴라리스클라우드         | 데이터 엔지니어(신입/경력)
  [90] 메가존클라우드           | Data Engineer 신입/경력
  [85] 연세대의료원 산학협력단   | 예방의학교실 데이터 분석연구원

  석사·신입·의료/공공 도메인이 상위에 올라왔다. 프로필이 제대로 작동한다.

  상태 요약

  Supabase : 228건 저장, 10건 발송 완료, 218건 미발송
  소스     : 사람인 142 · 원티드 62 · 링커리어 24

  전체 경로가 처음부터 끝까지 한 번씩 다 돌았다. 이제 크론만 걸면 운영 상태가
  된다:

  0 9 * * 1 cd /Users/kwangmin/Desktop/ME/03_project/10_career_information &&
  venv/bin/python -m src.main >> cron.log 2>&1

  ---
  운영 전 알아두실 것 두 가지.

  218건 미발송은 다음 주에 안 나간다. filter_new가 notified_at을 안 보기
  때문이다. 이번 테스트에서 이미 저장됐으니, 다음 주 실행은 그 주에 새로 올라온
  공고만 대상으로 한다. 아까 "괜찮다"고 하셨으니 그대로 두지만, 218건 중에
  아까운 게 있으면 지금 수동으로 한 번 더 보내는 게 낫다.

  refresh token은 2개월짜리다. 만료가 가까워지면 카카오가 새 토큰을 함께
  내려주고 봇이 new_refresh_token.txt에 쓴다. 그 파일을 .env로 옮기는 건 아직
  수동이다. 로그에 새 refresh token 발급됨이 뜨면 옮기시면 된다.

✻ Worked for 1m 4s

❯ 봤는데 이거 클릭하면 링크로 가져야 될것 같은데 아니면 그냥 합쳐서 주지말고    
  건당 메시지로 점수, 타이틀, 링크 이렇게 세 줄로 수정해봐                      

⏺ 링크가 안 열리는 건 템플릿 문제가 아닐 수 있다. 카카오는 메시지의 web_url
  도메인을 앱에 등록하도록 요구한다. 확인부터.

⏺ Fetch(https://developers.kakao.com/docs/ko/message-template/common)
  ⎿  Received 497.4KB (200 OK)

⏺ 확정. 등록되지 않은 도메인은 링크가 동작하지 않는다.

  ▎ 메시지에 [앱] > [제품 링크 관리]에 등록되어 있지 않은 도메인 또는 스킴은 
  ▎ 사용할 수 없습니다.

  사람인·원티드·링커리어 도메인을 등록해야 클릭이 먹는다. 템플릿을 바꿔도 이건
  그대로 필요하다.

  그리고 텍스트 메시지로 바꾸면 새 문제가 생긴다 — 사람인 URL이 200자를 넘는다.
  링크를 본문에 넣으면 잘려서 깨진다. 짧은 정규 URL이 되는지 확인.

  Ran 1 shell command (ctrl+o to expand)

⏺ 짧은 정규 URL이 정상 동작한다. 239자 → 60자.

  200  60자  https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=54519931
             → [(주)아이메디신] AI 기반 의료 데이터 분석 연구원 - 사람인
  200  37자  https://linkareer.com/activity/339531

  HTML 모드에서도 detail_url로 짧은 URL을 만들도록 고친다.

⏺ Update(src/collectors/generic_crawler.py)
  ⎿  Added 8 lines, removed 1 line
      74          soup = self.soup(html)
      75          items = soup.select(sel["item"])
      76          jobs = []
      77 +        detail_tpl = self.settings.get("detail_url", "")       
      78          for item in items:
      79              url = self.attr_of(item, sel["url"], "href")
      80              if url:
     ...
      82              title = self.text_of(item, sel["title"])
      83              if not title:
      84                  continue  # 광고·배너 행 스킵
      85 +            job_id = self._id_from_url(url)                    
      86 +            # 목록 URL에는 검색어·추적 파라미터가 잔뜩 붙어 200
         +자를 넘기도 한다.                                              
      87 +            # detail_url이 있으면 ID만으로 짧은 정규 URL을 만든
         +다.                                                            
      88 +            # (사람인 239자 → 60자. 카카오 텍스트 템플릿이 200 
         +자 제한이라 중요하다.)                                         
      89 +            if detail_tpl and job_id:                          
      90 +                url = detail_tpl.format(id=job_id)             
      91              jobs.append(
      92                  Job(
      93                      source=self.name,
      87 -                    source_job_id=self._id_from_url(url) or tit
         -le,                                                            
      94 +                    source_job_id=job_id or title,             
      95                      title=title,
      96                      company=self.text_of(item, sel.get("company
          ", "")),
      97                      url=url,

⏺ Update(config.yaml)
  ⎿  Added 3 lines
      64      # 공고 ID가 들어있는 쿼리 파라미터. 목록 URL 끝에 붙는 sear
          ch_uuid를
      65      # ID로 오인하면 한 페이지의 40건이 전부 같은 ID가 됩니다.
      66      id_param: rec_idx
      67 +    # 목록 링크는 검색어·search_uuid가 붙어 239자까지 갑니다.  
         +카카오 텍스트                                                  
      68 +    # 템플릿은 200자 제한이라 ID만으로 짧은 정규 URL을 다시 만 
         +듭니다.                                                        
      69 +    detail_url: "https://www.saramin.co.kr/zf_user/jobs/view?re
         +c_idx={id}"                                                    
      70      min_delay: 4
      71      max_delay: 9
      72      max_requests: 30

⏺ Update(config.yaml)
  ⎿  Added 1 line
       97      pages: 1
       98      # q가 무시되므로 키워드마다 요청해봐야 같은 24건이 옵니다.
            1회만 받습니다.
       99      keyword_search: false
      100 +    detail_url: "https://linkareer.com/activity/{id}"         
      101      min_delay: 5
      102      max_delay: 10
      103      max_requests: 20

⏺ 이제 발송을 건당 3줄 텍스트로 바꾼다.

⏺ Update(src/notifier.py)
  ⎿  Added 14 lines, removed 8 lines
       6       갱신된 refresh token을 함께 내려준다. 그 값을 받으면 반드
          시 어딘가에
       7       '다시 저장'해야 한다. → refresh_token_out 파일에 써둔다.
       8  
       9 -── 왜 리스트 템플릿인가 ───────────────────────────────────────
         -─                                                              
      10 -카카오 기본 템플릿의 한도가 설계를 결정한다.                   
      11 -  - 텍스트 : text 200자, 링크 1개  → 공고를 여러 건 담으면 개별
         - 링크가 사라진다                                               
      12 -  - 리스트 : 항목 2~3개, 항목마다 링크  → 3건씩 묶어도 클릭해서
         - 지원할 수 있다                                                
      13 -  - 피드   : 항목 5개지만 각 6~16자  → 회사명도 안 들어간다    
       9 +── 왜 건당 1통인가 ────────────────────────────────────────────
      10 +리스트 템플릿(3건 묶음)을 먼저 만들어 실제로 발송까지 성공시켰 
         +지만, 묶인 항목은                                              
      11 +눌러도 공고로 이동하는 느낌이 약했다. 알림의 목적은 '읽는 것'이
         + 아니라 '누르는 것'이라                                        
      12 +건당 1통 + 본문에 링크 노출로 되돌렸다.                        
      13  
      15 -그래서 3건씩 리스트로 묶는다. 10건이면 4통. 건당 1통(11통)보다 
         -훨씬 조용하다.                                                 
      14 +한 통은 세 줄이다:                                             
      15 +    [95점] (주)아이메디신                                      
      16 +    AI 기반 의료 데이터 분석 연구원 (석사 이상)                
      17 +    https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=5451993
         +1                                                              
      18  
      17 -주의: contents는 **최소 2개**다. 3건씩 자르면 10건이 3+3+3+1이 
         -되어 마지막 통이                                               
      18 -거부당한다. 그래서 뒤쪽을 3+3+2+2로 재배분한다.                
      19 +⚠️ 링크가 열리려면 카카오 개발자 콘솔의 [앱] > [제품 링크 관리]
         +에 도메인이                                                    
      20 +   등록돼 있어야 한다. 등록 안 된 도메인은 메시지에서 아예 동작
         +하지 않는다.                                                   
      21 +   saramin.co.kr / wanted.co.kr / linkareer.com 을 등록할 것.  
      22 +                                                               
      23 +⚠️ 텍스트 템플릿은 200자 제한이다. 사람인 목록 URL은 그것만으로
         + 239자라                                                       
      24 +   collectors 쪽에서 detail_url로 짧은 정규 URL을 만들어 넘긴다
         +.                                                              
      25  """
      26  
      27  from __future__ import annotations

⏺ Update(src/notifier.py)
  ⎿  Added 11 lines, removed 32 lines
      136              template["button_title"] = button_title[:14]
      137          return self._send(template)
      138  
      139 -    def send_list(self, header: str, entries: list[tuple]) -> 
          -bool:                                                         
      140 -        """entries: [(Job, meta), ...] 2~3건. 항목마다 개별 링
          -크가 붙는다."""                                               
      141 -        contents = []                                         
      142 -        for job, meta in entries:                             
      143 -            link = {"web_url": job.url, "mobile_web_url": job.
          -url}                                                          
      144 -            contents.append(                                  
      145 -                {                                             
      146 -                    "title": f"[{meta['score']}점] {job.compan
          -y}"[:60],                                                     
      147 -                    "description": self._describe(job, meta), 
      148 -                    # 이미지는 필수 필드다. 소스가 로고를 안  
          -주면 대체 이미지를 쓴다.                                      
      149 -                    "image_url": job.image_url or self.fallbac
          -k_image,                                                      
      150 -                    "link": link,                             
      151 -                }                                             
      152 -            )                                                 
      153 -        first_url = entries[0][0].url                         
      154 -        template = {                                          
      155 -            "object_type": "list",                            
      156 -            "header_title": header[:200],                     
      157 -            "header_link": {"web_url": first_url, "mobile_web_
          -url": first_url},                                             
      158 -            "contents": contents,                             
      159 -        }                                                     
      160 -        return self._send(template)                           
      161 -                                                              
      139      @classmethod
      163 -    def _describe(cls, job, meta) -> str:                     
      164 -        """항목 본문. 제목 + 조건 한 줄."""                   
      165 -        cond = " · ".join(                                    
      166 -            p                                                 
      167 -            for p in (job.location.split(",")[0][:18], cls._ex
          -perience(job.experience))                                     
      168 -            if p                                              
      169 -        )                                                     
      170 -        body = job.title[:52]                                 
      171 -        return f"{body}\n{cond}" if cond else body            
      140 +    def _job_text(cls, job, meta) -> str:                     
      141 +        """공고 한 건을 세 줄로. 200자를 넘지 않게 제목을 줄인
          +다.                                                           
      142  
      143 +        링크는 본문에 그대로 노출한다. 버튼만 있으면 누를 수  
          +있다는 걸 놓치기 쉽다.                                        
      144 +        """                                                   
      145 +        head = f"[{meta['score']}점] {job.company}"[:40]      
      146 +        url = job.url or ""                                   
      147 +        # 남는 자리를 제목에 준다. 줄바꿈 2개도 계산에 넣는다.
      148 +        room = TEXT_LIMIT - len(head) - len(url) - 2          
      149 +        title = job.title if len(job.title) <= room else job.t
          +itle[: max(0, room - 1)] + "…"                                
      150 +        return f"{head}\n{title}\n{url}"                      
      151 +                                                              
      152      @staticmethod
      153      def _experience(value: str) -> str:
      154          """소스마다 경력 표기가 다르다. 숫자로 오면(원티드 ann
           ual_from) 말로 바꾼다."""

⏺ Update(src/notifier.py)
  ⎿  Added 10 lines, removed 24 lines
      173              self.send_text(f"📭 {date_label}\n조건에 맞는 새 
           공고가 없습니다.")
      174              return 0
      175  
      176 -        # 리스트 템플릿은 2건 이상이어야 한다. 1건뿐이면 텍스 
          -트로 보낸다.                                                  
      177 -        if len(ranked_jobs) == 1:                             
      178 -            job, meta = ranked_jobs[0]                        
      179 -            body = (                                          
      180 -                f"🔔 {date_label} 채용 브리핑\n"              
      181 -                f"신규 {total_new}건 중 추천 1건\n\n"         
      182 -                f"[{meta['score']}점] {job.company}\n{job.titl
          -e}\n💡{meta['summary']}"                                      
      183 -            )                                                 
      184 -            return 1 if self.send_text(body, job.url, "공고 보
          -기") else 0                                                   
      176 +        header = (                                            
      177 +            f"🔔 {date_label} 채용 브리핑\n"                  
      178 +            f"신규 {total_new}건 중 추천 {len(ranked_jobs)}건\
          +n"                                                            
      179 +            f"{self._headline(ranked_jobs)}"                  
      180 +        )                                                     
      181 +        self.send_text(header)                                
      182 +        time.sleep(0.5)                                       
      183  
      186 -        groups = _group(ranked_jobs)                          
      184          sent = 0
      188 -        rank = 1                                              
      189 -        for idx, group in enumerate(groups):                  
      190 -            last = rank + len(group) - 1                      
      191 -            if idx == 0:                                      
      192 -                header = (                                    
      193 -                    f"🔔 {date_label} 채용 브리핑\n"          
      194 -                    f"신규 {total_new}건 중 추천 {len(ranked_j
          -obs)}건\n"                                                    
      195 -                    f"{self._headline(ranked_jobs)}"          
      196 -                )                                             
      197 -            else:                                             
      198 -                header = f"🔔 {date_label} · {rank}~{last}위" 
      199 -            if self.send_list(header, group):                 
      200 -                sent += len(group)                            
      201 -            rank = last + 1                                   
      185 +        for job, meta in ranked_jobs:                         
      186 +            if self.send_text(self._job_text(job, meta), job.u
          +rl, "공고 보기"):                                             
      187 +                sent += 1                                     
      188              time.sleep(0.5)  # 연속 발송 시 간격
      189          return sent
      190  

⏺ 쓰이지 않게 된 리스트 전용 코드와 fallback_image 배선을 정리한다.

⏺ Update(src/notifier.py)
  ⎿  Removed 13 lines
      38  TOKEN_URL = "https://kauth.kakao.com/oauth/token"
      39  SEND_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/sen
          d"
      40  TEXT_LIMIT = 200  # 카카오 기본 text 템플릿 제한
      41 -LIST_MAX = 3  # 리스트 템플릿 contents 최대                    
      42 -LIST_MIN = 2  # 리스트 템플릿 contents 최소                    
      41  
      42  
      45 -def _group(items: list, size: int = LIST_MAX, minimum: int = LI
         -ST_MIN) -> list[list]:                                         
      46 -    """리스트 템플릿에 넣을 수 있게 자른다. 크기 1짜리 묶음을  
         -만들지 않는다."""                                              
      47 -    groups = [items[i : i + size] for i in range(0, len(items),
         - size)]                                                        
      48 -    if len(groups) > 1 and len(groups[-1]) < minimum:          
      49 -        # 마지막이 1건이면 앞 묶음에서 하나 빌려와 2+2로 만든다
         -.                                                              
      50 -        groups[-1].insert(0, groups[-2].pop())                 
      51 -    return groups                                              
      52 -                                                               
      53 -                                                               
      43  class KakaoNotifier:
      44      def __init__(
      45          self,
      46          rest_api_key: str,
      47          refresh_token: str,
      48          refresh_token_out: str | Path | None = None,
      60 -        fallback_image: str = "",                              
      49      ):
      50          self.rest_api_key = rest_api_key
      51          self.refresh_token = refresh_token
      52          self.refresh_token_out = Path(refresh_token_out) if ref
          resh_token_out else None
      65 -        self.fallback_image = fallback_image                   
      53          self.access_token: str | None = None
      54  
      55      # --- 토큰 ---

⏺ Update(src/main.py)  ⎿  Removed 1 line
      120          rest_api_key=cfg["kakao_rest_api_key"],
      121          refresh_token=cfg["kakao_refresh_token"],
      122          refresh_token_out="new_refresh_token.txt",
      123 -        fallback_image=cfg.get("fallback_image", ""),         
      123      )
      124  
      125  

⏺ Update(config.yaml)
  ⎿  Added 2 lines, removed 5 lines
       2  
       3  model: gemini-3.6-flash     # 무료 등급. 한도에 걸리면 gemini-3
          .5-flash-lite
       4  min_score: 60               # 이 점수 미만은 발송 안 함
       5 -max_notify: 10              # 주 1회 발송 기준. 3건씩 리스트로 
         -묶여 4통이 갑니다                                              
       5 +# 주 1회 발송 기준. 헤더 1통 + 공고당 1통이라 10이면 총 11통입 
         +니다.                                                          
       6 +max_notify: 10                                                 
       7  
       7 -# 카카오 리스트 템플릿은 항목마다 이미지가 필수입니다. 소스가  
         -회사 로고를                                                    
       8 -# 안 주는 경우(사람인 등)에 대신 쓸 이미지 주소를 넣으세요.    
       9 -fallback_image: "https://placehold.co/640x640/eeeeee/555555/png
         -?text=JOB"                                                     
      10 -                                                               
       8  # 직무명만 넣으세요. '신입' 같은 조건어를 붙이면 검색이 AND 매
          칭이라
       9  # 공고 본문에 그 단어가 없는 신입 공고까지 통째로 놓칩니다
      10  # (원티드 기준: '데이터 엔지니어' 20건 → '데이터 엔지니어 신입'
           0건).

  Ran 1 shell command (ctrl+o to expand)

⏺ 세 번째 케이스가 실제 문제를 드러낸다. URL만 239자면 제목이 통째로 잘리고도 
  200자를 넘는다 → send_text가 URL을 잘라 링크가 깨진다.

  새로 수집하는 건 detail_url이 막아주지만, Supabase에 이미 저장된 218건은 긴 
  URL을 갖고 있다. 둘 다 처리한다.

⏺ Update(src/notifier.py)
  ⎿  Added 8 lines, removed 2 lines
      131          """
      132          head = f"[{meta['score']}점] {job.company}"[:40]
      133          url = job.url or ""
      134 -        # 남는 자리를 제목에 준다. 줄바꿈 2개도 계산에 넣는다.
      134 +                                                              
      135 +        # URL이 너무 길면 본문에서 뺀다. 억지로 넣으면 200자에
          +서 잘리면서                                                   
      136 +        # 링크가 깨진 문자열이 되어 오히려 못 쓰게 된다. 버튼 
          +으로는 여전히 열린다.                                         
      137          room = TEXT_LIMIT - len(head) - len(url) - 2
      138 +        if room < _MIN_TITLE:                                 
      139 +            room = TEXT_LIMIT - len(head) - 1                 
      140 +            url = ""                                          
      141 +                                                              
      142          title = job.title if len(job.title) <= room else job.t
           itle[: max(0, room - 1)] + "…"
      137 -        return f"{head}\n{title}\n{url}"                      
      143 +        return f"{head}\n{title}\n{url}" if url else f"{head}\
          +n{title}"                                                     
      144  
      145      @staticmethod
      146      def _experience(value: str) -> str:

⏺ Update(src/notifier.py)
  ⎿  Added 1 line
      38  TOKEN_URL = "https://kauth.kakao.com/oauth/token"
      39  SEND_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/sen
          d"
      40  TEXT_LIMIT = 200  # 카카오 기본 text 템플릿 제한
      41 +_MIN_TITLE = 20  # 제목에 최소 이만큼은 남아야 URL을 본문에 넣 
         +는다                                                           
      42  
      43  
      44  class KakaoNotifier:

⏺ Supabase에 저장된 긴 URL도 짧은 정규 URL로 바꾼다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 142건 정규화 완료, 최대 60자. 실제로 발송해본다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 건당 3줄로 바꿔서 발송했다. 11통 (헤더 1 + 공고 10), 전부 성공.

  [95점] (주)바이트사이즈
  LLM RAG 및 AI Agent 개발 (신입 가능)
  https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=54200620
  106자. 링크가 본문에 그대로 보이고 "공고 보기" 버튼도 붙는다.

  링크가 안 열렸던 진짜 원인

  템플릿 문제가 아니었다. 카카오 공식 문서:

  ▎ 메시지에 [앱] > [제품 링크 관리]에 등록되어 있지 않은 도메인 또는 스킴은 
  ▎ 사용할 수 없습니다.

  등록 안 된 도메인은 링크가 아예 동작하지 않는다. 텍스트 템플릿으로 바꿔도 이건
  그대로다.

  developers.kakao.com → 내 앱 → 제품 링크 관리(또는 플랫폼 → Web)에 등록하세요:
  https://www.saramin.co.kr
  https://www.wanted.co.kr
  https://linkareer.com
  등록 후 새로 온 메시지부터 클릭이 먹는다. 이미 받은 11통은 등록 전에 발송돼서
  안 될 수 있다.

  같이 고친 것

  URL이 200자를 넘던 문제. 사람인 목록 링크는 검색어와 search_uuid가 붙어
  239자다. 텍스트 템플릿 한도가 200자라 본문에 넣으면 URL이 잘려 링크가 깨진다.

  detail_url로 ID만 써서 짧은 정규 URL을 만들도록 했다. 실제 페이지가 열리는
  것까지 확인했다:
  239자 → 60자   https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=54519931
                  → [(주)아이메디신] AI 기반 의료 데이터 분석 연구원 - 사람인

  이미 저장돼 있던 142건도 정규화했다. 최대 60자, 120자 초과 0건.

  그래도 URL이 길어질 경우를 대비해 _job_text가 방어한다 — 제목 자리가 20자
  미만이면 본문에서 URL을 빼고 버튼만 남긴다. 잘린 URL로 깨진 링크를 만드는
  것보다 낫다.

  리스트 템플릿 코드와 fallback_image 설정은 제거했다. 이제 이미지를 안 쓴다.

  눈에 띄는 것

  바이트사이즈 같은 공고가 95점으로 두 번 들어갔다. rec_idx가 다르고 제목이
  (신입 가능) / 신입으로 미세하게 달라 dedup_hash가 못 잡는다. 사람인에 중복
  등록된 공고다. 10칸 중 2칸을 같은 자리가 먹는다.

  제목에서 괄호와 신입/경력 류 접미어를 떼고 해시하면 잡히지만, 실제로 다른
  공고를 잘못 묶을 위험도 같이 올라간다. 지금은 그대로 뒀다.

  상태: total 228, notified 20. 남은 미발송 208건.

✻ Churned for 4m 33s

❯  ㅎ확인햇어 이제 이걸 깃허브에 올리면 끝인가?                                 

⏺ 깃허브는 저장소일 뿐이다 — 올려도 봇은 안 돈다. 크론을 걸어야 실제로 실행된다.

  그리고 올리기 전에 비밀값 유출부터 확인해야 한다. 스캔한다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 위험한 게 하나 나왔다. .env.bak이 .gitignore에 안 걸린다. .env 패턴은 정확히
  .env만 매칭한다. 이 파일엔 카카오 키와 Supabase service_role 키가 들어있다.

  제가 아까 수정하며 만든 백업이다. 역할은 끝났으니 지우고, 패턴도 넓힌다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 커밋될 파일 전체를 비밀값 패턴으로 훑는다.

  Ran 2 shell commands (ctrl+o to expand)

⏺ Update(config.yaml)
  ⎿  Added 2 lines, removed 1 line
      1 -# 비밀값은 여기 넣지 마세요. 전부 환경변수(GitHub Secrets)로 갑 
        -니다.                                                           
      1 +# 비밀값은 여기 넣지 마세요. 전부 .env(환경변수)로 갑니다.      
      2 +# 이 파일은 저장소에 커밋됩니다.                                
      3  
      4  model: gemini-3.6-flash     # 무료 등급. 한도에 걸리면 gemini-3.
         5-flash-lite
      5  min_score: 60               # 이 점수 미만은 발송 안 함

⏺ Update(src/config.py)
  ⎿  Added 1 line, removed 1 line
      1  """설정 로더.
      2  
      3 -원칙: 비밀값은 전부 환경변수(=GitHub Secrets), 나머지는 config.y
        -aml.                                                            
      3 +원칙: 비밀값은 전부 환경변수(.env), 나머지는 config.yaml.       
      4        config.yaml은 저장소에 커밋해도 안전해야 한다.
      5  """
      6  

⏺ Update(src/config.py)
  ⎿  Added 1 line, removed 1 line
      12  import yaml
      13  from dotenv import load_dotenv
      14  
      15 -load_dotenv()  # 로컬 실행용 .env (Actions에서는 무시됨)       
      15 +load_dotenv()  # .env → 환경변수. 이미 설정된 환경변수가 있으면
         + 그쪽이 우선                                                   
      16  
      17  ROOT = Path(__file__).resolve().parent.parent
      18  

⏺ Update(README.md)
  ⎿  Added 1 line, removed 1 line
      118  ## 운영하면서 터지는 것들
      119  
      120  **조용한 0건** — 크롤러의 가장 위험한 실패는 에러가 아니라 빈 
           결과입니다.
      121 -셀렉터가 깨지면 예외 없이 0건이 나오고, 봇은 "오늘 새 공고 없 
          -음"을 매일 성실하게                                           
      121 +셀렉터가 깨지면 예외 없이 0건이 나오고, 봇은 "새 공고 없음"을 
          +매주 성실하게                                                 
      122  보냅니다. 그래서 수집 이상이 감지되면 별도 경고 메시지를 카톡
           으로 보내도록 해뒀습니다
      123  (`_warn_if_unhealthy`). 이 알림이 오면 `inspect_page.py`부터 
           돌리세요.
      124  

  Ran 1 shell command (ctrl+o to expand)

⏺ 아니다. 깃허브는 코드 보관소일 뿐이라 올려도 봇은 안 돈다. 남은 게 세 가지다.

  1. 카카오 도메인 등록 — 이게 제일 급하다

  지금 보낸 메시지들, 링크 눌러도 안 열린다. 아까 확인한 카카오 제약이다.

  developers.kakao.com/console/app → 내 앱 → 제품 링크 관리(또는 플랫폼 → Web)에
  등록:
  https://www.saramin.co.kr
  https://www.wanted.co.kr
  https://linkareer.com

  등록 전에 발송된 메시지는 그대로 안 될 수 있다. 등록 후 새로 보내야 확인된다.

  2. 크론 등록 — 이걸 해야 자동으로 돈다

  crontab -e
  0 9 * * 1 cd /Users/kwangmin/Desktop/ME/03_project/10_career_information &&
  venv/bin/python -m src.main >> cron.log 2>&1

  매주 월요일 9시. 맥이 켜져 있어야 하고 잠자기 중엔 안 돈다. 노트북이면 pmset
  예약 기상이나 데스크톱 상시 가동이 필요하다.

  3. 깃허브 업로드

  git 저장소가 아직 아니다. 올리기 전에 비밀값 유출 검사를 했고, 위험한 걸 하나 
  찾아서 처리했다.

  .env.bak이 커밋될 뻔했다. 제가 .env를 고칠 때 만든 백업인데, .gitignore의 .env
  패턴은 정확히 .env만 잡는다. 그 파일엔 카카오 키와 Supabase service_role 키가
  그대로 있었다. 삭제했고 .gitignore에 .env.*를 추가했다.

  .gitignore도 새로 썼다 — .DS_Store, *.db, cron.log, debug_*.html, venv/ 포함.
  venv가 102MB라 이게 없으면 저장소가 터진다.

  스캔 결과:
  스캔 대상 23개 파일
  ✅ 하드코딩된 비밀값 없음 (supabase ref, service key, 카카오 키, Gemini 키
  전부 검사)
  ✅ .env.example 값 전부 비어있음

  문서에 남아있던 "GitHub Secrets", "매일" 같은 옛 구조 흔적도 정리했다.

  ---
  올릴 준비는 끝났다. 초기화하고 첫 커밋까지 할까? 원격 저장소 생성과 push는
  인증이 필요해서 마지막 단계는 직접 하셔야 한다.

  한 가지 결정할 게 있다. 저장소를 공개로 두실 거면 README에 적어둔 원칙을
  지켜야 한다 — 코드는 공개, 수집 데이터는 비공개. 지금 구조가 그 조건을
  만족한다(데이터는 Supabase, RLS 켜짐, 키는 .env). 다만 Supabase 테이블에 익명
  select 정책을 열면 성격이 달라지니 그것만 열지 마시라.

✻ Crunched for 1m 43s

❯ 컴터 무조건 켜놔야하나? 이거 자동화할 수 없나?                                

⏺ 컴퓨터를 계속 켜둘 필요는 없다. 잠자기는 괜찮다 — 예약 기상을 걸면 된다. 다만
  완전 종료는 안 된다.

  현재 맥 상태부터 본다.
  Ran 1 shell command (ctrl+o to expand)

⏺ MacBook Pro, AC 전원 연결, powernap 켜져 있음. 예약 기상이 가능한 조건이다.

  "무조건 켜놔야 하나" → 아니다. 조건은 이렇다.

  ┌────────────────────┬──────────────────────────────┐
  │        상태        │             실행             │
  ├────────────────────┼──────────────────────────────┤
  │ 켜짐               │ ✅                           │
  ├────────────────────┼──────────────────────────────┤
  │ 잠자기 (전원 연결) │ ✅ 예약 기상으로 깨워서 실행 │
  ├────────────────────┼──────────────────────────────┤
  │ 잠자기 (배터리)    │ ⚠️ 불안정                    │
  ├────────────────────┼──────────────────────────────┤
  │ 완전 종료          │ ❌                           │
  ├────────────────────┼──────────────────────────────┤
  │ 뚜껑 닫힘 + AC     │ ✅ 화면만 꺼진 채 실행       │
  └────────────────────┴──────────────────────────────┘

  즉 전원만 꽂혀 있으면 덮어놔도 된다. 다만 노트북이라 월요일 아침에 들고
  나가거나 뽑혀 있으면 그 주는 건너뛴다.

  완전 무인으로 가려면 클라우드인데, 여기 함정이 하나 있다.

  클라우드의 문제

  GitHub Actions 러너는 Azure 데이터센터 IP를 쓴다. 상용 채용 사이트 상당수가 이
  대역을 막는다. 막히면 이 봇은 설계상 우회하지 않고 그냥 멈춘다 (403 → 즉시
  중단). 뚫는 게 아니라 포기하는 게 원칙이라 IP를 바꾸거나 UA를 위장하는
  선택지는 없다.

  실제로 막히는지는 올려서 돌려봐야 안다. 미리 확인할 방법이 없다.

  막혔을 때의 정답은 공식 API 전환이다. 이미 work24.py가 붙어 있고,
  워크넷(고용24) API는 자동 승인이라 신청 즉시 쓸 수 있고 하루 1,000회로 한도도
  넉넉하다. API는 IP를 안 가린다. 사람인·원티드 공식 API도 승인되면 같은
  방식으로 붙는다.

  세 가지 선택지

  A. 맥 예약 기상 + launchd — 지금 코드 그대로. 무료. 집 IP라 차단 위험 최소.
  노트북이 전원에 연결돼 있어야 함. cron보다 launchd가 맥에선 안정적이다 (잠자기
  중 놓친 작업을 깨어날 때 실행).

  B. GitHub Actions — 완전 무인, 무료, 맥 상태 무관. Azure IP 차단 위험. 막히면
  work24 API로 전환하면 해결되지만, 그 경우 사람인·원티드 크롤링은 포기.

  C. 하이브리드 — work24 등 공식 API는 Actions에서 매주, 크롤링은 맥에서. 가장
  안정적이지만 관리 지점이 둘.

  노트북이라는 점을 감안하면 저는 B를 먼저 시도하고 403이 나면 work24를 켜는
  쪽을 권한다. 맥을 매주 월요일 아침에 전원 연결 상태로 유지하는 게 현실적으로
  잘 안 지켜지기 때문이다.

⏺ User answered Claude's questions:
  ⎿  · 자동화를 어느 방식으로 구성할까? → GitHub Actions (권장)
     · work24(워크넯) 공식 API를 같이 붙일까? 자동승인이라 바로 쓸 수 있다. → 
     나중에

⏺ GitHub Actions로 간다. 워크플로 만든다.

⏺ Write(.github/workflows/weekly.yml)
  ⎿  Wrote 74 lines to .github/workflows/weekly.yml
       1 name: 주간 채용 브리핑
       2 
       4   schedule:
       5     # GitHub Actions의 cron은 UTC 기준입니다. 00:00 UTC = 09:00 
         KST 월요일.
         하에 따라).
       7     # 알림이 9시 정각에 와야 하는 성격의 봇이 아니라 그대로 둡니
         다.
       9   # 수동 실행. 처음 붙일 때 이걸로 먼저 돌려보세요.
      10   workflow_dispatch:
     … +74 lines (ctrl+o to expand)

  Read 1 file (ctrl+o to expand)

⏺ Update(README.md)
  ⎿  Added 8 lines, removed 4 lines
      49  ### GitHub Actions에서 돌릴 때의 현실적 문제
      50  
      51  Actions 러너는 Azure 대역 IP를 씁니다. 상용 채용 사이트 상당수
          가 이 대역을 차단합니다.
      52 -403이 계속 뜨면 우회하지 말고 아래 중 하나를 고르세요.         
      52 +막히면 403이 뜨고 이 봇은 **우회하지 않고 그 소스를 포기합니다*
         +*(설계된 동작입니다).                                          
      53  
      54 -1. **self-hosted runner** — 본인 PC에 러너를 설치. 집 IP로 나가
         -고, 무료이고, 차단 확률이 낮습니다. 크롤링 방식이면 사실상 이게
         - 정답입니다                                                    
      55 -2. **로컬 스케줄러** — `cron`(mac/리눅스) 또는 작업 스케줄러(윈
         -도우). PC가 켜져 있어야 합니다                                 
      56 -3. **하이브리드** — 공식 API 소스는 Actions에서, 크롤링은 로컬 
         -에서 (안정성 최상)                                             
      54 +실제로 막히는지는 돌려봐야 압니다. 403이 계속 뜨면 우회를 궁리 
         +하지 말고 아래 중에서 고르세요.                                
      55  
      56 +1. **공식 API로 전환** — 가장 깔끔합니다. 워크넷(고용24) API는 
         +**자동 승인**이라 신청 즉시                                    
      57 +   쓸 수 있고 하루 1,000회로 한도도 넉넉합니다. API는 IP를 가리
         +지 않습니다.                                                   
      58 +   `config.yaml`의 `work24`를 켜고 `WORK24_AUTH_KEY`만 넣으면  
         +됩니다                                                         
      59 +2. **self-hosted runner** — 본인 PC에 러너를 설치. 집 IP로 나가
         +고 무료입니다                                                  
      60 +3. **로컬 스케줄러** — `cron` 또는 `launchd`. PC가 켜져 있거나 
         +예약 기상이 걸려 있어야 합니다                                 
      61 +                                                               
      62  ## 셋업
      63  
      64  ### 1. 셀렉터 맞추기 — 여기가 작업의 90%

⏺ Update(README.md)
  ⎿  Added 29 lines, removed 5 lines
      108  python -m src.main                      # 실제 발송
      109  ```
      110  
      111 -### 5. 주 1회 자동 실행                                       
      111 +### 5. 주 1회 자동 실행 (GitHub Actions)                      
      112  
      113 -크롤링은 로컬에서 도는 편이 안전합니다 (아래 'GitHub Actions에
          -서 돌릴 때의 현실적 문제' 참고).                              
      114 -`crontab -e`에 한 줄 추가하세요. 매주 월요일 오전 9시:        
      113 +`.github/workflows/weekly.yml`이 매주 월요일 09:00 KST에 실행 
          +합니다.                                                       
      114 +PC를 켜둘 필요가 없습니다.                                    
      115  
      116 +**Secrets 등록** — 저장소 → Settings → Secrets and variables →
          + Actions → New repository secret                              
      117 +                                                              
      118 +| 이름 | 값 |                                                 
      119 +|---|---|                                                     
      120 +| `GEMINI_API_KEY` | `.env`와 동일 |                          
      121 +| `KAKAO_REST_API_KEY` | `.env`와 동일 |                      
      122 +| `KAKAO_REFRESH_TOKEN` | `.env`와 동일 |                     
      123 +| `SUPABASE_URL` | `.env`와 동일 |                            
      124 +| `SUPABASE_SERVICE_KEY` | `.env`와 동일 |                    
      125 +| `GH_PAT` | 선택. repo 권한 PAT (아래 설명) |                
      126 +                                                              
      127 +**첫 실행은 수동으로** — Actions 탭 → '주간 채용 브리핑' → Run
          + workflow.                                                    
      128 +`dry_run`이 기본 체크돼 있어 카톡은 안 갑니다. 로그에서 수집  
          +건수를 먼저 확인하세요.                                       
      129 +403이 뜨면 Actions IP가 차단된 것이니 위의 '현실적 문제'로 가 
          +세요.                                                         
      130 +                                                              
      131 +**`GH_PAT`이 필요한 이유** — 카카오 refresh token은 2개월짜리 
          +고, 만료가 가까워지면                                         
      132 +새 토큰이 함께 내려옵니다. 그 값을 Secret에 다시 저장해야 하는
          +데 기본 `GITHUB_TOKEN`은                                      
      133 +Secret을 수정할 권한이 없습니다. PAT를 안 만들면 워크플로가 경
          +고만 남기므로,                                                
      134 +두 달에 한 번 `get_kakao_token.py`로 수동 재발급하면 됩니다.  
      135 +                                                              
      136 +**알아둘 것 두 가지**                                         
      137 +- 스케줄 실행은 정시에서 수십 분 밀릴 수 있습니다 (깃허브 부하
          +)                                                             
      138 +- **저장소에 60일간 활동이 없으면 스케줄이 자동 비활성화됩니다
          +.** 메일이 오니 그때                                          
      139 +  Actions 탭에서 다시 켜면 됩니다                             
      140 +                                                              
      141 +로컬에서 돌리고 싶다면 `crontab -e`에 한 줄이면 됩니다:       
      142  ```
      143  0 9 * * 1 cd /path/to/10_career_information && venv/bin/python
            -m src.main >> cron.log 2>&1
      144  ```
      145  
      120 -PC가 꺼져 있으면 그 주는 건너뜁니다. macOS는 잠자기 중에도 안 
          -돕니다.                                                       
      121 -                                                              
      146  ## 운영하면서 터지는 것들
      147  
      148  **조용한 0건** — 크롤러의 가장 위험한 실패는 에러가 아니라 빈 
           결과입니다.

  Ran 1 shell command (ctrl+o to expand)

⏺ ⚠️는 제 grep이 .gitignore의 *.db, *.pyc 줄을 잘못 잡은 것이다. .github에는
  영향 없다. 실제로 확인한다 — git으로 초기화해서 무시 규칙을 진짜로 검증하는 게
  안전하다.

  Ran 1 shell command (ctrl+o to expand)

⏺ 깃허브 자동화 붙였다. 컴퓨터 켜둘 필요 없다.

  만든 것

  .github/workflows/weekly.yml — 매주 월요일 09:00 KST 실행.

  들어간 것들:
  - workflow_dispatch — 수동 실행 버튼. dry_run이 기본 체크라 첫 테스트에서
  카톡이 안 간다
  - concurrency — 두 번 겹쳐 돌면 같은 공고를 중복 발송하니 막는다
  - refresh token 자동 갱신 — 새 토큰이 나오면 gh secret set으로 Secret을
  덮어쓴다. GH_PAT이 없으면 경고만 남기고 넘어간다
  - 로그 아티팩트 14일 보관 — 실패했을 때 원인을 봐야 하니까

  cron은 0 0 * * 1 (UTC). Actions는 UTC 기준이라 00:00 UTC = 월요일 09:00 KST다.

  커밋 안전성 검증

  git init 후 실제 무시 규칙으로 확인했다.

  ✅ 제외됨: .env, .env.bak, data/jobs.db, new_refresh_token.txt,
            venv/, .DS_Store, debug_saramin.html, cron.log
  ✅ 스테이징 내용 비밀값 스캔: 없음
  → 24개 파일만 커밋 대상 (venv 102MB 제외됨)

  순서

  1. Secrets 5개 등록 — 저장소 → Settings → Secrets and variables → Actions
  GEMINI_API_KEY  KAKAO_REST_API_KEY  KAKAO_REFRESH_TOKEN
  SUPABASE_URL    SUPABASE_SERVICE_KEY
  전부 .env와 같은 값이다.

  2. 수동 실행으로 IP 차단 확인 — Actions 탭 → 'Run workflow' (dry_run 체크된
  채로)

  여기가 갈림길이다. 로그에 수집 건수가 나오면 성공. 403이 뜨면 Azure IP가 
  차단된 것이고, 그때는 work24를 켜면 된다 — 자동승인이라 즉시 발급되고 API는
  IP를 안 가린다. 나중에 하기로 하셨으니 그때 붙이면 된다.

  3. 카카오 도메인 등록 — 이건 아직 안 하셨다. 제품 링크 관리에 saramin.co.kr,
  wanted.co.kr, linkareer.com 등록해야 링크가 열린다.

  주의 하나

  저장소에 60일간 활동이 없으면 깃허브가 스케줄을 자동으로 끈다. 메일이 오니
  Actions 탭에서 다시 켜면 된다. README에 적어뒀다.

  ---
  git init은 해뒀고 스테이징까지 된 상태다. 첫 커밋 만들까? 원격 저장소 생성과
  push는 인증이 필요해 직접 하셔야 한다 — gh repo create 쓰시면 한 번에 된다.

✻ Worked for 4m 1s

※ recap: 채용공고 주간 브리핑 봇을 만들어 크롤링·Gemini 채점·카톡 발송·Supabase 저장까지 전부 검증했고, 지금은 GitHub Actions 자동화를 붙인 상태다. 다음은 첫 커밋을 만들지 결정하는 것이고, 저장소 생성과 push는 직접 하셔야 한다.

❯ README를 포트폴리오 형식으로 수정해줘.                                        

⏺ 현재 README를 먼저 읽고, 이번 세션에서 실측된 수치와 판단 근거를 살려
  재구성한다.

  Read 1 file (ctrl+o to expand)

⏺ 포트폴리오용으로 재작성한다. 이번 세션의 실측 수치와 디버깅 기록이 가장 강한
  재료라 그걸 중심에 놓는다.

⏺ Write(README.md)
  ⎿  Added 281 lines, removed 136 lines
        1 -# 채용공고 일일 브리핑 봇                                     
        1 +# 주간 채용공고 브리핑 봇                                     
        2  
        3 -매주 월요일 아침, 새로 올라온 채용공고를 수집해 Gemini가 내 프
          -로필 기준으로 점수를 매기고,                                  
        4 -상위 10건만 카카오톡으로 보내주는 봇.                         
        3 +> 채용 사이트 3곳을 크롤링해 LLM이 내 프로필 기준으로 채점하고
          +, 상위 10건만 매주 카카오톡으로 보내주는 개인용 파이프라인.   
        4  
        5 +매주 월요일 아침 9시. 서버 없이 GitHub Actions에서 돌고, PC를 
          +켜둘 필요가 없다.                                             
        6 +                                                              
        7 +`Python 3.12` · `BeautifulSoup` · `Supabase(Postgres)` · `Gemi
          +ni API` · `Kakao Message API` · `GitHub Actions`              
        8 +                                                              
        9 +---                                                           
       10 +                                                              
       11 +## 왜 만들었나                                                
       12 +                                                              
       13 +취업 준비 중 매일 사람인·원티드를 도는 데 시간이 많이 들었다. 
          +문제는 검색 자체가 아니라 **걸러내기**였다.                   
       14 +                                                              
       15 +- "데이터 분석가"로 검색하면 마케팅 데이터 분석가, 경력 5년 이
          +상, 단순 라벨링이 절반 이상                                   
       16 +- 신입 지원 가능 공고는 제목에 "신입"이라고 안 쓴다. "0~3년", 
          +"경력무관"으로 쓴다                                           
       17 +- 그래서 키워드 필터로는 안 걸러진다                          
       18 +                                                              
       19 +**키워드 매칭이 아니라 문맥 판단이 필요한 문제**라 LLM을 붙였 
          +다. 검색은 넓게 하고, 거르기는 프로필 대조로 한다.            
       20 +                                                              
       21 +---                                                           
       22 +                                                              
       23 +## 동작                                                       
       24 +                                                              
       25  ```
        7 -수집                중복제거·저장        선별·요약            
          -발송                                                          
        8 -크롤링 (원티드 등) ─┐                                         
        9 -                   ├─→ Supabase ──→ Gemini API ────→ 카톡 나에
          -게 보내기                                                     
       10 -공식 API (선택)  ──┘   (job_id +      (0~100점 +      (리스트 
          -3건 × 4통)                                                    
       11 -                        회사+제목)      한 줄 요약)           
       26 +   수집                  중복제거·저장          선별·요약     
          +         발송                                                 
       27 +┌──────────┐          ┌──────────────┐      ┌────────────┐    
          +  ┌──────────────┐                                            
       28 +│ 사람인    │          │              │      │            │   
          +   │              │                                           
       29 +│ 원티드    │─────────▶│  Supabase    │─────▶│  Gemini    │───
          +──▶│ 카카오톡      │                                          
       30 +│ 링커리어  │  Job     │  job_id +    │ 신규 │  0~100점   │ 60
          +점+│ 나에게 보내기 │                                          
       31 +│          │  스키마   │  회사+제목    │  만  │  한 줄 요약 │ 
          +상위10│ 건당 1통      │                                       
       32 +└──────────┘  통일     └──────────────┘      └────────────┘   
          +   └──────────────┘                                           
       33 +                              │                               
       34 +                         (공식 API 수집기도                   
       35 +                          같은 스키마로 흡수)                 
       36  ```
       37  
       14 -## 수집 방식: 크롤링                                          
       38 +수집 방식(HTML 크롤링 / JSON API / 공식 API)이 달라도 전부 동 
          +일한 `Job` 스키마를 내놓는다. 그래서 파이프라인 나머지는 출처 
          +를 알 필요가 없다.                                            
       39  
       16 -### 서버에 부담을 주지 않는 설계                              
       40 +### 실제 실행 결과                                            
       41  
       18 -`src/crawler/session.py`가 이 부분을 전담합니다.              
       42 +```                                                           
       43 +318건 수집 → 228건 신규 (중복 90건 제외) → 60점 이상 80건 → 상
          +위 10건 발송                                                  
       44 +소스별: 사람인 142 · 원티드 62 · 링커리어 24                  
       45 +```                                                           
       46  
       20 -| 장치 | 기본값 | 이유 |                                      
       47 +상위 결과:                                                    
       48 +                                                              
       49 +| 점수 | 회사 | 공고 | 프로필 반영 |                          
       50 +|---|---|---|---|                                             
       51 +| 98 | 바이트사이즈 | LLM RAG 및 AI Agent 개발 (신입 가능) |  
          +선호 근무지(부산) |                                           
       52 +| 95 | 아이메디신 | AI 기반 의료 데이터 분석 연구원 (석사 이상
          +) | 학력·관심 도메인 |                                        
       53 +| 95 | 애자일소다 | AI Agent Engineer (금융 도메인) | 관심 도 
          +메인 |                                                        
       54 +| 90 | 메가존클라우드 | Data Engineer 신입/경력 | 목표 직무·경
          +력 |                                                          
       55 +| 30 | 우아한형제들 | 마케팅 데이터 분석가 (3년 이상) | 관심  
          +낮음 + 경력 미달 |                                            
       56 +                                                              
       57 +마지막 행이 이 봇의 핵심이다. 제목에 "데이터 분석가"가 있어도 
          +마케팅 직무이고 3년 이상이면 **30점으로 떨어뜨려 알림에서 뺀다
          +.** 키워드 필터로는 불가능한 판단이다.                        
       58 +                                                              
       59 +---                                                           
       60 +                                                              
       61 +## 설계에서 신경 쓴 것                                        
       62 +                                                              
       63 +### 1. 차단당하면 우회하지 않고 멈춘다                        
       64 +                                                              
       65 +`src/crawler/session.py`                                      
       66 +                                                              
       67 +| 장치 | 값 | 이유 |                                          
       68  |---|---|---|
       22 -| 요청 간 랜덤 지연 | 4~9초 | 고정 간격은 오히려 봇 탐지에 잘 
          -걸리고, 서버 입장에서 예측 가능한 부하 스파이크가 됩니다 |    
       23 -| 실행당 요청 상한 | 30회 | 버그로 루프가 돌아도 서버를 때리지
          - 않습니다. 이게 없으면 언젠가 새벽에 사고 납니다 |            
       24 -| robots.txt 준수 | ON | `Crawl-delay`가 명시돼 있으면 그쪽을 
          -우선 적용합니다 |                                             
       25 -| 동시 요청 | 1 (고정) | 병렬화 안 합니다 |                   
       26 -| 429/503 | 1회만 재시도 | `Retry-After`를 존중하고, 계속되면 
          -그날은 포기합니다 |                                           
       27 -| 403 | 즉시 중단 | **우회하지 않습니다** |                   
       69 +| 요청 간 랜덤 지연 | 4~9초 | 고정 간격은 봇 탐지에 더 잘 걸리
          +고, 서버엔 예측 가능한 부하 스파이크가 된다 |                 
       70 +| 실행당 요청 상한 | 30회 | 버그로 루프가 돌아도 서버를 때리지
          + 않는다 |                                                     
       71 +| robots.txt | 준수 | `Crawl-delay`가 있으면 그쪽을 우선 적용 
          +|                                                             
       72 +| 동시 요청 | 1 | 병렬화하지 않는다 |                         
       73 +| 429/503 | 1회 재시도 | `Retry-After` 존중, 계속되면 그날 포 
          +기 |                                                          
       74 +| **403** | **즉시 중단** | **우회하지 않는다** |             
       75  
       29 -마지막 줄이 중요합니다. UA 로테이션, 프록시, VPN 같은 우회 수 
          -단을 일부러 넣지                                              
       30 -않았습니다. 예의 문제이기도 하고, 법적으로도 여기가 선입니다 —
       31 -크롤링이 차단된 상태에서 VPN으로 우회한 행위에 정보통신망 침입
          -죄가 인정된 판례가 있습니다.                                  
       32 -반대로 접근 권한이 제한되지 않은 페이지를 수집한 사건은 무죄가
          - 확정됐습니다.                                                
       33 -**차단당하면 멈추는 것이 안전한 설계입니다.**                 
       76 +UA 로테이션·프록시·VPN을 **의도적으로 넣지 않았다.** 예의 문제
          +이기도 하지만 법적으로도 여기가 경계다. 크롤링이 차단된 상태에
          +서 VPN으로 우회한 행위에 정보통신망 침입죄가 인정된 판례가 있 
          +고, 반대로 접근 제한이 없는 페이지를 수집한 사건은 무죄가 확정
          +됐다.                                                         
       77  
       35 -### 수집한 데이터를 공개하지 마세요                           
       78 +기술적으로 가능한 것과 해도 되는 것은 다르다. **차단을 만나면 
          +멈추는 쪽이 옳은 설계다.**                                    
       79  
       37 -수집 결과는 Supabase에 들어갑니다. 테이블에 RLS를 켜두었고 봇 
          -은 `service_role` 키로                                        
       38 -접근합니다. 즉 **기본값이 비공개**입니다. 의도적인 설계입니다.
       80 +### 2. 셀렉터를 코드에 박지 않는다                            
       81  
       40 -개인이 구직 목적으로 수집해서 혼자 보는 것과, 수집한 공고를 공
          -개된 곳에 올리는 것은                                         
       41 -법적 성격이 완전히 다릅니다. 채용정보 크롤링으로 데이터베이스 
          -제작자 권리 침해가                                            
       42 -인정된 대표 판례(잡코리아 v. 사람인)도 **수집 자체보다 자사 사
          -이트에 재게재한 부분**이                                      
       43 -쟁점이었습니다. 포트폴리오로 저장소를 공개하실 거라면 **코드는
          - 공개, 데이터는 비공개**를                                    
       44 -반드시 지키세요. Supabase 테이블에 익명 `select` 정책을 여는  
          -순간 성격이 달라집니다.                                       
       82 +크롤러가 깨지는 원인의 대부분은 로직이 아니라 셀렉터다. 사이트
          +가 마크업을 바꿀 때마다 코드를 고쳐야 한다면 유지보수가 안 된 
          +다.                                                           
       83  
       46 -`service_role` 키는 RLS를 우회하는 관리자 키입니다. `.env`는 `
          -.gitignore`에 있지만,                                         
       47 -이 키를 커밋하거나 브라우저에서 돌아가는 코드에 넣으면 DB 전체
          -가 열립니다.                                                  
       84 +그래서 사이트별 파이썬 파일 대신 **설정 주도 범용 크롤러**(`ge
          +neric_crawler.py`) 하나를 만들었다. HTML 모드와 JSON 모드를 지
          +원하고, 사이트를 추가하거나 고칠 때 `config.yaml`만 건드린다. 
       85  
       49 -### GitHub Actions에서 돌릴 때의 현실적 문제                  
       86 +```yaml                                                       
       87 +wanted:                                                       
       88 +  mode: json                                                  
       89 +  search_url: "https://www.wanted.co.kr/api/v4/jobs?query={key
          +word}&limit={limit}&offset={offset}"                          
       90 +  items_path: "data"                                          
       91 +  field_map:                                                  
       92 +    title: position                                           
       93 +    company: company.name                                     
       94 +    experience: annual_from    # 0이면 신입 지원 가능         
       95 +```                                                           
       96  
       51 -Actions 러너는 Azure 대역 IP를 씁니다. 상용 채용 사이트 상당수
          -가 이 대역을 차단합니다.                                      
       52 -막히면 403이 뜨고 이 봇은 **우회하지 않고 그 소스를 포기합니다
          -**(설계된 동작입니다).                                        
       97 +`scripts/inspect_page.py`는 페이지를 한 번만 받아 "셀렉터가 몇
          + 건을 잡는지, 각 필드에 뭐가 들어오는지"를 출력한다. 셀렉터 맞
          +추기 → 검증 루프를 코드 수정 없이 돈다.                       
       98  
       54 -실제로 막히는지는 돌려봐야 압니다. 403이 계속 뜨면 우회를 궁리
          -하지 말고 아래 중에서 고르세요.                               
       99 +### 3. 조용한 실패를 감지한다                                 
      100  
       56 -1. **공식 API로 전환** — 가장 깔끔합니다. 워크넷(고용24) API는
          - **자동 승인**이라 신청 즉시                                  
       57 -   쓸 수 있고 하루 1,000회로 한도도 넉넉합니다. API는 IP를 가 
          -리지 않습니다.                                                
       58 -   `config.yaml`의 `work24`를 켜고 `WORK24_AUTH_KEY`만 넣으면 
          -됩니다                                                        
       59 -2. **self-hosted runner** — 본인 PC에 러너를 설치. 집 IP로 나 
          -가고 무료입니다                                               
       60 -3. **로컬 스케줄러** — `cron` 또는 `launchd`. PC가 켜져 있거나
          - 예약 기상이 걸려 있어야 합니다                               
      101 +크롤러의 가장 위험한 실패는 에러가 아니라 **빈 결과**다. 셀렉 
          +터가 깨지면 예외 없이 0건이 나오고, 봇은 "새 공고 없음"을 매주
          + 성실하게 보낸다. 한 달 뒤에야 이상하다는 걸 눈치챈다.        
      102  
       62 -## 셋업                                                       
      103 +그래서 요청은 성공했는데 파싱이 0건이면 이상 신호로 기록하고, 
          +별도 경고를 카톡으로 보낸다(`_warn_if_unhealthy`). "공고가 없 
          +는 날"과 "수집이 깨진 날"을 구분하는 것이 목적이다.           
      104  
       64 -### 1. 셀렉터 맞추기 — 여기가 작업의 90%                      
      105 +같은 원칙을 채점 단계에도 적용했다 — 아래 [Gemini 503 사건](#4
          +-gemini-503으로-40건이-조용히-탈락했다) 참고.                 
      106  
       66 -`config.yaml`의 selectors는 전부 **검증 안 된 출발점**입니다. 
          -사이트 마크업은 수시로                                        
       67 -바뀌므로 반드시 직접 확인해야 합니다.                         
      107 +### 4. 중복을 두 단계로 막는다                                
      108  
       69 -```bash                                                       
       70 -pip install -r requirements.txt                               
       71 -python scripts/inspect_page.py saramin "LLM 엔지니어" --dump  
      109 +```python                                                     
      110 +job_id     = f"{source}:{source_job_id}"        # 같은 사이트 
          +의 같은 공고                                                  
      111 +dedup_hash = sha256(f"{company}|{title}")[:16]  # 사이트가 달 
          +라도 같은 공고                                                
      112  ```
      113  
       74 -몇 건이 잡히고 각 필드에 뭐가 들어오는지 출력됩니다. 0건이면  
          -저장된                                                        
       75 -`debug_saramin.html`을 브라우저로 열어 개발자도구로 실제 클래 
          -스명을 확인하고                                               
       76 -`config.yaml`만 고치면 됩니다. 코드는 건드릴 필요 없습니다.   
      114 +사람인에도 원티드에도 올라온 공고를 두 번 받지 않기 위해서다. 
          +실측에서 318건 중 90건이 걸러졌다.                            
      115  
       78 -**0건일 때 원인은 보통 셋 중 하나입니다.**                    
       79 -- 셀렉터가 틀림 → HTML에서 실제 클래스명 확인                 
       80 -- 페이지를 JS가 그림(SPA) → `mode: json`으로 전환. 개발자도구 
          -Network → Fetch/XHR에서                                       
       81 -  목록을 그리는 요청을 찾아 그 URL을 `search_url`에 넣으세요. 
          -**JSON 모드가 가능하면                                        
       82 -  항상 그쪽이 낫습니다** — 요청 수도 적고, 마크업 변경에 안 깨
          -지고, 데이터가 정확합니다                                     
       83 -- 봇 차단 페이지가 옴 → 저장된 HTML 앞부분 확인               
      116 +### 5. 공고 1건당 1콜이 아니라 배치로 채점                    
      117  
       85 -원티드·링커리어는 SPA일 가능성이 높아 `enabled: false`로 두었 
          -습니다. JSON 엔드포인트를                                     
       86 -찾은 뒤 켜세요.                                               
      118 +40건을 한 번에 넘긴다. 콜 수가 40배 줄어드는 것도 있지만, **한
          + 번에 보면 모델이 상대 비교를 할 수 있다**는 게 더 크다. 무료 
          +등급은 분당 요청 한도가 빡빡해서 콜을 줄이는 게 곧 안정성이다.
      119  
       88 -### 2. 카카오                                                 
      120 +---                                                           
      121  
       90 -```bash                                                       
       91 -python scripts/get_kakao_token.py                             
      122 +## 실제로 부딪힌 문제들                                       
      123 +                                                              
      124 +만들면서 겪은 것 중 기록해둘 만한 것들. 대부분 **에러가 안 나 
          +는 종류**였다.                                                
      125 +                                                              
      126 +### 1. 40건이 전부 같은 ID를 갖고 있었다                      
      127 +                                                              
      128 +사람인 목록의 공고 링크에서 ID를 뽑는 코드가 "URL의 마지막 4자
          +리 이상 숫자"를 썼다.                                         
      129 +                                                              
      130  ```
       93 -사전 준비(카카오 로그인 활성화, Redirect URI 등록, `talk_messa
          -ge` 동의항목 ON)는                                            
       94 -스크립트 상단 주석 참고. **'나에게 보내기'는 권한 심사가 필요 
          -없습니다.**                                                   
      131 +.../view?rec_idx=54613974&...&search_uuid=da28e137-...-c4f49d6
          +701a8                                                         
      132 +                                                          ^^^^
          + 이게 잡힘                                                    
      133 +```                                                           
      134  
       96 -### 3. Supabase                                               
      135 +`search_uuid`는 **한 페이지의 40건이 전부 동일하다.** 결과는  
          +양방향 파손이었다.                                            
      136  
       98 -1. [supabase.com](https://supabase.com)에서 프로젝트 생성 (무 
          -료 등급)                                                      
       99 -2. **SQL Editor → New query**에 `sql/schema.sql` 내용을 붙여넣
          -고 Run                                                        
      100 -3. **Project Settings → API**에서 Project URL과 `service_role`
          - 키를 `.env`에 복사                                           
      137 +- 40건이 같은 `job_id` → 중복 제거가 39건을 버림              
      138 +- `search_uuid`는 요청마다 바뀜 → 다음 주에 같은 공고가 새 공 
          +고로 다시 발송됨                                              
      139  
      102 -### 4. 실행                                                   
      140 +예외는 나지 않았다. "이번 주에 신규가 별로 없네"로 보였을 것이
          +다. `id_param` 설정으로 ID 파라미터를 명시하고, 없으면 **가장 
          +긴 숫자 덩어리**를 쓰는 방식으로 바꿨다.                      
      141  
      104 -```bash                                                       
      105 -cp .env.example .env      # GEMINI_API_KEY, 카카오, Supabase  
          -값 채우기                                                     
      106 -python -m src.main --no-llm --dry-run   # 수집만 확인         
      107 -python -m src.main --dry-run            # 선별까지, 카톡은 안 
          -감                                                            
      108 -python -m src.main                      # 실제 발송           
      142 +### 2. 검색어에 "신입"을 넣으면 신입 공고를 놓친다            
      143 +                                                              
      144 +직관과 반대였다. 원티드 검색이 AND 매칭이라, 공고 본문에 "신입
          +"이라는 단어가 없으면 탈락한다.                               
      145 +                                                              
      146  ```
      147 +'데이터 엔지니어'       → 20건                                
      148 +'데이터 엔지니어 신입'  →  0건                                
      149 +```                                                           
      150  
      111 -### 5. 주 1회 자동 실행 (GitHub Actions)                      
      151 +신입 공고 대부분은 "신입"이 아니라 "0~3년", "경력무관"으로 쓴 
          +다. **검색어로 거르면 오히려 대상을 다 놓친다.** 검색은 직무명
          +만으로 넓게 하고, 경력 필터링은 `annual_from` 값과 프로필 채점
          +에 맡기도록 되돌렸다.                                         
      152  
      113 -`.github/workflows/weekly.yml`이 매주 월요일 09:00 KST에 실행 
          -합니다.                                                       
      114 -PC를 켜둘 필요가 없습니다.                                    
      153 +### 3. 검색어가 아예 무시되는 사이트                          
      154  
      116 -**Secrets 등록** — 저장소 → Settings → Secrets and variables →
          - Actions → New repository secret                              
      155 +링커리어를 붙이면서 결과가 이상해 두 키워드를 비교해봤다.     
      156  
      118 -| 이름 | 값 |                                                 
      119 -|---|---|                                                     
      120 -| `GEMINI_API_KEY` | `.env`와 동일 |                          
      121 -| `KAKAO_REST_API_KEY` | `.env`와 동일 |                      
      122 -| `KAKAO_REFRESH_TOKEN` | `.env`와 동일 |                     
      123 -| `SUPABASE_URL` | `.env`와 동일 |                            
      124 -| `SUPABASE_SERVICE_KEY` | `.env`와 동일 |                    
      125 -| `GH_PAT` | 선택. repo 권한 PAT (아래 설명) |                
      157 +```                                                           
      158 +'데이터 분석가' → 24건 ┐                                      
      159 +                      ├─ 24/24 완전 동일                      
      160 +'용접'          → 24건 ┘                                      
      161 +```                                                           
      162  
      127 -**첫 실행은 수동으로** — Actions 탭 → '주간 채용 브리핑' → Run
          - workflow.                                                    
      128 -`dry_run`이 기본 체크돼 있어 카톡은 안 갑니다. 로그에서 수집  
          -건수를 먼저 확인하세요.                                       
      129 -403이 뜨면 Actions IP가 차단된 것이니 위의 '현실적 문제'로 가 
          -세요.                                                         
      163 +`q` 파라미터가 동작하지 않고 기본 추천 목록만 반환하고 있었다.
          + `/search`는 스켈레톤만 오는 SPA였고, 서버 렌더링되는 `/list/r
          +ecruit`은 검색이 안 됐다.                                     
      164  
      131 -**`GH_PAT`이 필요한 이유** — 카카오 refresh token은 2개월짜리 
          -고, 만료가 가까워지면                                         
      132 -새 토큰이 함께 내려옵니다. 그 값을 Secret에 다시 저장해야 하는
          -데 기본 `GITHUB_TOKEN`은                                      
      133 -Secret을 수정할 권한이 없습니다. PAT를 안 만들면 워크플로가 경
          -고만 남기므로,                                                
      134 -두 달에 한 번 `get_kakao_token.py`로 수동 재발급하면 됩니다.  
      165 +키워드마다 요청해봐야 같은 데이터를 4번 받는 셈이라 `keyword_s
          +earch: false` 설정을 추가해 1회만 요청하도록 했다. 주당 요청이
          + 4회 → 1회로 줄었다.                                          
      166  
      136 -**알아둘 것 두 가지**                                         
      137 -- 스케줄 실행은 정시에서 수십 분 밀릴 수 있습니다 (깃허브 부하
          -)                                                             
      138 -- **저장소에 60일간 활동이 없으면 스케줄이 자동 비활성화됩니다
          -.** 메일이 오니 그때                                          
      139 -  Actions 탭에서 다시 켜면 됩니다                             
      167 +### 4. Gemini 503으로 40건이 조용히 탈락했다                  
      168  
      141 -로컬에서 돌리고 싶다면 `crontab -e`에 한 줄이면 됩니다:       
      169  ```
      143 -0 9 * * 1 cd /path/to/10_career_information && venv/bin/python
          - -m src.main >> cron.log 2>&1                                 
      170 +[ERROR] 선별 실패 (배치 1): 503 UNAVAILABLE — high demand     
      171  ```
      172  
      146 -## 운영하면서 터지는 것들                                     
      173 +배치 하나(40건)가 통째로 중립 점수 50점 폴백이 됐다. `min_scor
          +e`가 60이라 **그 40건은 아무 알림 없이 후보에서 빠졌다.** 파이
          +프라인은 정상 종료했다.                                       
      174  
      148 -**조용한 0건** — 크롤러의 가장 위험한 실패는 에러가 아니라 빈 
          -결과입니다.                                                   
      149 -셀렉터가 깨지면 예외 없이 0건이 나오고, 봇은 "새 공고 없음"을 
          -매주 성실하게                                                 
      150 -보냅니다. 그래서 수집 이상이 감지되면 별도 경고 메시지를 카톡 
          -으로 보내도록 해뒀습니다                                      
      151 -(`_warn_if_unhealthy`). 이 알림이 오면 `inspect_page.py`부터  
          -돌리세요.                                                     
      175 +크롤링 단계에서 경계하던 "조용한 실패"가 채점 단계에서 똑같이 
          +재현된 것이다. 503·429·500을 8초 → 20초로 물러서며 재시도하도 
          +록 고쳤다.                                                    
      176  
      153 -**refresh token 만료 (2개월)** — 두 번째로 흔한 사망 원인. 카 
          -카오는 남은 유효기간이                                        
      154 -1개월 미만일 때만 새 refresh token을 함께 내려줍니다. 봇은 그 
          -값을 받으면                                                   
      155 -`new_refresh_token.txt`에 써두지만, **그 파일을 `.env`로 되돌 
          -리는 건 아직 수동입니다.**                                    
      156 -로그에 `새 refresh token 발급됨`이 뜨면 그 값을 `.env`의 `KAKA
          -O_REFRESH_TOKEN`에                                            
      157 -옮기세요. 안 옮기면 두 달 뒤 발송이 멈춥니다.                 
      177 +### 5. 세대마다 다른 LLM 파라미터                             
      178  
      159 -**주 1회의 대가** — 크롤링은 실행 시점의 스냅샷입니다. 화요일 
          -에 올라와서 금요일에                                          
      160 -마감된 공고는 다음 월요일에 이미 목록에 없습니다. 주 1회는 이 
          -손실을 감수하는 대신                                          
      161 -알림을 줄이는 선택입니다. 놓치기 싫다면 수집만 매일 돌리고 발 
          -송만 주 1회로 나누는                                          
      162 -구조로 바꿔야 합니다.                                         
      179 +`gemini-2.5-flash`가 신규 키에 404를 반환해 모델을 올렸더니,  
          +이번엔 thinking 설정에서 400이 났다.                          
      180  
      164 -**카카오 템플릿 한도** — 이게 발송 형태를 결정합니다.         
      181 +| 세대 | thinking 끄는 법 |                                   
      182 +|---|---|                                                     
      183 +| Gemini 3.x | `thinking_level="low"` (`thinking_budget`을 주 
          +면 400) |                                                     
      184 +| Gemini 2.x | `thinking_budget=0` (`thinking_level`을 모름) |
      185  
      186 +thinking을 안 끄면 출력 토큰을 추론에 다 쓰고 본문이 빈 채로  
          +돌아온다. 이 작업은 추론보다 대조·요약이라 꺼도 품질 손해가 거
          +의 없다.                                                      
      187 +                                                              
      188 +모델을 바꿔도 죽지 않도록, 400이 나면 다음 방식으로 낮춰가며  
          +시도하고 성공한 방식을 기억하게 했다.                         
      189 +                                                              
      190 +### 6. 알림 형태는 플랫폼 제약이 결정한다                     
      191 +                                                              
      192 +"공고 10건을 한 메시지에" 라는 요구로 시작했지만 카카오 한도가
          + 그걸 막았다.                                                 
      193 +                                                              
      194  | 템플릿 | 한도 |
      195  |---|---|
      196  | 텍스트 | 200자, 링크 1개 |
      169 -| 리스트 | 항목 **2~3개**, 항목마다 링크 |                    
      197 +| 리스트 | 항목 2~3개, 항목마다 링크 |                        
      198  | 피드 | 항목 5개지만 각 6~16자 |
      199  
      172 -공고를 한 통에 몰아넣으면 개별 링크가 사라져 클릭해 지원할 수 
          -없습니다. 그래서                                              
      173 -리스트 템플릿으로 3건씩 묶습니다. 10건이면 4통입니다. `content
          -s`는 최소 2개라                                               
      174 -3+3+3+1이 안 되므로 코드가 3+3+2+2로 재배분합니다 (`notifier._
          -group`).                                                      
      200 +공고 1건을 최소 표기해도 20자다. 10건이면 200자를 그대로 다 쓴
          +다. 게다가 **텍스트 템플릿은 링크가 1개**라 한 통에 몰면 개별 
          +공고로 갈 수가 없다.                                          
      201  
      176 -`max_notify`를 올리면 통수가 늘어납니다. 15건이면 5통입니다.  
      202 +리스트 템플릿(3건 묶음)을 구현해 발송까지 성공시켰지만, 묶인  
          +항목은 눌러도 이동하는 느낌이 약해 **건당 1통 + 본문 링크 노출
          +**로 되돌렸다. 알림의 목적은 읽는 것이 아니라 누르는 것이라고 
          +판단했다.                                                     
      203  
      178 -## 튜닝                                                       
      204 +여기서 또 하나 걸렸다. 사람인 목록 URL이 **239자**라 200자 제 
          +한을 URL 혼자 넘긴다. ID만으로 짧은 정규 URL을 재구성하도록 고
          +쳤다.                                                         
      205  
      180 -알림 품질은 사실상 `config.yaml`의 `profile` 문단 품질과 같습 
          -니다.                                                         
      181 -- 원하지 않는 공고가 오면 → "관심 낮음" 목록에 추가           
      182 -- 너무 적게 오면 → `min_score` 낮추기, `keywords` 추가        
      183 -- 무료 등급 한도에 걸리면 → `model: gemini-3.5-flash-lite`    
      206 +```                                                           
      207 +239자  .../relay/view?view_type=search&rec_idx=54519931&locati
          +on=ts&searchword=...&search_uuid=...                          
      208 + 60자  .../jobs/view?rec_idx=54519931                         
      209 +```                                                           
      210  
      211 +그래도 URL이 길어질 경우를 대비해, 제목 자리가 20자 미만이면  
          +본문에서 URL을 빼고 버튼만 남긴다. 잘린 URL로 깨진 링크를 만드
          +는 것보다 낫다.                                               
      212 +                                                              
      213 +### 7. 토큰은 발급됐는데 권한이 없었다                        
      214 +                                                              
      215 +카카오 발송이 403으로 실패했다.                               
      216 +                                                              
      217 +```json                                                       
      218 +{"msg":"insufficient scopes.","code":-402,                    
      219 + "required_scopes":["talk_message"], "allowed_scopes":[]}     
      220 +```                                                           
      221 +                                                              
      222 +토큰 발급도, 갱신도 성공한 상태였다. 스코프를 직접 조회해보니 
          +원인이 나왔다.                                                
      223 +                                                              
      224 +```                                                           
      225 +talk_message   agreed=False   using=True                      
      226 +```                                                           
      227 +                                                              
      228 +콘솔의 동의항목 설정은 켜져 있는데(`using`), 사용자가 실제로  
          +동의하지 않은 것(`agreed`). 이미 로그인돼 있으면 동의 화면이  
          +건너뛰어지면서 이렇게 발급된다.                               
      229 +                                                              
      230 +**문제는 이게 두 달 뒤에야 드러난다는 점이다.** 발급 스크립트 
          +가 `prompt=login`으로 동의 화면을 매번 띄우고, 발급 직후 스코 
          +프를 검증해 실패로 처리하도록 고쳤다.                         
      231 +                                                              
      232 +> 덧붙여, 카카오는 메시지의 링크 도메인이 앱에 등록돼 있어야  
          +한다. 등록되지 않은 도메인은 링크가 동작하지 않는다. 콘솔의 [ 
          +제품 링크 관리]에 수집 대상 도메인을 등록해야 한다.           
      233 +                                                              
      234 +---                                                           
      235 +                                                              
      236 +## 데이터 취급                                                
      237 +                                                              
      238 +수집 결과는 Supabase에 들어가고, 테이블에 RLS를 켜두었다. 봇은
          + `service_role` 키로 접근한다. **기본값이 비공개**다.         
      239 +                                                              
      240 +개인이 구직 목적으로 수집해 혼자 보는 것과, 수집한 공고를 공개
          +된 곳에 올리는 것은 법적 성격이 다르다. 채용정보 크롤링으로 데
          +이터베이스제작자 권리 침해가 인정된 대표 판례(잡코리아 v. 사람
          +인)도 수집 자체보다 **자사 사이트에 재게재한 부분**이 쟁점이었
          +다.                                                           
      241 +                                                              
      242 +이 저장소는 **코드만 공개하고 데이터는 공개하지 않는다.** Supa
          +base 테이블에 익명 `select` 정책을 여는 순간 성격이 달라진다. 
      243 +                                                              
      244 +`service_role` 키는 RLS를 우회하는 관리자 키다. `.env`는 `.git
          +ignore`에 있고, 커밋 전 비밀값 스캔을 거쳤다.                 
      245 +                                                              
      246 +---                                                           
      247 +                                                              
      248  ## 구조
      249  
      250  ```
      251  src/
      189 -  crawler/session.py       정중한 HTTP 세션 (지연·robots·백오 
          -프·중단)                                                      
      252 +  crawler/session.py       정중한 HTTP 세션 (지연·robots·백오 
          +프·403 중단)                                                  
      253    collectors/
      254      base.py                Job 스키마 + 수집기 인터페이스
      192 -    crawl_base.py          크롤링 베이스 (침묵 실패 감지)     
      193 -    generic_crawler.py     설정만으로 굴러가는 범용 크롤러 (ht
          -ml/json)                                                      
      194 -    saramin.py             공식 API 수집기 (승인 시 사용)     
      195 -    wanted.py              공식 API 수집기                    
      196 -    work24.py              워크넷 공공데이터 API              
      255 +    crawl_base.py          크롤링 베이스 (조용한 0건 감지)    
      256 +    generic_crawler.py     설정 주도 범용 크롤러 (html/json)  
      257 +    saramin.py             사람인 공식 API                    
      258 +    wanted.py              원티드 공식 API                    
      259 +    work24.py              워크넷(고용24) 공공데이터 API      
      260    store.py                 Supabase, 2단계 중복제거
      198 -  ranker.py                Gemini 배치 채점·요약              
      199 -  notifier.py              카톡 리스트 템플릿 발송 + 토큰 갱신
      261 +  ranker.py                Gemini 배치 채점 (재시도·세대별 파 
          +라미터 흡수)                                                  
      262 +  notifier.py              카톡 발송 + 토큰 갱신              
      263    main.py                  파이프라인
      264  scripts/
      265    inspect_page.py          셀렉터 탐색·검증
      203 -  get_kakao_token.py       토큰 최초 발급                     
      204 -sql/                                                          
      205 -  schema.sql               Supabase 테이블 (최초 1회 실행)    
      266 +  get_kakao_token.py       토큰 발급 (스코프 검증 포함)       
      267 +sql/schema.sql             Supabase 테이블                    
      268 +.github/workflows/         주 1회 자동 실행                   
      269  ```
      270 +                                                              
      271 +---                                                           
      272 +                                                              
      273 +## 셋업                                                       
      274 +                                                              
      275 +<details>                                                     
      276 +<summary>펼치기</summary>                                     
      277 +                                                              
      278 +### 1. 셀렉터 검증                                            
      279 +                                                              
      280 +```bash                                                       
      281 +pip install -r requirements.txt                               
      282 +python scripts/inspect_page.py saramin "LLM 엔지니어" --dump  
      283 +```                                                           
      284 +                                                              
      285 +잡힌 건수와 필드값이 출력된다. 0건이면 저장된 HTML에서 실제 클
          +래스명을 확인해 `config.yaml`만 고친다.                       
      286 +                                                              
      287 +0건의 원인은 보통 셋 중 하나다.                               
      288 +- 셀렉터가 틀림 → HTML에서 실제 클래스명 확인                 
      289 +- SPA라 JS가 목록을 그림 → `mode: json`으로 전환. 개발자도구 N
          +etwork → Fetch/XHR에서 목록 요청을 찾는다. **JSON 모드가 가능 
          +하면 항상 그쪽이 낫다** — 요청 수도 적고 마크업 변경에 안 깨진
          +다                                                            
      290 +- 봇 차단 페이지 → 저장된 HTML 앞부분 확인                    
      291 +                                                              
      292 +### 2. 카카오                                                 
      293 +                                                              
      294 +```bash                                                       
      295 +python scripts/get_kakao_token.py                             
      296 +```                                                           
      297 +                                                              
      298 +사전 준비: 카카오 로그인 활성화, Redirect URI 등록, `talk_mess
          +age` 동의항목 ON, [제품 링크 관리]에 수집 대상 도메인 등록. ' 
          +나에게 보내기'는 권한 심사가 필요 없다.                       
      299 +                                                              
      300 +### 3. Supabase                                               
      301 +                                                              
      302 +1. [supabase.com](https://supabase.com)에서 프로젝트 생성 (무 
          +료 등급)                                                      
      303 +2. SQL Editor에 `sql/schema.sql` 붙여넣고 Run                 
      304 +3. Project Settings → API에서 **Project URL**과 `service_role`
          + 키를 `.env`에                                                
      305 +                                                              
      306 +> Project URL을 넣어야 한다. REST 엔드포인트(`/rest/v1`)를 복 
          +사하면 클라이언트가 경로를 또 붙여 `PGRST125`가 난다. (코드가 
          +경고와 함께 잘라내긴 한다.)                                   
      307 +                                                              
      308 +### 4. 실행                                                   
      309 +                                                              
      310 +```bash                                                       
      311 +cp .env.example .env                                          
      312 +python -m src.main --no-llm --dry-run   # 수집만              
      313 +python -m src.main --dry-run            # 채점까지, 카톡 안 감
      314 +python -m src.main                      # 실제 발송           
      315 +```                                                           
      316 +                                                              
      317 +### 5. 자동 실행                                              
      318 +                                                              
      319 +`.github/workflows/weekly.yml`이 매주 월요일 09:00 KST에 돈다.
          + 저장소 Settings → Secrets에 `GEMINI_API_KEY`, `KAKAO_REST_API
          +_KEY`, `KAKAO_REFRESH_TOKEN`, `SUPABASE_URL`, `SUPABASE_SERVIC
          +E_KEY`를 등록한다.                                            
      320 +                                                              
      321 +첫 실행은 Actions 탭에서 수동으로. `dry_run`이 기본 체크라 카 
          +톡은 안 간다.                                                 
      322 +                                                              
      323 +**Actions 러너는 Azure IP를 쓴다.** 상용 채용 사이트가 이 대역
          +을 차단할 수 있고, 그러면 403이 뜨며 해당 소스를 포기한다(설계
          +된 동작). 그 경우 우회하지 말고 공식 API로 전환하면 된다 — 워 
          +크넷 API는 자동 승인이라 즉시 쓸 수 있고 IP를 가리지 않는다.  
      324 +                                                              
      325 +`GH_PAT`(repo 권한)을 등록해두면 카카오 refresh token이 갱신될
          + 때 Secret을 자동으로 덮어쓴다. 없으면 경고만 남으므로 두 달에
          + 한 번 수동 재발급이 필요하다.                                
      326 +                                                              
      327 +> 저장소에 60일간 활동이 없으면 깃허브가 스케줄을 자동 비활성 
          +화한다.                                                       
      328 +                                                              
      329 +</details>                                                    
      330 +                                                              
      331 +---                                                           
      332 +                                                              
      333 +## 튜닝                                                       
      334 +                                                              
      335 +알림 품질은 사실상 `config.yaml`의 `profile` 문단 품질과 같다.
          + 프롬프트 엔지니어링이 아니라 **자기소개를 정확히 쓰는 일**에 
          +가깝다.                                                       
      336 +                                                              
      337 +- 원하지 않는 공고가 오면 → "관심 낮음" 목록에 추가           
      338 +- 너무 적게 오면 → `min_score` 낮추기, `keywords` 추가        
      339 +- 무료 등급 한도에 걸리면 → `model: gemini-3.5-flash-lite`    
      340 +                                                              
      341 +---                                                           
      342 +                                                              
      343 +## 알려진 한계                                                
      344 +                                                              
      345 +**주 1회 실행의 대가** — 크롤링은 실행 시점의 스냅샷이다. 화요
          +일에 올라와 금요일에 마감된 공고는 다음 월요일에 이미 목록에  
          +없다. 알림 빈도를 줄이는 대신 이 손실을 감수한 선택이다. 수집 
          +만 매일 돌리고 발송만 주 1회로 나누면 해결되고, `notified_at I
          +S NULL`이 그대로 대기열이 되므로 구조 변경은 크지 않다.       
      346 +                                                              
      347 +**발송 전 크래시 시 유실** — 저장이 채점·발송보다 먼저 일어나 
          +는데 중복 판정은 `notified_at`을 보지 않는다. 발송 직전에 죽으
          +면 그 공고들은 다음 주에 "이미 본 공고"로 걸러진다. `filter_ne
          +w`가 미발송 건을 후보로 되살리도록 고쳐야 한다.               
      348 +                                                              
      349 +**유사 중복** — 같은 회사가 사실상 같은 공고를 제목만 살짝 바 
          +꿔 여러 번 올리면(`(신입 가능)` / `신입`) `dedup_hash`가 못 잡
          +는다. 실측에서 상위 10건 중 2칸을 같은 공고가 차지했다. 제목  
          +정규화를 강화하면 잡히지만 다른 공고를 잘못 묶을 위험도 커진다
          +.                                                             
      350 +                                                              
      351 +**링커리어의 낮은 적합도** — 검색이 동작하지 않아 사실상 "최신
          + 채용 목록"을 받는다. 24건 중 유의미한 건 1건 수준이라 채점 토
          +큰이 낭비된다. GraphQL 엔드포인트를 찾아 붙이는 것이 다음 과제
          +.                                                             

  Ran 1 shell command (ctrl+o to expand)

⏺ README를 포트폴리오 형식으로 재작성했다. 351줄, 앵커 링크 정상, 옛 구조 잔재
  없음.

  바꾼 관점

  기존은 사용 설명서였다. "이렇게 설치하고 이렇게 쓰세요."

  포트폴리오 README가 보여줘야 하는 건 다르다. 읽는 사람은 채용 담당자나
  엔지니어이고, 알고 싶은 건 사용법이 아니라 이 사람이 어떻게 판단하는가다.
  그래서 설치 절차는 <details>로 접고, 판단 근거를 앞으로 뺐다.

  구조

  왜 만들었나 — 문제 정의부터. "검색이 아니라 걸러내기가 문제였고, 신입 공고는
  제목에 '신입'이라고 안 쓴다. 키워드 매칭으로 안 되니 LLM을 붙였다." 도구
  선택에 이유가 있다는 걸 먼저 보여준다.

  실제 실행 결과 — 실측 수치와 상위 결과 표. 마지막 행에 우아한형제들 마케팅
  데이터 분석가 30점을 넣었다. 높은 점수보다 낮은 점수가 이 봇의 가치를 증명한다
  — 제목에 키워드가 있는데도 걸러냈다는 게 핵심이라서.

  설계에서 신경 쓴 것 — 5개. 크롤링 예절, 설정 주도 크롤러, 조용한 실패 감지,
  2단계 중복제거, 배치 채점.

  실제로 부딪힌 문제들 — 7개. 이 섹션이 제일 강하다고 봤다. 완성된 결과보다
  디버깅 과정이 실력을 더 잘 보여주고, 전부 이번에 실제로 겪은 것이다.

  1. search_uuid 때문에 40건이 같은 ID
  2. "신입"을 넣으면 신입 공고를 놓침 (20건 → 0건)
  3. 검색어가 무시되는 사이트 ('데이터 분석가' vs '용접' 24/24 동일)
  4. Gemini 503으로 40건 조용히 탈락
  5. 세대별 thinking 파라미터 차이
  6. 카카오 200자 제한이 알림 형태를 결정
  7. 토큰은 있는데 권한이 없음 (agreed=False, using=True)

  공통점을 명시했다 — 대부분 에러가 안 나는 종류였다는 것. 프로젝트 전체를
  관통하는 주제("조용한 실패")와 연결되고, 1번과 4번은 서로 참조하도록 앵커를
  걸었다.

  알려진 한계 — 4개를 솔직하게 적었다. 발송 전 크래시 유실, 유사 중복, 주 1회의
  대가, 링커리어 적합도. 한계를 아는 것과 모르는 것은 다르고, 각각 해결 방향까지
  적어뒀다.

  정확도

  옛 구조 잔재를 전부 걷어냈다 — "리스트 3건 × 4통"(지금은 건당 1통),
  "SQLite"(Supabase), "매일 아침"(주 1회), "원티드·링커리어는 enabled:
  false"(지금 켜짐), notifier._group(제거됨).

  Supabase Project URL 함정과 카카오 도메인 등록처럼 이번에 실제로 막혔던 지점도
  셋업에 주석으로 넣었다.

  ---
  한 가지는 확인해주셔야 한다. 결과 표의 바이트사이즈 98점 "부산 근무지" 항목 —
  프로필에 "수도권·부산, 대구 선호"라고 되어 있어 모델이 부산을 가점 요인으로
  봤다. 실제로 부산 근무가 가능하신 게 맞다면 그대로 두면 되고, 아니면 프로필
  문구를 조정하는 게 낫다. 알림 품질이 그 문단에 직결된다.

✻ Sautéed for 3m 15s