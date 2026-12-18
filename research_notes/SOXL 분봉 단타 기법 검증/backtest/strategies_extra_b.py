"""한국 유튜브·커뮤니티 카탈로그(korean_methods.md)의 기법 중 strategies.py에 없는 것을 규칙으로 옮긴 것.

- id는 모두 b_ 로 시작한다. 카탈로그 ID(Y01, C03 ...)는 각 기법의 src 끝에 적었다.
- desc의 "해석:" 뒤는 출처에 없는 수치·조건(카탈로그 조사자의 [내 해석] 또는 구현 시 정한 값)이다.
- 엔진 제약: 한 번에 한 포지션만 잡으므로 분할 매수·분할 청산·본절 이동은 옮기지 못했다(해당 기법 desc에 표시).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from bt import Frame, Plan, Sig, heikin_ashi, ichimoku
from strategies import *  # noqa: F401,F403  (strat, build, E, S, A, R, VW, VMA, MACD, BB, STO, ADX, bso, HOD, LOD, ...)


# ------------------------------------------------------------ helpers
def HTF(F, n):
    """F에서 n분봉 프레임 H와 kd를 만든다. kd[i] = F의 i번째 봉이 끝난 시점에 '완성된' 마지막 n분봉의 번호.

    n분봉은 시계 기준((tod + F.n) % n == 0)으로 끝난 뒤에만 완성으로 본다(미래 참조 방지).
    장 마감으로 잘린 그날 마지막 n분봉은 다음 날 첫 봉부터 완성으로 본다. 봉 묶음은 bt.make_frames와 같다.
    """
    if n == F.n:
        return F, np.arange(len(F))

    def calc():
        key = F.day.astype(np.int64) * 1000 + F.tod // n
        base = F.df[["open", "high", "low", "close", "volume"]]
        g = base.groupby(key, sort=True)
        df = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                           "close": g["close"].last(), "volume": g["volume"].sum()})
        pos = np.arange(len(F))
        first_pos = pd.Series(pos).groupby(key, sort=True).first().to_numpy()
        last_pos = pd.Series(pos).groupby(key, sort=True).last().to_numpy()
        df.index = F.df.index[first_pos]
        H = Frame(df, n, F.end1[last_pos], F.day[first_pos], F.tod[first_pos])
        for k, v in F.ctx.items():
            H.ctx[k] = v if k == "days" else np.asarray(v)[first_pos]
        gid = np.unique(key, return_inverse=True)[1]
        done = (F.tod + F.n) % n == 0
        return H, np.where(done, gid, gid - 1)

    return F.ind(("htf", n), calc)


def up(arr, kd):
    """n분봉 기준 배열을 F의 봉에 붙인다(완성된 봉의 값만)."""
    a = np.asarray(arr, float)
    out = np.full(len(kd), np.nan)
    m = kd >= 0
    out[m] = a[kd[m]]
    return out


def htf_event(kd):
    """새 n분봉이 막 완성된 F 봉에서만 True."""
    return np.r_[False, kd[1:] != kd[:-1]]


def runlen(cond):
    """cond가 연속으로 참인 봉 수(현재 봉 포함)."""
    c = np.asarray(cond, bool)
    out = np.zeros(len(c), int)
    k = 0
    for i in range(len(c)):
        k = k + 1 if c[i] else 0
        out[i] = k
    return out


def first_per(cond, key):
    """key 값이 같은 묶음 안에서 cond가 처음 참인 봉만 남긴다."""
    c = np.asarray(cond, bool)
    cs = pd.Series(c.astype(int)).groupby(np.asarray(key)).cumsum().to_numpy()
    return c & (cs == 1)


def day_start(F):
    """각 봉이 속한 날의 첫 봉 번호."""
    return F.ind("dstart", lambda: pd.Series(np.where(F.is_first, np.arange(len(F)), np.nan)).ffill().to_numpy().astype(int))


def prevday(F, vals, how):
    """전일 하루 동안의 집계값(mean/first/last/sum/max/min)을 당일 모든 봉에 붙인다. 첫날은 NaN."""
    g = pd.Series(np.asarray(vals, float)).groupby(F.day)
    agg = getattr(g, how)().shift(1)
    return agg.to_numpy()[F.day]


def day_first(F, vals):
    """당일 첫 봉의 값(첫 봉이 끝난 뒤부터 알 수 있는 값이므로 tod>=0 봉 종가 판단에만 쓴다)."""
    return pd.Series(np.asarray(vals, float)).groupby(F.day).transform("first").to_numpy()


def kijun_flags(H, bm=2.0, vm=2.0):
    """기준봉·장대양봉(카탈로그 공통 해석 규약): 양봉, 몸통 >= 직전 20봉 평균 몸통의 bm배, 거래량 >= 직전 20봉 평균의 vm배."""

    def calc():
        b = H.c - H.o
        ab = shf(rmean(np.abs(b), 20))
        return (b > 0) & (b >= bm * ab) & (H.v >= vm * VMA(H, 20))

    return H.ind(("kijun", bm, vm), calc)


def kijun_state(F, n, life, bm=2.0, vm=2.0):
    """F의 각 봉 종가 시점에 유효한 '가장 최근 n분 기준봉'의 정보를 붙인다.

    유효 = 같은 날이고 기준봉 완성 뒤 n분봉 life개 이내. 새 기준봉이 나오면 그것으로 바뀐다.
    o/h/l/c/v = 기준봉 값, kid = 기준봉 번호(-1 = 없음), since = 기준봉 완성 뒤 지난 F 봉 수(완성 봉은 0),
    lmin/hmax = 기준봉 완성 뒤 F 봉들의 최저 저가/최고 고가(완성 봉 제외, 현재 봉 포함), vsum/vcnt = 그 봉들의 거래량 합/개수.
    """

    def calc():
        H, kd = HTF(F, n)
        isk = kijun_flags(H, bm, vm)
        nF = len(F)
        keys = ("o", "h", "l", "c", "v", "lmin", "hmax", "vsum")
        out = {k: np.full(nF, np.nan) for k in keys}
        out["since"] = np.full(nF, -1)
        out["kid"] = np.full(nF, -1)
        cur, start, lmin, hmax, vsum = -1, -1, np.nan, np.nan, 0.0
        for i in range(nF):
            k = kd[i]
            if i > 0 and F.day[i] != F.day[i - 1]:
                cur = -1
            newly = k >= 0 and (i == 0 or kd[i - 1] != k)
            if newly and isk[k] and H.day[k] == F.day[i]:
                cur, start, lmin, hmax, vsum = k, i, np.nan, np.nan, 0.0
            elif cur >= 0:
                if k - cur > life:
                    cur = -1
                else:
                    lmin = F.l[i] if np.isnan(lmin) else min(lmin, F.l[i])
                    hmax = F.h[i] if np.isnan(hmax) else max(hmax, F.h[i])
                    vsum += F.v[i]
            if cur >= 0:
                out["o"][i], out["h"][i], out["l"][i], out["c"][i], out["v"][i] = H.o[cur], H.h[cur], H.l[cur], H.c[cur], H.v[cur]
                out["lmin"][i], out["hmax"][i], out["vsum"][i] = lmin, hmax, vsum
                out["since"][i], out["kid"][i] = i - start, cur
        return out

    return F.ind(("kjs", n, life, bm, vm), calc)


def time_stop(F, sig_idx, n):
    """조건부 시간 손절(1분 프레임 전용): 신호 봉 i 뒤 n번째 봉의 종가가 진입가(i+1 봉 시가) 이하이면 그 봉 종가에 청산 신호.

    청산 배열은 포지션과 무관하게 평가되므로, 앞 신호로 잡은 포지션이 남아 있을 때 뒤 신호의 시간 손절이 그 포지션을 닫을 수 있다.
    """
    ex = np.zeros(len(F), bool)
    for i in np.asarray(sig_idx, int):
        j = i + n
        if j < len(F) and F.day[j] == F.day[i] and F.c[j] <= F.o[i + 1]:
            ex[j] = True
    return ex


def ICHI(F):
    return F.ind("ichi", lambda: tuple(N(x) for x in ichimoku(F.df)))


NOSTOP = "none"  # build()에 넘기면 가격 손절 없이 신호만 만든다


# ============================================================ Y: 한국 유튜브 강의 요약
@strat("b_ma20_pullback_1m", "1분봉 20이평 눌림목(거래량 감소)", "이동평균", "강창권 기법으로 소개된 제3자 요약(TILNOTE) — Y01", 1,
       "1분봉 20이평 부근까지 눌렸다가(저가<=20이평x1.001) 3봉 안에 20이평 위 양봉으로 마감하면 매수. 눌림 구간 거래량이 줄어야 함. "
       "청산=종가가 2봉 연속 20이평 아래(출처: '확실한 이탈'에 손절, 추세 종료도 20이평으로 판단), 고정 익절·가격 손절 없음, 장 마감 청산. "
       "해석: 상승 추세=직전 10봉 중 8봉 이상 종가>20이평이고 20이평이 5봉 전보다 높음, 거래량 감소=최근 20봉 고점 이후 봉들의 평균 거래량<고점 봉까지 10봉의 평균, '확실한 이탈'=2봉 연속")
def s_ma20_pullback_1m(F):
    return _ma_pullback(F, 20, vol_dec=True, tag="y01")


def _ma_pullback(F, n, vol_dec, tag):
    s = S(F, n)
    above = F.c > s
    trend = (pd.Series(shb(above).astype(float)).rolling(10).sum().to_numpy() >= 8) & (s > shf(s, 5))
    touch = F.l <= s * 1.001
    t3 = touch | shb(touch) | shb(touch, 2)
    cand = trend & t3 & above & (F.c > F.o) & (bso(F) >= 5)
    L = np.zeros(len(F), bool)
    if vol_dec:
        ds = day_start(F)
        for i in np.flatnonzero(cand):
            w0 = max(i - 19, ds[i])
            hi = w0 + int(np.argmax(F.h[w0:i + 1]))
            if hi >= i:
                continue  # 고점 이후 눌림 봉이 없다
            a0 = max(hi - 9, ds[i])
            if F.v[hi + 1:i + 1].mean() < F.v[a0:hi + 1].mean():
                L[i] = True
    else:
        L = cand
    below = F.c < s
    return Plan(build(F, L, None, stop=NOSTOP, rr=0, tag=tag), exit_long=below & shb(below), cooldown=3)


@strat("b_gap_open_3min_stop", "갭상승 시초가 매수 + 3분 시간 손절", "시간·갭", "TILNOTE 단타 강의 요약 묶음(페이지 미특정) — Y02", 1,
       "갭상승일(시가>전일 종가)에 시초가 매수를 전제로 한 청산 규칙. 손절=당일 시가 이탈, 개장 후 3분 안에 시가 부근을 돌파하는 양봉이 없으면 매도. "
       "해석: 엔진이 첫 봉 종가에서 판단하므로 09:31 시가에 매수(첫 1분봉이 시가 아래로 끝난 날은 이미 손절된 경우라 진입하지 않음 → 결과가 유리하게 치우칠 수 있음), "
       "돌파 양봉=시가 아래에서 시작해 시가 위로 끝난 양봉 또는 종가>첫 봉 고가인 양봉이 09:33까지 없으면 다음 시가에 청산, 익절 2R")
def s_gap_open_3min(F):
    do, pdc = F.ctx["dopen"], F.ctx["pdc"]
    L = (F.tod == 0) & (do > pdc)
    h0 = day_first(F, F.h)
    brk = (F.c > F.o) & (((F.o < do) & (F.c > do)) | (F.c > h0)) & (F.tod >= 1)
    ex = (F.tod == 2) & ~(dcum(F, brk.astype(float)) > 0)
    return Plan(build(F, L, None, stop_arr=(do, do), rr=2.0, tag="y02"), exit_long=ex)


@strat("b_gap_first_bear_short", "갭상승 첫 1분봉 장대음봉 = 하락 신호", "시간·갭", "TILNOTE 단타 강의 요약 묶음(페이지 미특정) — Y03", 1,
       "갭상승(7% 이상 갭은 제외) 뒤 첫 1분봉이 대량 거래 장대음봉이면 하락 전환 신호. "
       "해석: 출처의 '매도 신호'를 09:31 시가 매도(SOXS 매수)로 옮겨 방향만 시험, 장대음봉=몸통>=전일 1분봉 평균 몸통의 2배, 대량=전일 첫 1분봉 거래량 이상, "
       "손절=첫 봉 고가, 익절 2R. 7% 기준은 국내 개별주 수치를 그대로 씀")
def s_gap_first_bear(F):
    gap = F.ctx["gap"]
    pb, pv0 = prevday(F, np.abs(body(F)), "mean"), prevday(F, F.v, "first")
    Sx = (F.tod == 0) & (gap > 0) & (gap < 0.07) & (-body(F) >= 2 * pb) & (F.v >= pv0)
    return Plan(build(F, None, Sx, stop="bar", rr=2.0, tag="y03"))


@strat("b_kijun3_stoch_pullback", "3분 기준봉 + 1분 스토캐스틱 과매도 눌림", "거래량", "lilys.ai 단타 중급 강의 요약(강사 '양매매윤'으로 표기, 미검증) — Y04", 1,
       "3분봉 기준봉 뒤 조정 구간(완성된 3분봉 종가가 기준봉 종가 아래·시가 위)에서 1분봉 스토캐스틱 슬로우 %K가 20 이하로 내려오는 봉에 매수, 종가가 1분봉 일목 구름 위일 때만. 손절=기준봉 시가. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 스토캐스틱 5-3-3, 일목 9-26-52, 기준봉 뒤 30분까지 유효, 분할 매수는 1회 진입으로 단순화, 익절 2R")
def s_kijun3_stoch(F):
    ks = kijun_state(F, 3, 10)
    H, kd = HTF(F, 3)
    hc = up(H.c, kd)
    K, _ = STO(F, 5, 3, 3)
    _, _, sa, sb = ICHI(F)
    pb = (ks["since"] >= 1) & (hc < ks["c"]) & (hc > ks["o"]) & ~(ks["lmin"] <= ks["o"])
    L = pb & (K <= 20) & (shf(K) > 20) & (F.c > np.fmax(sa, sb))
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="y04"))


def _kijun_break(F, n=3, life=10):
    """n분 기준봉이 완성된 뒤 F 봉 종가가 기준봉 종가를 처음 넘는 봉(그 전에 기준봉 시가를 건드리지 않았을 것)."""
    ks = kijun_state(F, n, life)
    cond = (ks["since"] >= 1) & (F.c > ks["c"]) & ~(ks["lmin"] <= ks["o"])
    return first_per(cond, ks["kid"]), ks


@strat("b_kijun3_close_break", "3분 기준봉 종가 돌파", "거래량", "lilys.ai 단타 중급 강의 요약(강사 '양매매윤'으로 표기, 미검증) — Y05", 1,
       "3분봉 기준봉이 선 뒤 1분봉 종가가 기준봉 종가를 처음 넘으면 매수. 손절=기준봉 시가 이탈. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 기준봉 뒤 30분까지 유효, 익절 2R")
def s_kijun3_break(F):
    L, ks = _kijun_break(F)
    return Plan(build(F, L, None, stop_arr=(ks["o"], ks["o"]), rr=2.0, tag="y05"))


@strat("b_mid_bb_break_3m", "3분봉 중심선+볼린저 상단 동시 돌파", "오실레이터", "lilys.ai '필승단타법' 영상 요약(채널 미확인) — Y06", 3,
       "당일 최고·최저의 중간값(중심선)과 볼린저밴드 상단이 가까워진 뒤 3분봉 양봉이 두 선을 함께 돌파하면 매수. "
       "해석: 중심선=직전 봉까지의 당일 (고가+저가)/2, 볼린저 20/2, '가까워짐'=두 선 간격이 종가의 0.3% 이내, 개장 15분 뒤부터, 손절=중심선, 익절 2R(출처에 청산 규칙 없음)")
def s_mid_bb_break(F):
    _, u, _ = BB(F)
    pm, pu = shf((HOD(F) + LOD(F)) / 2), shf(u)
    near = np.abs(pu - pm) / F.c <= 0.003
    L = near & (F.c > F.o) & (F.c > np.fmax(pm, u)) & (shf(F.c) <= np.fmax(pm, pu)) & (bso(F) >= 5)
    return Plan(build(F, L, None, stop_arr=(pm, pm), rr=2.0, tag="y06"))


@strat("b_ma10_34_rsi_5m", "5분봉 10·34 이평 교차 + RSI 55/45", "이동평균", "마하세븐의 초단타 스캘핑으로 소개된 영상 요약(lilys.ai, 본인 확인 안 됨) — Y07", 5,
       "5분봉 10이평이 34이평을 상향 돌파하고 RSI>55면 매수, 하향 돌파하고 RSI<45면 매도(SOXS). 반대 교차에 청산. "
       "해석: 단순이평, RSI 14, 손절 -0.5%·익절 +1%(출처는 '짧게 정해 기계적으로'라고만 함)")
def s_ma10_34_rsi(F):
    a, b, r = S(F, 10), S(F, 34), R(F, 14)
    return Plan(build(F, xup(a, b) & (r > 55), xdn(a, b) & (r < 45), stop="pct0.5", rr=2.0, tag="y07"),
                exit_long=xdn(a, b), exit_short=xup(a, b))


@strat("b_ma5_hold_red_3m", "3분봉 5이평 비훼손 음봉 매수", "거래량", "lilys.ai '3분봉 단타매매 기법' 영상 요약(채널 미확인) — Y08", 3,
       "3분봉 기준봉 뒤 조정에서 5이평을 깨지 않는 거래량 감소 음봉(종가가 기준봉 종가 이하)에 매수. 손절=기준봉 몸통 중간선. "
       "해석: 기준봉=양봉·몸통과 거래량이 직전 20봉 평균의 2배 이상, 거래량 감소=직전 봉보다 적음, 기준봉 뒤 10봉까지 유효, 분할 매수는 1회로 단순화, 익절 2R. "
       "종목 조건(거래대금 순위 등)은 ETF 한 종목이라 적용하지 못함")
def s_ma5_hold_red(F):
    ks = kijun_state(F, 3, 10)
    s5 = S(F, 5)
    mid = (ks["o"] + ks["c"]) / 2
    L = (ks["since"] >= 1) & (F.c < F.o) & (F.c >= s5) & (F.v < shf(F.v)) & (F.c <= ks["c"]) & (F.c > mid) & ~(ks["lmin"] <= mid)
    return Plan(build(F, L, None, stop_arr=(mid, mid), rr=2.0, tag="y08"))


@strat("b_surge_pullback_ma20", "장대양봉 뒤 첫 눌림목(음봉 2~4개 → 양봉)", "거래량", "lilys.ai '급등주 분봉 매수 포인트' 영상 요약 — Y09(b)", 1,
       "대량 거래 장대양봉 뒤 음봉 2~4개가 이어지며 이평선 부근에서 멈추고 양봉으로 바뀌면 매수. "
       "해석: 1분봉(출처는 봉 주기 미기재), 장대양봉=몸통과 거래량이 직전 20봉 평균의 2배 이상, 이평=20이평(음봉 저가가 ±0.2% 이내), 장대양봉 뒤 10봉까지 유효, 손절=눌림 저점, 익절 2R")
def s_surge_pullback(F):
    ks = kijun_state(F, 1, 10)
    s20 = S(F, 20)
    run = shf(runlen(F.c < F.o))  # 직전 봉까지 이어진 음봉 수
    cand = (ks["since"] >= 3) & (F.c > F.o) & (run >= 2) & (run <= 4) & (ks["since"] > run)
    sigs = []
    for i in np.flatnonzero(cand):
        k = int(run[i])
        lo, ma = F.l[i - k:i], s20[i - k:i]
        if np.any(np.abs(lo / ma - 1) <= 0.002):
            sigs.append(Sig(i=int(i), side=1, stop=float(min(lo.min(), F.l[i])), rr=2.0, tag="y09b"))
    return Plan(sigs)


@strat("b_box_break_vol", "분봉 박스 상단 돌파 + 거래량", "가격 행동", "lilys.ai '급등주 분봉 매수 포인트' 영상 요약 — Y09(d)", 1,
       "분봉 박스권 상단을 거래량과 함께 돌파하면 매수, 양봉이 이미 3개 이어졌으면 추격하지 않음. "
       "해석: 1분봉, 박스=직전 20봉 고저 폭 1% 이내, 종가가 박스 상단 돌파·거래량>=20봉 평균의 2배, 손절=박스 중간값, 익절 2R")
def s_box_break(F):
    hh, ll = shf(rmax(F.h, 20)), shf(rmin(F.l, 20))
    chase = shf(runlen(F.c > F.o)) >= 3
    L = ((hh - ll) / ll <= 0.01) & (F.c > hh) & (F.v >= 2 * VMA(F)) & (bso(F) >= 20) & ~chase
    mid = (hh + ll) / 2
    return Plan(build(F, L, None, stop_arr=(mid, mid), rr=2.0, tag="y09d"), cooldown=5)
