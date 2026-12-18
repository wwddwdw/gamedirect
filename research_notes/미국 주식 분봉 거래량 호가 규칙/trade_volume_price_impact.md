# 체결 거래량·부호 있는 체결흐름(signed trade flow)과 이후 장중 가격: 가격충격의 크기·지속 시간·되돌림 (미국 주식 정규장)

> **검증 수준 안내 (보고서 작성자용)**
> - 이번 세션에서는 원문 직접 열람(WebFetch)이 네트워크 허용목록 문제로 막혔다(arxiv.org, escholarship.org 해석 실패). 따라서 아래 수치는 모두 **검색 결과에 노출된 초록·요약·2차 요약**에서 확인한 것이며, 논문 본문 표(회귀계수, t-통계량, R²)는 직접 확인하지 못했다. 표 수준 수치가 필요한 곳은 각 절의 Gaps에 "미검증"으로 적었다.
> - 각 항목 앞 태그: **[예측]** = t 시점 신호 → t+1 이후 수익률, **[동시]** = 같은 구간 안에서의 관계(매매에 직접 쓸 수 없음), **[일/주]** = 일별·주별 자료(분봉 아님), **[미국 외]** = 미국 주식이 아닌 시장.
> - 용어: 주문 불균형(OIB, order imbalance) = 매수 주도 체결량 − 매도 주도 체결량. 메타오더(metaorder) = 한 기관이 여러 번에 나눠 집행하는 하나의 큰 주문.

---

## 1. 주문 불균형(부호 있는 체결량)은 이후 수익률을 몇 분 동안 예측하는가 (Chordia–Roll–Subrahmanyam 계열과 최근 재검증)

### Takeaway
"매수가 많이 들어온 뒤 가격이 계속 오르는" 예측 구간은 실제로 존재했지만 매우 짧고, 시간이 갈수록 줄었다: NYSE 대형주 기준 1996년 약 30분 → 1999년 약 10분 → 2002년 약 5분이며, 이후 1분 단위(1996–2010)에서도 통계적으로는 유의하나 최근(2018–2023 SPY) 자료에서는 짧은 시차의 조건부 반응이 거의 0에 가깝다. 반면 같은 구간 안에서의(동시) 관계는 매우 강하므로, "거래량 많고 올랐다"는 사후 관찰과 "다음 봉도 오른다"는 예측을 구분해야 한다.

