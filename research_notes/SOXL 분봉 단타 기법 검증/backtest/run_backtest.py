"""수집한 단타 기법을 SOXL 1분봉에 적용해 비교한다.

사용법:
    python3 -I run_backtest.py <자료 폴더> <검증일 YYYY-MM-DD> <결과 폴더> [종목=SOXL]

자료 폴더에는 <종목>_1m.csv (ts, open, high, low, close, volume; ts는 UTC)와
선택적으로 <종목>_1d.csv (date, open, high, low, close, volume)가 있어야 한다.
"""
from __future__ import annotations

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import glob
import importlib

import bt
import strategies as st

# strategies_extra_*.py 가 있으면 함께 등록한다.
# 환경 변수 BT_EXTRA=b (또는 a,b) 를 주면 그 접미사의 파일만 불러온다 (개발 중인 다른 파일의 오류를 피하는 용도).
_only = [x for x in os.environ.get("BT_EXTRA", "").split(",") if x]
for _p in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "strategies_extra_*.py"))):
    _m = os.path.splitext(os.path.basename(_p))[0]
    if _only and _m.rsplit("_", 1)[-1] not in _only:
        continue
    importlib.import_module(_m)

OTHER_SYMBOLS = ("QQQ", "SOXX", "NVDA", "SOXS")

SLIP_PER_SIDE = 0.01  # 달러: 살 때 1센트 비싸게, 팔 때 1센트 싸게 체결된다고 가정
COMMISSIONS = {"수수료 0%": 0.0, "수수료 0.07%": 0.0007, "수수료 0.25%": 0.0025}  # 편도
WINDOWS = {"open90": (0, 90), "full": (0, 390)}


def load(data_dir, symbol):
    raw = bt.load_csv(os.path.join(data_dir, f"{symbol}_1m.csv"))
    rth, pre = bt.split_sessions(raw)
    rth = bt.regularize(rth)
    daily = None
    p = os.path.join(data_dir, f"{symbol}_1d.csv")
    if os.path.exists(p):
        daily = pd.read_csv(p, index_col=0)
    frames = bt.make_frames(rth)
    info = bt.add_context(frames, rth, pre, daily)
    st.OTHER.clear()
    for sym in OTHER_SYMBOLS:
        q = os.path.join(data_dir, f"{sym}_1m.csv")
        if not os.path.exists(q):
            continue
        o_rth, o_pre = bt.split_sessions(bt.load_csv(q))
        al = o_rth[["open", "high", "low", "close", "volume"]].reindex(rth.index)
        if al["close"].notna().mean() < 0.9:
            continue  # 겹치는 구간이 너무 적으면 쓰지 않는다
        al["volume"] = al["volume"].fillna(0.0)
        al["close"] = al["close"].ffill().bfill()
        for col in ("open", "high", "low"):
            al[col] = al[col].fillna(al["close"])
        of = bt.make_frames(al)
        bt.add_context(of, al, o_pre, None)
        st.OTHER[sym] = of
    return rth, pre, frames, info


def binom_p(k, n, p):
    """단측 이항 검정: 적중이 k번 이상 나올 확률."""
    if n == 0 or not (0 < p < 1):
        return float("nan")
    k = int(math.floor(k + 1e-9))
    # 로그 공간에서 더한다 (거래가 1,000건을 넘으면 조합 수가 float 범위를 넘는다)
    lp, lq = math.log(p), math.log(1 - p)
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq for i in range(k, n + 1)]
    if not logs:
        return 0.0
    m = max(logs)
    return float(min(1.0, math.exp(m) * sum(math.exp(x - m) for x in logs)))


