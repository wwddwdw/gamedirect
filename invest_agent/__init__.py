"""투자대회 참가용 AI 트레이딩 에이전트 패키지.

- market.py    : 시세/지표 조회 (yfinance)
- portfolio.py : 모의투자 포트폴리오 상태 (현금·보유종목·거래내역) + JSON 저장
- risk.py      : 코드로 강제하는 리스크 규칙 (포지션 한도·손절·일일 손실 한도)
- agent.py     : Claude 툴 사용 에이전트 (분석 → 판단 → 주문 → 저널)
- __main__.py  : CLI (init / run / status / trades)
"""
