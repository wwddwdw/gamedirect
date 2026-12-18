"""미래 참조 점검: 자료를 중간에서 잘라도 그 이전의 신호가 똑같이 나오는지 확인한다.

사용법: python3 -I lookahead_check.py <자료 폴더> [종목=SOXL]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import bt
import run_backtest as rb
import strategies as st


def sigset(frames, s, limit_1m):
    F = frames[s["tf"]]
    plan = s["fn"](F)
    out = set()
    for g in plan.sigs:
        j = int(F.end1[g.i])
        if j < limit_1m:
            out.add((j, g.side, round(float(g.stop), 4) if not np.isnan(g.stop) else None,
                     round(float(g.target), 4) if not np.isnan(g.target) else None))
    # 청산 신호·추적 손절선 배열도 경계 이전 구간을 함께 비교한다
    keep = np.asarray(F.end1) < limit_1m
    arrs = {}
    for name in ("exit_long", "exit_short", "trail_long", "trail_short"):
        a = getattr(plan, name, None)
        if a is not None:
            arrs[name] = np.asarray(a, float)[keep]
    return out, arrs


def arr_diff(a, b):
    """두 실행의 청산·추적 배열이 다른 곳을 설명하는 문자열 목록."""
    msgs = []
    for name in sorted(set(a) | set(b)):
        if name not in a or name not in b:
            msgs.append(f"{name}: present in only one run")
            continue
        x, y = a[name], b[name]
        if len(x) != len(y):
            msgs.append(f"{name}: length {len(x)} vs {len(y)}")
            continue
        with np.errstate(invalid="ignore"):
            same = np.isclose(x, y, rtol=1e-6, atol=1e-6, equal_nan=True)
        if not same.all():
            i = int(np.argmin(same))
            msgs.append(f"{name}: {int((~same).sum())} bars differ, first at frame bar {i} (full {x[i]}, cut {y[i]})")
    return msgs


def main():
    data_dir = sys.argv[1]
    symbol = sys.argv[2] if len(sys.argv) > 2 else "SOXL"
    rth, pre, frames, info = rb.load(data_dir, symbol)
    n = len(rth)
    bad = []
    for frac in (0.55, 0.83):
        cut = int(n * frac)
        cut_ts = rth.index[cut]
        # 잘린 자료를 같은 방식으로 다시 만든다
        import pandas as pd
        raw = bt.load_csv(os.path.join(data_dir, f"{symbol}_1m.csv"))
        raw2 = raw[raw.index < cut_ts]
        r2, p2 = bt.split_sessions(raw2)
        r2 = bt.regularize(r2)
        daily = None
        p = os.path.join(data_dir, f"{symbol}_1d.csv")
        if os.path.exists(p):
            daily = pd.read_csv(p, index_col=0)
            daily = daily[daily.index < str(cut_ts.date())] if False else daily
        f2 = bt.make_frames(r2)
        bt.add_context(f2, r2, p2, daily)
        full_other = dict(st.OTHER)
        st.OTHER.clear()
        for sym, of in full_other.items():
            al = of[1].df[of[1].df.index < cut_ts].reindex(r2.index)
            al = al.ffill().bfill()
            o2 = bt.make_frames(al)
            bt.add_context(o2, al, pre.iloc[0:0], None)
            st.OTHER[sym] = o2
        limit = len(r2) - 20  # 경계 20분은 비교에서 제외
        cut_sets = {}
        for s in st.REG:
            try:
                cut_sets[s["id"]] = sigset(f2, s, limit)
            except Exception as exc:
                bad.append((s["id"], frac, f"error on truncated data: {exc!r}"))
        st.OTHER.clear()
        st.OTHER.update(full_other)
        for s in st.REG:
            if s["id"] not in cut_sets:
                continue
            try:
                a = sigset(frames, s, limit)
            except Exception as exc:
                bad.append((s["id"], frac, f"error on full data: {exc!r}"))
                continue
            a, a_arr = a
            b, b_arr = cut_sets[s["id"]]
            if a != b:
                d1, d2 = sorted(a - b, key=repr)[:3], sorted(b - a, key=repr)[:3]
                bad.append((s["id"], frac, f"{len(a ^ b)} differing signals; only-full {d1}; only-cut {d2}"))
            for m in arr_diff(a_arr, b_arr):
                bad.append((s["id"], frac, m))
    if not bad:
        print(f"OK: {len(st.REG)} strategies, no look-ahead differences (entry signals, exit and trail arrays)")
    for b in bad:
        print("DIFF", *b)


if __name__ == "__main__":
    main()