def main():
    data_dir, target, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    symbol = sys.argv[4] if len(sys.argv) > 4 else "SOXL"
    os.makedirs(out_dir, exist_ok=True)
    rth, pre, frames, info = load(data_dir, symbol)
    M = frames[1]
    days = M.ctx["days"]
    tday = pd.Timestamp(target).date()
    if tday not in days:
        sys.exit(f"{target} 자료가 없습니다. 있는 날짜: {days[0]} ~ {days[-1]}")
    tid = days.index(tday)
    atr1 = np.asarray(bt.atr(M.df, 14), float)
    price = float(M.c[M.day == tid].mean())
    slip = 2 * SLIP_PER_SIDE / price

    def slip_for(d_list):
        """왕복 슬리피지(%)를 그 구간의 평균 가격으로 환산한다."""
        m = np.isin(M.day, d_list)
        return 2 * SLIP_PER_SIDE / float(M.c[m].mean()) if m.any() else slip

    # ---- 기준선: 그날 모든 분에 무작위로 진입했다면 방향 적중률이 얼마인가
    base = {}
    for d in range(len(days)):
        idx = np.flatnonzero((M.day == d) & (M.tod >= 1) & (M.tod <= 375))
        fake = pd.DataFrame({"ei": np.r_[idx, idx], "side": np.r_[np.ones(len(idx)), -np.ones(len(idx))].astype(int)})
        fs = bt.forward_stats(M, fake, atr1)
        fs["tod"] = M.tod[fs["ei"].to_numpy()]
        base[d] = fs

    def base_rate(d_list, side, lo, hi, col="hit"):
        parts = [base[d][(base[d]["side"] == side) & (base[d]["tod"] >= lo) & (base[d]["tod"] < hi)][col] for d in d_list]
        x = pd.concat(parts) if parts else pd.Series(dtype=float)
        return float(x.mean()) if len(x) else float("nan")

    rows, all_trades = [], []
    for s in st.REG:
        F = frames[s["tf"]]
        try:
            plan = s["fn"](F)
            T, skipped = bt.simulate(M, F, plan)
        except Exception as exc:  # 한 기법이 실패해도 나머지는 계속
            rows.append(dict(id=s["id"], name=s["name"], family=s["family"], src=s["src"], tf=s["tf"], error=repr(exc)))
            continue
        T = bt.forward_stats(M, T, atr1) if len(T) else T
        if len(T):
            T2 = T.copy()
            T2["id"] = s["id"]
            T2["entry_time"] = M.df.index[T2["ei"].to_numpy()].strftime("%Y-%m-%d %H:%M")
            T2["exit_time"] = M.df.index[T2["xi"].to_numpy()].strftime("%Y-%m-%d %H:%M")
            all_trades.append(T2)
        row = dict(id=s["id"], name=s["name"], family=s["family"], src=s["src"], tf=s["tf"], desc=s["desc"], skipped=skipped)
        for scope, dsel in (("t", [tid]), ("o", [d for d in range(len(days)) if d != tid]), ("a", list(range(len(days))))):
            if not dsel:
                continue
            slip_s = slip_for(dsel)
            for wname, (lo, hi) in WINDOWS.items():
                sub = T[(T["day"].isin(dsel)) & (T["tod"] >= lo) & (T["tod"] < hi)] if len(T) else T
                for cname, com in COMMISSIONS.items():
                    sm = bt.summarize(sub, cost=slip_s + 2 * com)
                    tag = {"수수료 0%": "c0", "수수료 0.07%": "c7", "수수료 0.25%": "c25"}[cname]
                    for k in ("n", "win", "total", "avg", "pf", "mdd"):
                        row[f"{scope}_{wname}_{tag}_{k}"] = sm.get(k, np.nan)
                    if tag == "c0":
                        for k in ("n_long", "n_short", "hit", "dir5", "dir15", "fwd5", "fwd15", "fwd30", "held", "avg_win", "avg_loss"):
                            row[f"{scope}_{wname}_{k}"] = sm.get(k, np.nan)
                        g = bt.summarize(sub, cost=0.0)
                        row[f"{scope}_{wname}_gross"] = g.get("total", np.nan)
                        row[f"{scope}_{wname}_days"] = int(sub["day"].nunique()) if len(sub) else 0
                        nl, ns = sm.get("n_long", 0), sm.get("n_short", 0)
                        if sm.get("n", 0):
                            exp = (nl * base_rate(dsel, 1, lo, hi) + ns * base_rate(dsel, -1, lo, hi)) / (nl + ns)
                            row[f"{scope}_{wname}_basehit"] = exp
                            row[f"{scope}_{wname}_p"] = binom_p(sm["hit"] * sm["n"], sm["n"], exp)
                            # 날짜별 순수익(일 단위 일관성)
                            r = sub["ret"] - slip_s - 2 * COMMISSIONS["수수료 0.07%"]
                            by = r.groupby(sub["day"]).sum()
                            row[f"{scope}_{wname}_posdays"] = float((by > 0).mean())
                            row[f"{scope}_{wname}_worstday"] = float(by.min())
                            row[f"{scope}_{wname}_bestday"] = float(by.max())
        rows.append(row)

    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(out_dir, "results.csv"), index=False)
    if all_trades:
        TT = pd.concat(all_trades)
        TT.to_csv(os.path.join(out_dir, "trades.csv"), index=False)
        TT[TT["day"] == tid].to_csv(os.path.join(out_dir, "trades_target_day.csv"), index=False)
    # 검증일 요약
    g = M.df[M.day == tid]
    meta = dict(
        symbol=symbol, target=str(tday), n_days=len(days), first_day=str(days[0]), last_day=str(days[-1]),
        open=float(g["open"].iloc[0]), high=float(g["high"].max()), low=float(g["low"].min()), close=float(g["close"].iloc[-1]),
        volume=float(g["volume"].sum()), bars=int(len(g)),
        prev_close=float(info.loc[tday, "pdc"]) if not np.isnan(info.loc[tday, "pdc"]) else None,
        gap=float(info.loc[tday, "gap"]) if not np.isnan(info.loc[tday, "gap"]) else None,
        pmh=float(info.loc[tday, "pmh"]) if not np.isnan(info.loc[tday, "pmh"]) else None,
        pml=float(info.loc[tday, "pml"]) if not np.isnan(info.loc[tday, "pml"]) else None,
        slip_roundtrip=slip, avg_price=price, n_strategies=len(st.REG),
        base_hit_long_open90=base_rate([tid], 1, 0, 90), base_hit_short_open90=base_rate([tid], -1, 0, 90),
        base_hit_long_full=base_rate([tid], 1, 0, 390), base_hit_short_full=base_rate([tid], -1, 0, 390),
        atr1_mean_pct=float(np.nanmean(atr1[M.day == tid] / M.c[M.day == tid])),
    )
    with open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    g.to_csv(os.path.join(out_dir, f"{symbol}_{tday}_1m.csv"))
    err = R[R.get("error").notna()] if "error" in R else R.iloc[0:0]
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"strategies: {len(R)}, errors: {len(err)}")
    for _, e in err.iterrows():
        print("  ERROR", e["id"], e["error"])


if __name__ == "__main__":
    main()