### Cited Findings
- **[예측] Chordia, Roll & Subrahmanyam (2005, JFE 76(2):271–292).** 신호: 주문 불균형(매수 주도 체결 − 매도 주도 체결). 표본: NYSE 대형주 150종목. 결과: 수익률의 계열 의존성이 사라지는 데 "5분 초과 60분 미만"이 걸린다. 과거 수익률만으로는 5분 구간에서도 예측력이 거의 없지만, **시차 주문 불균형은 수익률을 예측**했다. 예측이 유의한 구간 길이는 1996년 최대 30분, 1999년 최대 10분, 2002년 최대 5분으로 줄었다. (연도별 30/10/5분 수치는 CFA Institute Digest 요약에서 확인한 2차 출처) — [CFA Institute Digest 요약](https://rpc.cfainstitute.org/research/cfa-digest/2005/11/evidence-on-the-speed-of-convergence-to-market-efficiency-digest-summary); [RePEc 서지](https://ideas.repec.org/a/eee/jfinec/v76y2005i2p271-292.html); [워킹페이퍼](https://escholarship.org/uc/item/8wb6140g)
- **[예측·일] 같은 논문의 일별 결과.** 주문 불균형 자체는 며칠간 지속(양의 자기상관)되지만 일별 수익률에는 계열상관이 거의 없다. 저자 해석: 정교한 투자자가 장중에 불균형에 반대되는 거래를 해서 일 단위에서는 예측 가능성을 없앤다. 최대 30분 정도의 짧은 구간에서는 시장이 강형 효율적이지 않다는 표현도 Digest에 있다 — [CFA Institute Digest 요약](https://rpc.cfainstitute.org/research/cfa-digest/2005/11/evidence-on-the-speed-of-convergence-to-market-efficiency-digest-summary)
- **[예측] Chordia, Roll & Subrahmanyam (2008, JFE 87(2):249–268) "Liquidity and market efficiency".** 신호: 과거 주문흐름(order flow) → 5분 수익률. 표본: 1993–2002년 매일 거래된 NYSE 종목(대형·활발 종목 중심), TAQ 5분 수익률. 결과: 주문흐름에 의한 단기 수익률 예측 가능성은 (a) 호가 스프레드가 좁을 때 약해지고, (b) 최소 호가단위가 1/8 → 1/16 → 소수점(1센트)으로 줄어드는 동안 추세적으로 감소했다. 분산비(variance ratio) 검정상 소수점 체제에서 가격이 랜덤워크에 가장 가까웠고, 틱이 작아질수록 수익률 자기상관이 감소했다. 저자 결론: 유동성이 차익거래를 자극해 효율성을 높인다 — [SSRN 초록](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=794264); [UCLA 워킹페이퍼](https://www.anderson.ucla.edu/documents/areas/fac/finance/21-05.pdf)
- **[일] Chordia & Subrahmanyam (2004, JFE 72:485–518).** 표본: 평균 1,322개 NYSE 종목, 1988–1998, 일별. 결과: 전일 불균형과 익일 수익률의 양(+)의 관계는 **당일 불균형을 통제하면 사라진다**(불균형 자체의 지속성이 원인). 불균형 기반 매매전략은 통계적으로 유의한 수익을 냈다고 초록이 보고 — [RePEc 워킹페이퍼 초록](https://ideas.repec.org/p/cdl/anderf/qt34k8f3pv.html); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X03001752)
- **[예측] Rösch, Subrahmanyam & van Dijk (2017, RFS 30(4):1151–1187) "The Dynamics of Market Efficiency".** 표본: NYSE 전 종목, 1996–2010, **1분 구간** 집계. 결과: 장중 수익률이 시차 주문 불균형 또는 시차 수익률로부터 유의하게 예측된다(이 예측 가능성을 비효율성 지표로 사용). 시차 길이, 계수·R² 수치는 미확인 — [Erasmus 저장소](https://pure.eur.nl/en/publications/the-dynamics-of-market-efficiency/); [워킹페이퍼 PDF](https://mathijsavandijk.squarespace.com/s/market_efficiency_dynamics_full_paper_21June2016.pdf)
- **[예측] Yuferova (2015 job-market paper) "Intraday Return Predictability, Informed Limit Orders, and Algorithmic Trading".** 표본: NYSE 전 종목 2002–2010, 체결 13.6억 건·호가창 갱신 85.4억 건. 결과: 장중 수익률 예측력의 **주된 원천은 시장가(체결)가 아니라 정보를 담은 지정가 주문(호가창)** 이다. 검색 요약상 Rösch 외의 후속 연구로 소개된 결과에서 직전 구간 시장가 주문 불균형(MOIB_{t−1})은 이후 수익률과 양(+)의 관계(어느 논문의 표인지는 미확인). 알고리즘 매매 확대의 효과는 호가창 변수보다 시장가 불균형 쪽에서 더 크게 나타났다 — [논문 PDF](https://c.mql5.com/forextsd/forum/174/intraday_return_predictability_informed_limit_orders_and_algorithmic_trading.pdf); [세미나 초록](https://utilities.tinbergen.nl/?p=50200)
- **[동시] Cont, Kukanov & Stoikov (2014, J. Financial Econometrics 12(1):47–88).** 표본: 미국 50종목, NYSE TAQ. 결과: 짧은 구간의 가격 변화는 주로 최우선 호가의 주문흐름 불균형(OFI)으로 설명되며 관계는 **선형**, 기울기는 호가 잔량(depth)에 **반비례**. OFI가 체결 기반 변수(trade imbalance)보다 설명력이 높다. 이것은 같은 구간 안의 관계다 — [arXiv 1011.6402](https://arxiv.org/abs/1011.6402)
- **[예측] Cont, Cucuringu & Zhang (2023, Quantitative Finance 23(10):1373–1393).** 결과: 시차 OFI(교차 종목 포함)는 미래 수익률 예측을 개선하지만, 이 효과는 **짧은 호라이즌에서만 나타나고 빠르게 소멸**한다 — [arXiv 2112.13213](https://arxiv.org/abs/2112.13213v4)
- **[예측] Vlasiuk & Smirnov (2025, arXiv 2511.06177, 비심사 프리프린트).** 표본: SPY NBBO 호가, 2018.1–2023.12. 신호: 과거 가격 이동("push")의 표준화 크기 → 이후 이동("response"). 결과: 짧은 시차(1~5,000틱)에서는 대부분의 push 크기에서 기대 반응이 0 근처에 몰려 단기 효율성이 높다. 그보다 긴 시차·큰 push에서만 0이 아닌 조건부 반응이 나타난다. 큰 음(−)의 push 뒤 양(+)의 반응이 같은 크기의 양(+)의 push 뒤 반응보다 강하다(매도 충격 뒤 유동성 복원의 비대칭) — [arXiv 2511.06177](https://arxiv.org/abs/2511.06177)
- **[예측, 수익률→수익률] Baule, Schlie & Zhou (2025, CESA Working Paper 14) "The Term Structure of Intraday Return Autocorrelations".** 표본: 미국 주식 고빈도 자료(기간 미확인). 결과: 장중 수익률 자기상관은 평균적으로 대부분 음(−)이다. 1분 미만 호라이즌에서는 0 근처이고 **약 15분 호라이즌에서 최저(반전이 가장 강함)** (검색 스니펫이 "15-"에서 잘려 정확한 범위는 미확인). 소형주일수록 반전이 더 크고 더 긴 호라이즌까지 이어진다. 1분 미만에서는 대형주, 시장 스트레스 시기, **개장 후 첫 30분**에 지속(continuation)이 나타난다 — [CESA WP 14](https://www.fernuni-hagen.de/igas/docs/cesa_wp_14.pdf)
- **[예측, 30분 단위] Heston, Korajczyk & Sadka (2010, Journal of Finance).** 표본: NYSE TAQ, 하루를 30분 13구간으로 분할. 결과: 장중 수익률은 직전 구간들과 음(−)의 관계(반전이 몇 시간 지속; 원인은 bid-ask bounce와 유동성 복원 부족). 반대로 **정확히 하루의 배수 시차(같은 시각)** 에서는 수익률이 지속되며 최소 40거래일 이어진다. 거래량·주문 불균형·변동성도 비슷한 패턴을 보이지만 수익률 패턴을 설명하지는 못한다 — [arXiv 1005.3535](https://arxiv.org/pdf/1005.3535)
- **[예측, 시장 전체] Gao, Han, Li & Zhou (2018, JFE 129(2):394–414) "Market intraday momentum".** 표본: SPY(S&P 500 ETF) 1993–2013. 신호: 첫 30분 수익률(전일 종가 대비) → 마지막 30분 수익률. 효과: 표본 내 예측 R² 약 1.6%(직전 30분 수익률 추가 시 2.6% — 초안 수치), 표본 외 R² 1.2%. **변동성과 거래량이 높은 날일수록 예측력이 강하다** — [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414); [저자 PDF](https://www3.nd.edu/~zda/intramom.pdf)

### Inferences
- 일반 투자자 질문에 대한 답의 뼈대: (1) 매수 우위와 가격 상승은 **같은 봉 안에서** 강하게 같이 움직인다. (2) **다음 봉 이후**로의 예측력은 통계적으로는 존재하지만, 유의 구간이 30분(1996) → 10분(1999) → 5분(2002)으로 줄었고 2010년대 이후 대형 유동주에서는 초~수 분 이하로 추정된다(2002년 이후 구간 길이를 CRS 방식으로 재측정한 미국 연구는 찾지 못했으므로 이것은 추론이다).
- 과거 "수익률"만 보면 장중에는 지속보다 **반전**이 평균적이다(약 15분에서 가장 강함). 즉 "매수 불균형"이라는 정보와 "가격이 올랐다"는 정보는 다르다: 불균형은 아주 짧게 지속 방향을 가리키고, 가격 움직임 자체는 되돌림 쪽이 우세하다.
- 효과 크기가 스프레드·수수료보다 큰지에 대한 본문 수치는 확인하지 못했다. CRS(2008)가 "스프레드가 좁을수록 예측력이 약하다"고 한 점, Zawadowski 외(4절)에서 NYSE는 스프레드 확대가 역추세 수익을 대부분 없앴다는 점을 보면, 통계적 유의성이 개인의 실현 가능 수익을 뜻하지는 않는다.
- 예측력의 원천이 체결보다 호가창(지정가 주문) 쪽이라는 Yuferova, Cont 계열 결과는 "체결 거래량만 본 규칙"이 "호가 잔량까지 본 규칙"보다 약하다는 것을 시사한다.

### Gaps
- CRS(2005)의 구간별(5·10·15·30·60분) 회귀계수, t-통계량, R², 매매전략 수익률은 본문 표를 열람하지 못해 **미검증**. 30/10/5분 수치는 CFA Digest 2차 요약 기준이다.
- CRS(2002, JFE 65:111–130, "Order imbalance, liquidity, and market returns")의 구체 내용은 이번 세션에서 확인하지 못했다. 조사자 기억으로는 일별·NYSE 시장 전체 자료에서 "시장 하락 뒤 불균형이 증가(역추세적 주문), 시장 수익률은 동시·시차 불균형에 강하게 영향받고, 큰 음의 불균형·큰 하락일 뒤에는 반전"이라는 초록이지만 **미검증**이므로 인용 전 확인 필요([ScienceDirect 초록 페이지](https://www.sciencedirect.com/science/article/abs/pii/S0304405X02001368)).
- 2010년대~2020년대 미국 개별주식에 대해 "시차 체결 불균형이 몇 분까지 유의한가"를 직접 재측정한 심사 논문은 찾지 못했다. Rösch 외(2017)는 2010년까지, Vlasiuk & Smirnov(2025)는 SPY 한 종목·가격 push 기준이다.
- Cont–Kukanov–Stoikov의 R² 수치(조사자 기억: 10초 구간 평균 약 65%)와 Cont–Cucuringu–Zhang의 표본(조사자 기억: Nasdaq-100, 2017–2019)·예측 R²는 검색 결과에서 확인되지 않아 **미검증**.

---

## 2. 체결 방향의 지속성(장기기억)과 그것이 가격 예측으로 이어지지 않는 이유

### Takeaway
매수 체결 뒤에는 매수 체결이 올 확률이 높고 이 지속성은 수천 건의 체결(수 시간~수일)에 걸쳐 멱함수로 천천히 줄어든다. 그러나 원인은 주로 한 기관의 주문 분할이고, 개별 체결의 가격충격이 시간이 지나며 소멸(transient impact)하며 유동성이 반대편에서 적응하기 때문에 가격은 거의 랜덤워크로 남는다. 즉 "다음 체결 방향"은 예측 가능해도 "다음 가격 방향"은 거의 예측되지 않는다.

### Cited Findings
- **[미국 외: 런던] Lillo & Farmer (2004).** 신호: 주문 부호(매수 +1 / 매도 −1). 결과: 부호의 자기상관은 τ^(−α), **α ≈ 0.6**(Hurst 지수 H ≈ 0.7)의 장기기억 과정. τ는 시계 시간이 아니라 **사건(주문) 수**로 잰 시차. 시장가·지정가·취소 주문 모두에서 성립. 부호의 변동은 체결 크기·유동성의 반(反)상관 변동으로 상쇄되어 수익률은 백색잡음에 가까워진다 — [arXiv cond-mat/0311053](https://arxiv.org/abs/cond-mat/0311053)
- **[미국 외: 파리] Bouchaud, Gefen, Potters & Wyart (2004, Quantitative Finance 4:176–190).** 모형: 현재 가격 = 과거 모든 체결의 충격의 합이며 각 충격은 시간에 따라 감소하는 "전파자(propagator)"로 전달된다. 결과: 시장은 가격이 순수 확산(diffusive)하고 평균 반응함수가 거의 일정한 "임계점"에 있다. 체결 한 건의 정보 함량은 평균적으로 매우 작다 — [arXiv cond-mat/0307332](https://arxiv.org/abs/cond-mat/0307332)
- **전파자 소멸 지수 관계.** 부호 자기상관이 멱함수(지수 γ)로 줄면 가격 효율성(무예측성)을 유지하기 위해 개별 충격도 멱함수 l^(−β)로 줄어야 하며 **β ≈ (1−γ)/2**. Gatheral은 Bouchaud 외(2004)의 충격 소멸 지수 추정치를 약 0.4로 인용한다(주의: 논문마다 γ·β 기호가 반대로 쓰여 혼동 여지가 있음) — [Gatheral, "No-Dynamic-Arbitrage and Market Impact"](https://scispace.com/pdf/no-dynamic-arbitrage-and-market-impact-qft5di1fh4.pdf); [Bouchaud, Farmer & Lillo (2009) 리뷰](https://www.cfm.com/wp-content/uploads/2022/12/165-2008-How-markets-slowly-digest-changes-in-supply-and-demand.pdf)
- **[미국 외: 런던] Tóth, Palit, Lillo & Farmer (2015, JEDC 51:218–239).** 자료: LSE 회원사 식별코드. 결과: **수 시간 이내 시간척도에서 주문흐름 지속성은 압도적으로 한 투자자의 주문 분할(splitting) 때문이며 군집행동(herding) 때문이 아니다.** 더 긴 시간척도에서는 서로 다른 투자자들의 행동이 오히려 반상관 — [arXiv 1108.1632](https://arxiv.org/abs/1108.1632v1)
- **Lillo–Mike–Farmer 분할 모형.** 숨은 대량 주문(메타오더) 크기 분포의 꼬리 지수가 β이면 부호 자기상관 지수는 β − 1. 2023년 도쿄거래소 전 계좌 자료로 정량 검증한 논문이 있다 — [arXiv 2301.13505](https://arxiv.org/pdf/2301.13505)
- **Eisler, Bouchaud & Kockelkoren (2009).** 시장가 주문 부호는 강하게 자기상관되지만 중간가격(midpoint)은 거의 순수 확산한다. 체결량에 대한 충격 곡선은 **강하게 오목**하다: 큰 체결이 작은 체결보다 가격을 조금밖에 더 못 움직인다 — [arXiv 0904.0900](https://www.arxiv.org/pdf/0904.0900)
- **[미국] CRS(2005).** NYSE 종목의 주문 불균형은 며칠간 지속되지만 일별 수익률은 계열상관이 거의 없다(위 1절과 같은 현상의 미국 증거) — [CFA Institute Digest 요약](https://rpc.cfainstitute.org/research/cfa-digest/2005/11/evidence-on-the-speed-of-convergence-to-market-efficiency-digest-summary)

### Inferences
- "매수가 계속 들어오니 계속 오른다"는 직관이 틀리는 구조: 매수 지속은 대부분 이미 진행 중인 대형 주문의 잔여분이고, 시장(유동성 공급자)이 그 지속성을 예상해 호가를 조정하므로 예상된 매수는 가격을 거의 못 올린다. 가격을 움직이는 것은 "예상을 벗어난" 주문흐름이다.
- 따라서 분봉에서 매수 우위가 몇 봉째 이어지는 것은 다음 봉도 매수 우위일 확률을 높이는 정보이지만, 그 자체로 다음 봉 수익률이 양(+)이라는 정보는 아니다.
- 전파자 관점에서 개별 체결의 충격은 지수함수적으로 뚝 끊기는 것이 아니라 멱함수로 길게 꼬리를 끌며 줄어든다(3절의 메타오더 충격 소멸과 일관).

### Gaps
- 핵심 수치(α ≈ 0.6 등)는 런던·파리 자료다. 미국 개별주식의 체결 부호 자기상관 지수와 "시계 시간"(몇 분) 기준 지속 길이를 직접 보고한 출처는 이번 세션에서 확인하지 못했다.
- Bouchaud 외(2004)의 파리 종목(조사자 기억: France Telecom, 2002년) 부호 자기상관 지수(조사자 기억: 약 0.2)는 검색 결과로 확인되지 않아 **미검증**. 검색 요약은 "0.4"를 인용했는데 이는 Gatheral 표기상의 충격 소멸 지수로 보이며 표기 혼동 가능성이 있다.
- 직전 체결과 같은 방향일 확률(1차 시차 자기상관)의 구체 수치는 확인하지 못했다.

---

## 3. 가격충격의 크기·형태와 대량 매수 종료 후 되돌림 (제곱근 법칙, 영구 vs 일시 충격)

### Takeaway
가격충격은 주문 크기에 대해 오목(대략 제곱근)하다. 기관의 대량 매수(메타오더)가 끝난 뒤에는 미국 주식 ANcerno 자료 기준으로 정점 충격의 약 1/3이 **당일 장 마감까지** 되돌려지고(약 2/3 잔존), 이후에도 며칠~수 주에 걸쳐 더 줄어 약 50일 뒤 정점의 약 1/3 수준에 수렴한다. 다만 AQR의 실제 집행 자료는 약 85%가 영구적이라고 보고하여 자료·투자자 유형에 따라 수치가 크게 다르다.

### Cited Findings
- **제곱근 법칙.** 메타오더(총 수량 Q)의 첫 체결~마지막 체결 사이 평균 가격 변화는 I(Q) = Y·σ_d·(Q/V_d)^δ, δ ≈ 0.5 (σ_d: 일 변동성, V_d: 일 거래량). 예시로 "일 거래량의 1/100을 거래하면 가격이 일 변동성의 1/10만큼 움직인다". 이론: 현재가 주변의 잠재 수급 곡선이 V자 형태여서 선형 반응(Kyle 모형의 ∆ ∝ Q)이 깨진다 — [Tóth 외 (2011), Physical Review X 1, 021006](https://www.arxiv.org/abs/1105.1694v3)
- **[미국 외: 일본] Sato & Kanazawa (Physical Review Letters 135, 257401, 2025.12.15 게재).** 자료: 도쿄증권거래소 유동 종목의 **전 계좌** 8년치. 결과: 충격 지수는 종목별·거래자별 모두 통계 오차 범위에서 **1/2**. 지수가 종목마다 다르다고 예측하는 Gabaix 외 모형과 Farmer 외(FGLW) 모형을 기각 — [APS 초록](https://journals.aps.org/prl/abstract/10.1103/65jz-81kv); [arXiv 2411.13965](https://arxiv.org/abs/2411.13965)
- **제곱근 법칙의 한계.** 제곱근 공식은 주문 크기 약 두 자릿수(100배) 범위에서만 잘 맞고, 더 넓은 범위에서는 로그 함수가 더 잘 맞는다는 결과(검색 요약 기준. 저자 Zarinelli·Treccani·Farmer·Lillo와 자료가 미국 ANcerno라는 점은 조사자 기억으로 보충한 것이며 이번 세션 미검증) — [arXiv 1412.2152](https://arxiv.org/pdf/1412.2152)
- **[미국] Almgren, Thum, Hauptmann & Li (2005, Risk 18:57–62).** 자료: Citigroup 미국 주식 트레이딩 데스크의 대규모 주문 자료. 모형: 충격을 정보와 연결된 **영구(permanent) 성분**과 **일시(temporary) 성분**으로 분리. 결과: 충격은 블록 크기의 **3/5 제곱 법칙**을 따르며(2차 자료는 일시 충격 함수의 지수를 0.6으로 소개) 거래 지속시간, 일 거래량, 변동성, 유통주식수에 의존 — [Risk.net 요약](https://www.risk.net/node/1500270); [논문 PDF](https://www.cis.upenn.edu/~mkearns/finread/costestim.pdf)
- **[미국] Hasbrouck (1991, Journal of Finance 46(1):179–207).** 방법: 호가 변경과 체결의 2변수 VAR, 누적 충격반응함수로 체결의 정보 함량 측정. 결과: 체결의 가격충격은 즉시가 아니라 **긴 시차를 두고** 완전히 반영된다. 충격은 체결 크기의 양(+)의 **오목** 함수다. 큰 체결은 스프레드를 넓히고, 스프레드가 넓을 때 체결의 충격이 더 크며, 소형주에서 정보 비대칭이 더 크다 — [EconPapers 초록](https://econpapers.repec.org/RePEc:bla:jfinan:v:46:y:1991:i:1:p:179-207)
- **[미국, 핵심] Bucci, Benzaquen, Lillo & Bouchaud (2019, Market Microstructure and Liquidity) — ANcerno.** 자료: 미국 주식시장 기관투자자의 메타오더 800만 건 이상. 결과: 집행 종료 시점의 정점 충격 대비 **같은 날 장 마감 시 평균 약 2/3**, 다음 날 종가에는 당일 마감 충격의 약 4/5, 감소는 며칠간 계속되어 **약 50일**에서 당일 마감 충격의 약 1/2, 즉 **정점의 약 1/3**인 0이 아닌 값으로 수렴. 저자들은 고립된 메타오더의 소멸을 보려면 같은 방향 후속 주문의 영향을 제거(deconvolution)해야 한다고 강조 — [arXiv 1901.05332](https://arxiv.org/abs/1901.05332); [EconPapers](https://econpapers.repec.org/paper/arxpapers/1901.05332.htm)
- **이론적 2/3.** 메타오더 크기가 꼬리 지수 3/2의 멱분포를 따르고 충격 지수 δ = 1/2이면, 충격은 집행 종료 시점 정점의 **2/3 높이의 고원(plateau)** 으로 줄어든다고 예측된다 — [Brokmann, Sérié, Kockelkoren & Bouchaud (2014), arXiv 1407.3390](https://arxiv.org/pdf/1407.3390)
- **영구 충격은 논쟁 중.** 정보를 가진 투자자의 주문은 충격이 전혀 소멸하지 않아야 하고, 정보 없는 투자자의 주문은 0까지 소멸해야 하므로, 관측되는 "영구" 부분은 두 유형이 섞인 값이라는 정리 — [Market Impact: Empirical Evidence, Theory and Practice, arXiv 2205.07385](https://arxiv.org/pdf/2205.07385)
- **[실제 집행 자료] Frazzini, Israel & Moskowitz, "Trading Costs" (AQR).** 자료: 한 대형 운용사의 실제 집행 1.7조 달러, 21개 선진국 주식시장, 19년. 결과(2차 요약 기준): 당일 완료 거래의 평균 시장충격 약 9bp 미만(중앙값 약 6bp 남짓). 충격의 **약 85%가 영구적**으로 보이고 이후 24시간 동안 약 1.26bp만 되돌려짐. 충격 차이의 핵심 변수는 일 거래량 대비 거래 비중이며, 소형주·고유위험이 큰 종목에서 더 크다 — [SSRN 초록](https://papers.ssrn.com/abstract=3229719); [Alpha Architect 요약](https://alphaarchitect.com/2018/08/14/the-best-research-paper-ever-written-on-trading-costs/); [ETF.com 요약](https://www.etf.com/sections/index-investor-corner/swedroe-trading-cost-truths)
- **출처 간 상충.** 되돌림 비율이 ANcerno(당일 약 1/3 되돌림, 50일 뒤 정점의 약 1/3만 잔존)와 AQR(약 85% 영구)에서 크게 다르다 — [Bucci 외](https://arxiv.org/abs/1901.05332); 상충: [Alpha Architect의 AQR 요약](https://alphaarchitect.com/2018/08/14/the-best-research-paper-ever-written-on-trading-costs/)

### Inferences
- 크기 감각(예시 계산, 제곱근 법칙에 Y ≈ 1을 가정): 일 변동성 2%인 종목에서 한 주체가 일 거래량의 1%를 사면 약 2% × √0.01 = 0.2%(20bp), 0.1%를 사면 약 6bp 수준. 4배를 사도 충격은 2배다(오목성). 단 이 법칙은 "한 주체의 분할 주문"에 대한 것이어서, 분봉에 보이는 익명 총 체결량에 그대로 대입하면 안 된다.
- 타임라인 정리: 대량 매수 진행 중 가격 상승(정점은 매수 종료 시점) → 종료 후 같은 날 안에 정점의 약 1/3 반납 → 다음 날 추가 반납 → 수 주에 걸쳐 느리게 감소. "많이 사면 언제까지 오르나"에 대한 가장 근거 있는 답은 "**사는 주체가 사는 동안만 오르고, 매수가 멈추면 되돌림이 시작된다**"이다.
- AQR 수치가 높은 영구 비율을 보이는 이유로는 한 운용사의 인내심 있는(주로 지정가) 집행과 주문 자체의 정보(알파) 포함 가능성이 있다. ANcerno는 다수 기관의 평균이다. 두 수치를 하나로 합치기보다 "약 1/3 되돌림(당일) ~ 대부분 영구" 범위로 제시하는 것이 정직하다.
- 개인이 분봉에서 보는 큰 매수 체결이 정보 기반인지(되돌림 없음) 유동성 수요인지(되돌림)는 사전에 구분할 수 없다는 것이 "영구 충격 논쟁"의 실전적 의미다.

### Gaps
- **장중 분 단위** 소멸 곡선(매수 종료 후 5분·30분·1시간 뒤 정점의 몇 %가 남는가)을 수치로 준 출처는 확인하지 못했다. 확인된 것은 "당일 마감 시 약 2/3"까지다.
- Almgren 외(2005)의 구체 추정치(조사자 기억: 영구 충격 지수 약 0.89, 일시 충격 지수 약 0.60, 표본 2001.12–2003.6)는 검색으로 확인되지 않아 **미검증**.
- Hasbrouck(1991)의 "몇 건의 체결 뒤에 충격이 완전히 반영되는가", 호가 변경 분산 중 체결이 설명하는 비율 등 수치는 **미검증**.
- Brokmann 외(2014)의 실증 결과(조사자 기억: 정보 성분을 제거하면 충격이 수일~수 주에 걸쳐 거의 0까지 소멸)는 이번 세션에서 확인하지 못해 **미검증**.
- Tóth 외(2011)의 Y 계수 값과 표본 크기는 미확인.
- AQR 논문의 9bp, 85%, 1.26bp는 2차 요약(Alpha Architect, ETF.com) 기준이며 원문 표는 미확인.

---

## 4. 단기 봉의 거래량 급증 이후: 지속인가 반전인가

### Takeaway
"1분봉 거래량이 비정상적으로 급증한 뒤 다음 봉들의 방향"을 직접 검증한 미국 주식 연구는 찾지 못했다. 인접 증거(거래량 급증을 동반하는 극단적 단기 가격 변동 연구)는 유동성이 좋은 대형주에서는 **부분 반전**이 우세하고(극단적 1분 수익률의 31%가 다음 1분에 되돌려짐), 거래량·변동성은 그 뒤에도 높게 유지된다고 보고한다. 일별 연구의 논리는 "정보 비대칭이 큰 종목(소형·스프레드 넓음)의 대량 거래는 지속, 유동성이 좋은 대형주의 대량 거래는 반전"이다.

### Cited Findings
- **[예측, 1분봉] 나스닥100 극단 1분 수익률 연구 (Quarterly Review of Economics and Finance 81 (2021) 123–133).** 표본: 나스닥100 전 구성종목, 2014.1–2019.1, 나노초 자료. 신호: 1분 구간 1,000개 중 1번 나오는 최저 수익률(극단적 음의 사건). 결과: **극단적 1분 구간 수익률의 31%가 바로 다음 거래 1분에 반전**된다. 반전의 상대 크기는 표본 내 가장 유동적인 20%, 가장 큰 20% 기업에서 특히 크다. 조건은 거래량이 아니라 수익률이다 — [Augsburg 저장소 PDF](https://opus.bibliothek.uni-augsburg.de/opus4/files/94257/1-s2.0-S1062976921000922-main.pdf); [DOI](https://doi.org/10.1016/j.qref.2021.05.004)
- **[예측, 분 단위] Zawadowski, Andor & Kertész (2006, Quantitative Finance 6(4):283–295).** 표본: NYSE·NASDAQ 유동 종목, TAQ로 만든 분 단위 자료(한 요약 기준 2000–2002). 신호: 장중 큰 가격 변화. 결과: 장중 급락과 급등 **모두 유의한 반전**. 사건 시점에 **변동성·거래량(그리고 NYSE에서는 스프레드)이 급증하고 며칠 뒤까지 유의하게 높게 유지**된다. 변동성은 멱함수(오모리 법칙)로 감소. NYSE에서는 스프레드 확대가 역추세 전략 이익의 대부분을 없애지만, NASDAQ에서는 스프레드가 거의 일정해 유의한 단기 초과이익이 남았다 — [arXiv cond-mat/0406696](https://arxiv.org/abs/cond-mat/0406696)
- **[예측, 수익률→수익률] Baule, Schlie & Zhou (2025).** 미국 주식에서 반전은 약 15분 호라이즌에서 가장 강하고, 1분 미만에서는 대형주·스트레스 시기·개장 후 첫 30분에 지속이 나타난다 — [CESA WP 14](https://www.fernuni-hagen.de/igas/docs/cesa_wp_14.pdf)
- **[일, 논리 제공] Llorente, Michaely, Saar & Wang (2002, RFS 15(4):1005–1047).** 표본: NYSE·AMEX 개별종목 일별 거래량과 수익률 1차 자기상관. 모형: 위험분담(헤지·유동성) 목적 거래는 **수익률 반전**을, 투기(사적 정보) 목적 거래는 **수익률 지속**을 만든다. 결과: 대형주·스프레드 좁은 종목은 고거래량일 뒤 대체로 반전, 소형주·스프레드 넓은 종목은 고거래량일 뒤 지속 경향. 횡단면 차이가 정보 거래의 정도와 일치 — [NBER w8312](https://www.nber.org/papers/w8312); [NYU 워킹페이퍼](https://archive.nyu.edu/jspui/bitstream/2451/26698/1/FIN-00-032.pdf)
- **[일/주] Gervais, Kaniel & Mingelgrin (2001, Journal of Finance 56(3):877–919) "High-volume return premium".** 신호: 하루 또는 한 주 동안의 비정상적으로 높은(낮은) 거래량. 결과: 고거래량 종목은 이후 수익률이 더 높다(2차 출처는 이후 약 50일간 유의한 영향이라고 요약). 설명: 거래량 충격이 종목의 가시성(투자자 인지, Merton 1987)을 높임. 위험 보상만으로는 설명되지 않는다 — [Duke Scholars](https://scholars.duke.edu/publication/773086); [Wharton 워킹페이퍼](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf)
- **[예측, 30분 단위] Heston, Korajczyk & Sadka (2010).** 거래량 변화도 수익률과 비슷한 일중 주기 패턴을 보이지만 수익률의 지속·반전 패턴을 설명하지는 못한다 — [arXiv 1005.3535](https://arxiv.org/pdf/1005.3535)

### Inferences
- 분봉 규칙 형태의 요약(추론): 유동성 좋은 대형주에서 "거래량 폭증 + 급격한 1분 가격 변동" 직후 1~15분은 지속보다 부분 반전이 평균적이다. 지속 쪽 증거는 (a) 1분 미만의 극단기, (b) 개장 후 첫 30분, (c) 시장 스트레스 시기, (d) 정보 비대칭이 큰 소형·저유동 종목에 한정된다.
- 거래량 급증이 방향에 대해 말해 주는 것보다 "앞으로도 거래량과 변동성이 높다"는 점에 대해 말해 주는 것이 훨씬 확실하다(7절).
- 일별 고거래량 프리미엄(Gervais 외)은 수 주 단위의 인지도 효과로, 분봉 매매 규칙의 근거가 되지 못한다. 호라이즌이 다르므로 섞어 쓰면 안 된다.
- Llorente 외의 논리를 장중으로 옮기면 "뉴스·공시가 동반된 거래량 급증(정보성)은 지속, 뉴스 없는 급증(유동성·리밸런싱성)은 반전"이라는 가설이 되지만, 이것을 미국 주식 분봉으로 검증한 출처는 찾지 못했다.

### Gaps
- **핵심 공백**: "비정상적 고거래량 1분(또는 5분)봉" 자체를 조건으로 다음 1·5·15·30분 수익률을 측정한 미국 주식 심사 논문을 찾지 못했다. 위 증거는 모두 "극단적 수익률" 조건 또는 일별 자료다.
- 나스닥100 연구의 저자명, 극단적 양(+)의 수익률에 대한 대칭 결과, 2분 이후의 누적 반전 비율은 확인하지 못했다.
- Zawadowski 외의 사건 정의(몇 % 변동, 몇 분 창)와 반전 크기(bp)·지속 시간은 초록만으로는 확인되지 않는다.
- Llorente 외의 회귀계수 크기, Gervais 외의 프리미엄 수치(%)와 표본 기간은 미확인.

---

## 5. 대량 체결·블록 거래·스윕 주문 전후의 가격

### Takeaway
블록 거래에서는 매수와 매도가 비대칭이다: 블록 매수 뒤에는 가격이 되돌려지지 않고(영구 충격이 큼) 블록 매도 뒤에는 일부 반전(일시 충격)한다. 가격은 블록이 찍히기 **전에** 이미 상당 부분 움직인다. 현대적 대응물인 ISO(시장 간 스윕 주문)는 체결의 약 46%를 차지하면서 건당 크기는 작지만 정보 함량이 더 크다.

### Cited Findings
- **[미국] Holthausen, Leftwich & Mayers (1987; 1990, JFE 26(1):71–95).** 결과: 매수 주도·매도 주도 블록 모두에 영구적 가격 효과가 존재. 일시 효과는 비대칭으로, **블록 매도 뒤에는 가격이 반전하지만 블록 매수 뒤에는 계속 위로 움직인다.** 1987년 연구는 NYSE 블록 매수의 영구 충격을 161bp로 추정했고 이후 연구들은 더 작은 수치를 보고(이 문단의 비대칭·161bp 서술은 원문이 아니라 이를 인용한 후속 논문들의 요약에서 확인한 것이며, 아래 2차 링크 중 어느 문서의 문장인지는 특정하지 못함) — [EconPapers 서지](https://econpapers.repec.org/RePEc:eee:jfinec:v:26:y:1990:i:1:p:71-95); [2차: EFMA 2007 발표논문](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2007-Austria/papers/0146.pdf); [2차: EFMA 2005 발표논문](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2005-Milan/papers/147-lepone_paper.pdf)
- **[미국] Kraus & Stoll (1972).** 블록 매수가 블록 매도보다 영구 가격충격이 크다는 발견의 출발점. 일시 충격 비대칭은 블록 포지셔닝 회사가 매도는 받아 주지만 매수는 잘 받아 주지 않는다는 점으로 설명되었다(인용 논문의 요약) — [Saar, "Price Impact Asymmetry of Block Trades" 워킹페이퍼](https://archive.nyu.edu/bitstream/2451/26957/2/wpa99030.pdf)
- **[미국] Keim & Madhavan (1996, RFS 9(1):1–36).** 대상: 장외 협상(upstairs) 블록. 결과: **거래일 이전의 가격 움직임이 거래 크기와 유의한 양의 관계**(블록이 사전에 "쇼핑"되며 정보가 새는 것과 일관). 그래서 전일 가격 기준으로 잰 영구 충격은 블록의 정보를 심하게 과소평가할 수 있다. 일시 충격은 주문 크기의 오목 함수. 매수·매도 주도 거래의 가격 반응은 비대칭 — [RePEc](https://ideas.repec.org/a/oup/rfinst/v9y1996i1p1-36.html); [논문 PDF](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/03/KM-RFS1996_1.pdf)
- **[미국] Saar (2001) "Price Impact Asymmetry of Block Trades: An Institutional Trading Explanation".** 기관투자자의 행동이 시장에 미치는 영향을 단순한 다기간 매매 모형으로 분석해 블록 매수·매도의 가격충격 비대칭을 설명(검색 스니펫에는 저자명이 표시되지 않았음. 조사자 기억으로는 Gideon Saar, RFS 2001) — [NYU 워킹페이퍼](https://archive.nyu.edu/bitstream/2451/26957/2/wpa99030.pdf)
- **[미국] Chakravarty, Jain, Upson & Wood (2012, JFQA 47(2):415–435) "Clean Sweep".** 신호: ISO(다른 거래소에 더 좋은 호가가 있어도 지정 거래소에서 즉시 체결되는 지정가 주문). 결과: ISO는 표본 체결 건수의 **46%, 거래량의 41%**. 비(非)ISO보다 건당 크기가 작은데도 **정보 점유율(information share)이 유의하게 크다.** 체결 후 수익률 분석상 정보를 가진 기관이 주 사용자 — [SSRN 초록](https://papers.ssrn.com/abstract=1460865); [Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/clean-sweep-informed-trading-through-intermarket-sweep-orders/3FCE622538CB57F8573091BFE46E91DA)
- **[미국] McInish, Upson & Wood — 2010.5.6 플래시 크래시와 ISO.** 당일 ISO 사용이 크게 늘었고, 가장 많이 하락한 종목들에서는 매도 거래량의 65% 이상이 ISO에서 나왔다 — [Memphis 저장소](https://digitalcommons.memphis.edu/facpubs/11686)

### Inferences
- 분봉 사용자에게 주는 규칙형 함의: (1) 큰 매수 체결 뒤의 상승은 큰 매도 체결 뒤의 하락보다 덜 되돌려진다. (2) 체결 내역(테이프)에 큰 블록이 찍힌 시점에는 가격 이동의 상당 부분이 이미 끝났을 수 있다(사전 유출 + 블록 가격 자체에 반영).
- 현재 시장에서는 대형 주문이 잘게 쪼개져 집행되므로(2절의 분할, 3절의 메타오더) "큰 한 건"보다 "같은 방향의 연속적인 작은 스윕"이 정보 신호에 가깝다. 다만 ISO 표시는 일반 개인용 차트·1분봉에서는 보이지 않는다.
- 블록 연구 대부분은 1970~1990년대 전문가(specialist)·업스테어스 시장 구조에서 나온 것이어서 수치(예: 161bp)를 현재 시장에 그대로 적용하면 안 된다.

### Gaps
- Holthausen 외(1990)의 "가격 조정 속도"(조사자 기억: 최대 3건의 체결 안에 조정이 끝나고 대부분은 첫 체결에서 이뤄짐)는 이번 세션에서 확인하지 못해 **미검증**.
- Kraus & Stoll, Keim & Madhavan의 구체 수치(영구·일시 충격 %, 매수 vs 매도)는 미확인.
- "Clean Sweep"의 표본(종목·기간)과 체결 후 수익률의 크기·호라이즌은 미확인.
- 2015년 이후 자료로 대량 체결(블록, 다크풀 프린트, 스윕) 직후 분 단위 가격 경로를 측정한 연구는 찾지 못했다.

---

## 6. 거래량 기반 독성 지표 VPIN과 그 비판

### Takeaway
VPIN은 거래량 버킷 단위의 매수·매도 불균형으로 "단기 독성 유발 변동성"을 예측한다고 제안되었지만, Andersen & Bondarenko는 실현변동성을 통제하면 VPIN의 추가 예측력이 사라진다고 반박했다. 어느 쪽이든 VPIN이 겨냥하는 것은 **방향이 아니라 변동성**이다.

### Cited Findings
- **Easley, López de Prado & O'Hara (2012, RFS 25(5):1457–1493).** 주장: VPIN은 단기의 독성 유발 변동성(toxicity-induced volatility), 특히 큰 가격 변동과 관련해 유용한 지표이며 시장조성자의 실시간 위험관리 도구가 될 수 있다 — [SSRN 초록](https://papers.ssrn.com/abstract=1695596); [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:25:y:2012:i:5:p:1457-1493)
- **Andersen & Bondarenko (2014, Journal of Financial Markets 17:1–46) "VPIN and the flash crash".** 결과: 고빈도 수익률로 만든 표준 **실현변동성 지표를 통제하면 VPIN의 미래 변동성 예측력은 모두 사라진다**(추가 예측력의 증거 없음). VPIN이 변동성을 예측하는 것처럼 보이는 이유는 변동성 상승이 체결 분류(BVC, bulk volume classification) 절차에 체계적 오류를 일으키기 때문. 체결 기준 VPIN(TR-VPIN)은 플래시 크래시 **이전이 아니라 진정된 이후에야** 역사적 고점에 도달했다. 직접 관측 가능한 시장 지표로 VPIN보다 뚜렷한 사전 신호를 쉽게 만들 수 있다 — [RePEc](https://ideas.repec.org/a/eee/finmar/v17y2014icp1-46.html); [Kellogg 연구 요약](https://www.kellogg.northwestern.edu/academics-research/research/detail/2014/vpin-and-the-flash-crash/); [Kellogg Insight](https://insight.kellogg.northwestern.edu/article/the_trouble_with_vpin)
- **저자 측 재반박.** Easley 외는 Andersen & Bondarenko가 자신들이 주장하지 않은 방법론, 수행하지 않은 분석, 내리지 않은 결론을 공격한다고 답했다 — [SSRN "VPIN and the Flash Crash: A Comment"](https://papers.ssrn.com/abstract=2062450)

### Inferences
- VPIN은 불균형의 절대값을 쓰는 지표이므로(매수 우위든 매도 우위든 같은 값) 가격의 **방향** 예측 도구가 아니다. 개인의 "많이 사면 오르나" 질문에는 직접 답하지 못한다.
- 비판이 맞다면 실전 규칙은 더 단순해진다: 향후 변동성은 최근 실현변동성(그리고 거래량)만으로도 예측되며 복잡한 독성 지표의 부가가치는 불확실하다.
- 체결을 매수·매도로 분류하는 방법 자체(틱 규칙, Lee–Ready, BVC)에 오류가 있고 그 오류가 변동성과 상관된다는 지적은, 개인이 HTS·차트의 "매수 체결량/매도 체결량" 수치를 쓸 때도 그대로 적용되는 주의점이다.

### Gaps
- 두 논문의 실증 자료가 개별 주식이 아니라 지수선물(조사자 기억: E-mini S&P 500 선물)이라는 점은 이번 검색 결과로 확인하지 못해 **미검증**. 개별 미국 주식 1분봉에서 VPIN의 예측력을 검증한 결과는 찾지 못했다.
- Easley 외의 정량 결과(VPIN과 이후 절대수익률의 상관 등)는 미확인.

---

## 7. 거래량 급증은 이후 방향이 아니라 변동성을 예측하는가

### Takeaway
분 단위에서 거래량 급증이 가장 확실하게 예고하는 것은 방향이 아니라 "이후에도 변동성과 거래량이 높다"는 것이다. DJIA 종목 5분 자료에서 거래량이 변동성을 선행했고, 극단적 사건 뒤에는 거래량·변동성이 며칠간 높게 유지되며 멱함수로 천천히 줄어든다.

### Cited Findings
- **[예측, 5분] Darrat, Rahman & Zhong (2003, Journal of Banking & Finance 27(10):2035–2043).** 표본: DJIA 전 구성종목의 5분 장중 자료. 결과: **높은 거래량이 높은 변동성을 유발(선행)하며 반대 방향의 유의한 피드백은 없다**(저자들의 2008년 후속 장의 요약 기준) — [RePEc](https://ideas.repec.org/a/eee/jbfina/v27y2003i10p2035-2043.html); [2008년 후속 장](https://ideas.repec.org/h/wsi/wschap/9789812791696_0006.html)
- **[예측, 분 단위] Zawadowski, Andor & Kertész (2006).** 장중 큰 가격 변화 시점에 변동성·거래량이 급증하고 **며칠 뒤까지 유의하게 높게 유지**되며, 변동성은 오모리 법칙(멱함수)으로 감소 — [arXiv cond-mat/0406696](https://arxiv.org/abs/cond-mat/0406696)
- **[예측] Örebro 대학 워킹페이퍼 14/2025.** 고빈도 자료에서 시차 거래량 편차가 변동성 예측에 도움이 되며 관계는 비선형. 거래량이 변동성보다 먼저 새 정보에 반응하는 경향을 언급하지만, 선후 관계에 대해 문헌이 하나의 결론으로 수렴하지는 않았다고 서술. Zheng 외(2019)를 인용해 거래량이 당일 및 가까운 미래의 변동성 정점을 예측한다고 소개(대상 시장 미확인) — [Örebro WP 14/2025](https://www.oru.se/globalassets/oru-sv/institutioner/hh/workingpapers/workingpapers2025/wp-14-2025.pdf)
- **[예측] Cucuringu, Li & Zhang (2025).** 미국 주식 호가창 자료에서 **장중 거래량 자체가 매우 예측 가능**(머신러닝과 종목 간 공통성 활용 시 특히) — [arXiv 2505.08180](https://arxiv.org/abs/2505.08180v1)
- **[예측] Andersen & Bondarenko (2014).** 미래 변동성 예측에서 실현변동성이 지배적 변수이며 거래량 불균형 지표(VPIN)는 추가 정보를 주지 못한다 — [RePEc](https://ideas.repec.org/a/eee/finmar/v17y2014icp1-46.html)
- **[예측, 시장 전체] Gao, Han, Li & Zhou (2018).** 거래량·변동성이 높은 날에는 장 초반 방향이 장 마감 30분으로 이어지는 일중 모멘텀의 예측력이 더 강하다(방향 신호의 "강도"를 거래량이 조절) — [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414)

### Inferences
- 거래량 급증 봉 이후의 합리적 기대: 방향은 거의 동전 던지기(대형주에서는 약한 반전 편향)이고, 이후 봉들의 진폭이 커지며 거래량도 계속 많다. 손절 폭·포지션 크기 같은 위험관리에 쓸 정보이지 진입 방향 신호는 아니다.
- 거래량과 변동성은 같은 구간에서 강하게 동행하기 때문에(동시 관계) "거래량이 변동성을 예측한다"는 결과의 상당 부분은 변동성 자체의 군집성(직전 변동성이 높으면 다음도 높음)으로 설명될 수 있다. Andersen–Bondarenko의 통제 결과가 이를 뒷받침한다.

### Gaps
- 1분 단위에서 거래량 충격 뒤 변동성이 정상 수준으로 돌아오는 반감기(분)를 미국 주식으로 수치화한 출처는 확인하지 못했다.
- Darrat 외(2003)의 표본 기간과 종목별 유의 비율은 원문 접근 제한으로 미확인.
- Bollerslev, Li & Xue (2018, Review of Economic Studies) 등 공시 전후 거래량–변동성 탄력성 연구는 검색 결과에 링크만 나오고 내용은 확인하지 못했다.

---

## 8. 개인투자자(리테일) 주문흐름과 이후 가격

### Takeaway
리테일 순매수의 예측력에 대한 근거는 **주간·월간** 단위뿐이고 서로 방향이 다르다: 일반적인 리테일 순매수는 다음 주 약 +10bp(Boehmer 외), 로빈후드 이용자의 극단적 쏠림 매수는 이후 20일 −4.7%(Barber 외). 분 단위(장중) 리테일 흐름 → 수익률 증거는 찾지 못했다.

### Cited Findings
- **[주] Boehmer, Jones, Zhang & Zhang (2021, Journal of Finance 76(5):2249–2305).** 신호: TAQ에서 TRF(장외 보고) 체결 중 1센트 미만 가격 개선이 붙은 거래를 리테일로 식별해 만든 순매수 불균형. 결과: 리테일 순매수 종목이 순매도 종목보다 **다음 1주 약 10bp** 초과수익. 예측력의 약 절반은 주문흐름의 지속성과 수익률 반전에 따른 유동성 공급으로 설명되고 나머지는 정보 거래 가능성. 워킹페이퍼는 최대 12주까지 예측력을 보고했으며 시장 전체 타이밍 능력은 없다고 보고 — [RePEc](https://ideas.repec.org/a/bla/jfinan/v76y2021i5p2249-2305.html)
- **[일→20일] Barber, Huang, Odean & Schwarz (2022, Journal of Finance 77(6):3141–3190).** 신호: 로빈후드 이용자의 집중 매수(쏠림). 결과: 매일 가장 많이 매수된 종목들의 **이후 20일 평균 비정상수익률 −4.7%.** 워킹페이퍼 요약에서는 가장 극단적인 쏠림 사건의 한 달 반전을 약 9%로 소개. 쏠림은 직전 절대수익률과 **직전 비정상 거래량** 같은 주의(attention) 지표로 예측된다 — [RePEc](https://ideas.repec.org/a/bla/jfinan/v77y2022i6p3141-3190.html); [UC Davis 요약](https://www.ucdavis.edu/curiosity/blog/what-effect-brokerage-robinhood-having-stock-market)
- **식별 방법의 한계: Barber, Huang, Jorion, Odean & Schwarz (2024, Journal of Finance 79(4):2403–2427).** Boehmer 외 알고리즘은 실제 리테일 거래의 약 35%만 올바르게 식별(2차 요약 기준). 다른 비판 연구(Battalio, Jennings, Saglam & Wu)는 도매업자 자료 대비 3분의 1 미만이라고 보고 — [RePEc](https://ideas.repec.org/a/bla/jfinan/v79y2024i4p2403-2427.html); [Interactive Brokers 요약](https://www.interactivebrokers.com/campus/ibkr-quant-news/how-to-track-retail-investor-activity-in-taq/); [Battalio 외 발표자료](https://tc.lsu.edu/business/files/event-files/2025-finance-mardi-gras/battalio-jennings-saglam-wu.pdf)
- **재검증: Ardia, Aymard & Cenesizoglu (2024).** 최근 기간과 대안적 식별법으로 Boehmer 외를 다시 검증해 다른 결론을 얻었다고 보고 — [arXiv 2403.17095](https://arxiv.org/html/2403.17095v1)

### Inferences
- "거래량이 터지고 급등한 종목에 개인 매수가 몰리는" 상황은 Barber 외가 말하는 주의 유발 쏠림과 같은 조건(직전 큰 수익률 + 비정상 거래량)이며, 이 경우의 증거는 **이후 수 주간 음(−)의 수익률**이다. 방향이 Boehmer 외(+10bp/주)와 반대인 것은 "평균적 리테일 순매수"와 "극단적 쏠림"이 다른 현상이기 때문으로 보인다.
- 두 결과 모두 일·주 단위이므로 1분봉 규칙의 직접 근거로 쓸 수 없다. 리테일 주문은 대부분 장외 도매업자가 내부화하므로 거래소 호가창·분봉 거래량에서 리테일 흐름만 따로 관측하기도 어렵다.

### Gaps
- 리테일 주문 불균형과 **장중(분~시간)** 수익률의 관계를 다룬 미국 연구는 이번 조사에서 찾지 못했다.
- Barber 외(2022)의 "상위 몇 % 종목" 정의(조사자 기억: 일별 상위 0.5%)는 검색 결과로 확인되지 않아 **미검증**.
- Barber 외(2024)의 부호 오분류 비율(조사자 기억: 약 28%)은 확인되지 않아 **미검증**.
- Ardia 외(2024)가 구체적으로 어떤 다른 결론(예측력 소멸 여부)을 냈는지는 미확인.
