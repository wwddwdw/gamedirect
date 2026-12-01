# 🎬 유튜브 스크립트 번역 보고서 AI

유튜브 링크를 붙여넣으면 영상의 스크립트(자막)를 추출하고, Claude AI가 번역하여
**보고서 형식**(개요 · 핵심 요약 · 상세 내용 · 주요 용어 · 결론)으로 정리해 주는 웹 애플리케이션입니다.

## 동작 방식

```
유튜브 링크 입력
   → 자막 추출 (youtube-transcript-api, API 키 불필요)
   → Claude API로 번역 + 보고서 작성 (claude-opus-4-8, 스트리밍)
   → 웹 화면에 실시간 렌더링 / 마크다운 복사·다운로드
```

- 한국어 자막이 있으면 우선 사용하고, 없으면 영어 등 다른 언어 자막(자동 생성 포함)을 가져와 번역합니다.
- 보고서 언어는 한국어 외에 English / 日本語 / 中文 / Español을 선택할 수 있습니다.
- 자막에는 타임스탬프가 포함되어, 보고서의 각 섹션에 해당 구간이 표기됩니다.

## 설치 및 실행

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. API 키 설정 (https://console.anthropic.com 에서 발급)
cp .env.example .env
# .env 파일을 열어 ANTHROPIC_API_KEY 값을 입력

# 3. 서버 실행
uvicorn app.main:app --reload

# 4. 브라우저에서 접속
# http://localhost:8000
```

## 프로젝트 구조

```
app/
  main.py        # FastAPI 서버, SSE 스트리밍 엔드포인트
  transcript.py  # 유튜브 링크 → 비디오 ID → 자막 추출
  report.py      # Claude API 호출 (번역 + 보고서 생성)
static/
  index.html     # 웹 UI (외부 라이브러리 없이 동작)
```

## 참고 사항

- 자막이 아예 없는 영상(자막 비활성화)은 처리할 수 없습니다.
- 클라우드 서버(AWS 등)에 배포하면 유튜브가 데이터센터 IP를 차단하는 경우가 있습니다.
  이때는 `.env`에 `YT_HTTPS_PROXY=http://user:pass@proxy-host:port` 형식으로
  프록시를 설정하면 자막 요청이 프록시를 경유합니다.
- 자동 생성 자막의 오탈자는 AI가 문맥에 맞게 교정하여 번역합니다.
- 시스템 프롬프트에 프롬프트 캐싱을 적용하여 반복 사용 시 비용이 절감됩니다.

---

# 📈 투자대회 AI 에이전트 (`invest_agent`)

모의 투자대회에 참가하는 Claude 기반 트레이딩 에이전트입니다. 한 번 실행하면 한 "턴"을
수행합니다: 포트폴리오 점검 → 시세·기술지표·뉴스 조사 → 주문 → 저널 기록.

```
python -m invest_agent run 005930.KS 000660.KS AAPL
   → Claude (claude-opus-5-5, 툴 사용)
        get_portfolio / get_quote / get_price_history / web_search
        place_order ──▶ RiskManager 검증 ──▶ 모의 체결 (실제 현재가)
        write_journal (다음 세션에 전달되는 기억)
   → invest_data/portfolio.json 에 현금·보유종목·거래내역·수익곡선 저장
```

## 핵심 설계

- **가격은 코드가 정합니다.** 모델은 종목·방향·수량만 정하고, 체결 가격은 항상 시스템이 조회한 현재가입니다.
- **리스크 한도는 코드가 강제합니다.** 종목당 최대 비중, 최소 현금 비율, 최대 종목 수, 당일 손실·낙폭 한도,
  세션당 주문 수를 넘는 매수는 거부되고 허용 수량이 모델에게 반환됩니다. 매도는 항상 허용됩니다.
- **공매도·레버리지 불가**, 수수료·매도세 반영.
- **저널이 기억입니다.** 세션마다 판단 근거와 다음 체크포인트를 기록하고 다음 세션에 전달합니다.

## 사용법

```bash
pip install -r requirements.txt
cp .env.example .env                       # ANTHROPIC_API_KEY 입력

python -m invest_agent init --cash 100000000          # 초기자금 1억으로 포트폴리오 생성
python -m invest_agent run 005930.KS 000660.KS AAPL   # 세션 1회 실행
python -m invest_agent run --dry-run 005930.KS        # 주문을 반영하지 않고 판단만 확인
python -m invest_agent status                         # 포트폴리오 현황
python -m invest_agent trades                         # 거래내역
python -m invest_agent journal                        # 에이전트 저널
```

- 티커는 yfinance 형식입니다: 코스피 `005930.KS`, 코스닥 `035720.KQ`, 미국 `AAPL`.
- 대회 규칙(투자 가능 종목, 기간, 평가 방식 등)은 텍스트 파일로 써서 `--note-file rules.txt` 로 넘기면
  시스템 프롬프트에 포함됩니다. 한 번만 적용할 지시는 `--note "..."` 를 쓰세요.
- 매일 장 마감 후 자동 실행하려면 cron 등에 `python -m invest_agent run ...` 을 등록하세요.
- 리스크 한도와 모델 설정은 `.env` 의 `RISK_*`, `INVEST_*` 로 조정합니다.

## 구조

```
invest_agent/
  config.py     # 에이전트·리스크 설정
  market.py     # 시세·기술지표 (yfinance)
  portfolio.py  # 모의투자 포트폴리오 + JSON 저장
  risk.py       # 리스크 규칙 검증
  agent.py      # Claude 툴 사용 에이전트
  __main__.py   # CLI
tests/test_invest_agent.py   # python -m unittest tests.test_invest_agent
```

## 주의

- 이 에이전트는 **모의투자(페이퍼 트레이딩)** 용입니다. 대회가 자체 주문 API를 제공한다면
  `agent.py` 의 `place_order` 체결 부분을 그 API 호출로 바꾸면 됩니다.
- yfinance 시세는 지연될 수 있고 장중 체결가와 다를 수 있습니다.
- AI의 판단은 투자 조언이 아니며 수익을 보장하지 않습니다.
