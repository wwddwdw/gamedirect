"""run_backtest.py 결과(results.csv, trades.csv, meta.json)를 한국어 표로 정리한다.

사용법:
    python3 -I analyze.py <결과 폴더> <저장할 .md 경로> [자료 설명 .md] [--target-only]

--target-only 를 주면 검증일 외의 날 표를 만들지 않는다 (다른 날 자료가 온전하지 않을 때).
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

MIN_N_DAY = 3      # 검증일 하루 순위에 넣는 최소 거래 수
MIN_N_OTHER = 10   # 다른 날 순위에 넣는 최소 거래 수


def pct(x, d=2, sign=True):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "–"
    return f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%"


def num(x, d=0):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return f"{x:.{d}f}"


def pval(x):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


def col(R, scope, win, key):
    name = f"{scope}_{win}_{key}"
    return R[name] if name in R else pd.Series(np.nan, index=R.index)


def rank_table(R, scope, win, sort_key, min_n, top=None, ascending=False):
    n = col(R, scope, win, "c0_n").fillna(0)
    sub = R[n >= min_n].copy()
    sub["_k"] = col(sub, scope, win, sort_key)
    sub = sub.sort_values("_k", ascending=ascending)
    if top:
        sub = sub.head(top)
    rows = []
    for i, (_, r) in enumerate(sub.iterrows(), 1):
        g = lambda k: r.get(f"{scope}_{win}_{k}", np.nan)
        hit, base = g("hit"), g("basehit")
        rows.append([
            i, f"{r['name']} (`{r['id']}`)", r["family"], f"{int(r['tf'])}분",
            f"{int(g('c0_n'))} ({int(g('n_long'))}/{int(g('n_short'))})",
            pct(g("c0_win"), 0, False), pct(hit, 0, False), pct(base, 0, False),
            pct(hit - base, 0) if not (pd.isna(hit) or pd.isna(base)) else "–", pval(g("p")),
            pct(g("gross")), pct(g("c7_total")), pct(g("c25_total")),
        ])
    header = ["순위", "기법", "계열", "봉", "거래 수 (매수/매도)", "승률", "방향 적중률", "무작위 기준", "초과", "p값",
              "비용 전 수익", "순수익 (수수료 0.07%)", "순수익 (수수료 0.25%)"]
    return md_table(header, rows), len(sub)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target_only = "--target-only" in sys.argv
    out_dir, md_path = args[0], args[1]
    note_path = args[2] if len(args) > 2 else None
    R = pd.read_csv(os.path.join(out_dir, "results.csv"))
    meta = json.load(open(os.path.join(out_dir, "meta.json"), encoding="utf-8"))
    tp = os.path.join(out_dir, "trades.csv")
    T = pd.read_csv(tp) if os.path.exists(tp) else pd.DataFrame()
    err = R[R["error"].notna()] if "error" in R else R.iloc[0:0]
    R = R[R["error"].isna()] if "error" in R else R
    slip = meta["slip_roundtrip"]
    n_other = 0 if target_only else meta["n_days"] - 1
    L = []
    A = L.append

    A(f"# {meta['symbol']} {meta['target']} 1분봉 검증 결과\n")
    A("이 파일은 `backtest/run_backtest.py`와 `backtest/analyze.py`가 만든 계산 결과다. 숫자는 모두 코드 출력에서 왔다.\n")
    if note_path and os.path.exists(note_path):
        A(open(note_path, encoding="utf-8").read().strip() + "\n")

    # ---------- 1. 검증일 요약
    A("## 1. 검증일 요약\n")
    chg_open = meta["close"] / meta["open"] - 1
    rows = [
        ["시가 / 고가 / 저가 / 종가", f"{meta['open']:.2f} / {meta['high']:.2f} / {meta['low']:.2f} / {meta['close']:.2f} 달러"],
        ["시가 대비 종가", pct(chg_open)],
        ["전일 종가 대비 시가(갭)", pct(meta.get("gap")) if meta.get("gap") is not None else "–"],
        ["전일 종가 대비 종가", pct(meta["close"] / meta["prev_close"] - 1) if meta.get("prev_close") else "–"],
        ["장중 고저 폭 (저가 대비)", pct(meta["high"] / meta["low"] - 1, sign=False)],
        ["정규장 거래량", f"{meta['volume']:,.0f}주"],
        ["프리장 고가 / 저가", f"{meta['pmh']:.2f} / {meta['pml']:.2f}" if meta.get("pmh") else "자료 없음"],
        ["1분봉 평균 ATR(14)", pct(meta["atr1_mean_pct"], 3, False)],
        ["자료 기간", f"{meta['first_day']} ~ {meta['last_day']} ({meta['n_days']}거래일, 비교에 쓴 다른 날 {n_other}일)"],
        ["검증한 기법 수", f"{len(R)}개 (오류 {len(err)}개 제외)"],
        ["가정한 슬리피지", f"편도 1센트 (왕복 {pct(slip, 3, False)})"],
    ]
    A(md_table(["항목", "값"], rows) + "\n")

    # ---------- 2. 기준선
    A("## 2. 무작위 진입 기준선\n")
    A("검증일의 모든 분에 아무 근거 없이 진입했을 때 '방향 적중'(진입가에서 1분봉 ATR의 3배만큼 유리한 쪽에 먼저 닿는 것, 60분 제한)이 나오는 비율이다. "
      "기법의 방향 적중률은 이 숫자와 견줘야 한다. 강한 상승일에는 아무 때나 사도 적중률이 높게 나온다.\n")
    rows = [
        ["개장 후 90분", pct(meta["base_hit_long_open90"], 1, False), pct(meta["base_hit_short_open90"], 1, False)],
        ["정규장 전체", pct(meta["base_hit_long_full"], 1, False), pct(meta["base_hit_short_full"], 1, False)],
    ]
    A(md_table(["구간", "무작위 매수 적중률", "무작위 매도 적중률"], rows) + "\n")
    for bid in ("base_long_open", "base_long_10"):
        b = R[R["id"] == bid]
        if len(b):
            b = b.iloc[0]
            A(f"- 비교 기준 `{bid}` ({b['name']}): 검증일 비용 전 {pct(b.get('t_full_gross'))}, 수수료 0.07% 적용 {pct(b.get('t_full_c7_total'))}")
    A("")

    # ---------- 3~4. 검증일 순위
    for win, title in (("open90", "개장 후 90분에 진입한 거래"), ("full", "정규장 전체")):
        A(f"## 검증일 순위: {title}\n")
        n_all = col(R, "t", win, "c0_n").fillna(0)
        A(f"거래가 한 번이라도 나온 기법 {int((n_all > 0).sum())}개, 거래가 없던 기법 {int((n_all == 0).sum())}개. "
          f"아래 표는 거래 {MIN_N_DAY}건 이상인 기법만 순수익(수수료 0.07%) 순으로 실었다.\n")
        tb, k = rank_table(R, "t", win, "c7_total", MIN_N_DAY)
        A(tb + "\n")
        A(f"### 방향 적중률 초과 순 ({title}, 거래 {MIN_N_DAY}건 이상)\n")
        R2 = R.copy()
        R2[f"t_{win}_excess"] = col(R, "t", win, "hit") - col(R, "t", win, "basehit")
        tb, k = rank_table(R2, "t", win, "excess", MIN_N_DAY, top=25)
        A(tb + "\n")
        few = R[(n_all > 0) & (n_all < MIN_N_DAY)]
        if len(few):
            A(f"### 거래 {MIN_N_DAY}건 미만 ({title})\n")
            rows = []
            for _, r in few.sort_values(f"t_{win}_c7_total", ascending=False).iterrows():
                rows.append([f"{r['name']} (`{r['id']}`)", r["family"], int(r[f"t_{win}_c0_n"]),
                             pct(r[f"t_{win}_c0_win"], 0, False), pct(r[f"t_{win}_gross"]), pct(r[f"t_{win}_c7_total"])])
            A(md_table(["기법", "계열", "거래 수", "승률", "비용 전 수익", "순수익 (수수료 0.07%)"], rows) + "\n")

    # ---------- 5. 다른 날
    if n_other > 0:
        for win, title in (("open90", "개장 후 90분"), ("full", "정규장 전체")):
            A(f"## 다른 {n_other}거래일 순위: {title}\n")
            A(f"검증일을 뺀 나머지 날의 합계다. 거래 {MIN_N_OTHER}건 이상인 기법만, 순수익(수수료 0.07%) 순.\n")
            sub = R[col(R, "o", win, "c0_n").fillna(0) >= MIN_N_OTHER].copy()
            sub = sub.sort_values(f"o_{win}_c7_total", ascending=False)
            rows = []
            for i, (_, r) in enumerate(sub.iterrows(), 1):
                g = lambda k: r.get(f"o_{win}_{k}", np.nan)
                hit, base = g("hit"), g("basehit")
                rows.append([
                    i, f"{r['name']} (`{r['id']}`)", r["family"], int(g("c0_n")), int(g("days")),
                    pct(g("c0_win"), 0, False), pct(hit, 0, False), pct(base, 0, False), pct(hit - base, 0), pval(g("p")),
                    pct(g("gross")), pct(g("c7_total")), pct(g("c7_avg"), 3), pct(g("posdays"), 0, False), pct(g("c7_mdd"), 2, False),
                ])
            A(md_table(["순위", "기법", "계열", "거래 수", "거래한 날", "승률", "방향 적중률", "무작위 기준", "초과", "p값",
                        "비용 전 수익 합", "순수익 합 (0.07%)", "거래당 순수익", "수익 난 날 비율", "최대 낙폭"], rows) + "\n")

    # ---------- 6. 양쪽에서 살아남은 기법
    if n_other > 0:
        A("## 검증일과 다른 날 양쪽에서 통한 기법\n")
    for win, title in ((("open90", "개장 후 90분"), ("full", "정규장 전체")) if n_other > 0 else ()):
        t_n, o_n = col(R, "t", win, "c0_n").fillna(0), col(R, "o", win, "c0_n").fillna(0)
        t_ex = col(R, "t", win, "hit") - col(R, "t", win, "basehit")
        o_ex = col(R, "o", win, "hit") - col(R, "o", win, "basehit")
        ok = (t_n >= 1) & (o_n >= MIN_N_OTHER) & (col(R, "t", win, "c7_total") > 0) & (col(R, "o", win, "c7_total") > 0) & (t_ex > 0) & (o_ex > 0)
        sub = R[ok].copy()
        sub["_o"] = col(sub, "o", win, "c7_avg")
        sub = sub.sort_values("_o", ascending=False)
        A(f"### {title}\n")
        A("조건: 검증일 순수익(0.07%) > 0, 다른 날 순수익 합 > 0, 양쪽 모두 방향 적중률이 무작위 기준보다 높음, "
          f"다른 날 거래 {MIN_N_OTHER}건 이상. 조건을 채운 기법 {len(sub)}개 / 전체 {len(R)}개.\n")
        rows = []
        for _, r in sub.iterrows():
            rows.append([
                f"{r['name']} (`{r['id']}`)", r["family"],
                int(r[f"t_{win}_c0_n"]), pct(r[f"t_{win}_c7_total"]), pct(r[f"t_{win}_hit"] - r[f"t_{win}_basehit"], 0),
                int(r[f"o_{win}_c0_n"]), pct(r[f"o_{win}_c7_total"]), pct(r[f"o_{win}_c7_avg"], 3),
                pct(r[f"o_{win}_hit"] - r[f"o_{win}_basehit"], 0), pval(r[f"o_{win}_p"]), pct(r[f"o_{win}_posdays"], 0, False),
                pct(r[f"o_{win}_c25_total"]),
            ])
        if rows:
            A(md_table(["기법", "계열", "검증일 거래", "검증일 순수익", "검증일 적중 초과", "다른 날 거래", "다른 날 순수익 합",
                        "다른 날 거래당", "다른 날 적중 초과", "다른 날 p값", "수익 난 날 비율", "다른 날 순수익 합 (수수료 0.25%)"], rows) + "\n")
        else:
            A("해당 없음.\n")

    # ---------- 7. 계열별
    A("## 계열별 요약\n")
    A("계열 안 기법들의 중앙값이다. '수익 기법 수'는 순수익(0.07%)이 0보다 큰 기법의 수.\n")
    for scope, sname in (("t", "검증일"), ("o", f"다른 {n_other}거래일")):
        if scope == "o" and n_other <= 0:
            continue
        for win, title in (("open90", "개장 후 90분"), ("full", "정규장 전체")):
            rows = []
            for fam, g in R.groupby("family", sort=False):
                n = col(g, scope, win, "c0_n").fillna(0)
                act = g[n > 0]
                if not len(act):
                    rows.append([fam, len(g), 0, "–", "–", "–", "–", "–"])
                    continue
                ex = col(act, scope, win, "hit") - col(act, scope, win, "basehit")
                net = col(act, scope, win, "c7_total")
                rows.append([fam, len(g), len(act), num(col(act, scope, win, "c0_n").median(), 0),
                             pct(col(act, scope, win, "c0_win").median(), 0, False), pct(ex.median(), 0),
                             pct(net.median()), f"{int((net > 0).sum())} / {len(act)}"])
            A(f"### {sname}, {title}\n")
            A(md_table(["계열", "기법 수", "거래 나온 기법", "거래 수 중앙값", "승률 중앙값", "적중 초과 중앙값", "순수익 중앙값", "수익 기법 수"], rows) + "\n")

    # ---------- 8. 매수만 / 매도만
    if len(T):
        A("## 검증일 매수 신호와 매도 신호 분해\n")
        A("매도 신호는 SOXS(반대 방향 상품)를 사는 것으로 가정해 SOXL 수익률의 부호를 뒤집어 계산했다. 수익률은 슬리피지만 뺀 값(수수료 0%).\n")
        tgt_day = T["day"].max() if "day" in T else None
        days_in = sorted(T["day"].unique())
        # 검증일의 day 번호: trades_target_day.csv 와 동일
        tdp = os.path.join(out_dir, "trades_target_day.csv")
        TD = pd.read_csv(tdp) if os.path.exists(tdp) else T.iloc[0:0]
        rows = []
        for wname, (lo, hi) in (("개장 후 90분", (0, 90)), ("정규장 전체", (0, 390))):
            sub = TD[(TD["tod"] >= lo) & (TD["tod"] < hi)]
            for side, sname in ((1, "매수"), (-1, "매도")):
                s = sub[sub["side"] == side]
                if not len(s):
                    rows.append([wname, sname, 0, "–", "–", "–", "–"])
                    continue
                r = s["ret"] - slip
                per = r.groupby(s["id"]).sum()
                rows.append([wname, sname, len(s), pct((r > 0).mean(), 0, False), pct(s["hit"].mean(), 0, False),
                             pct(r.mean(), 3), f"{int((per > 0).sum())} / {len(per)}"])
        A(md_table(["구간", "방향", "전체 거래 수", "승률", "방향 적중률", "거래당 순수익", "수익 낸 기법 수"], rows) + "\n")

        # 진입 시각대별
        A("## 검증일 진입 시각대별 성적 (모든 기법 합산)\n")
        rows = []
        bins = [(0, 5), (5, 15), (15, 30), (30, 60), (60, 90), (90, 150), (150, 270), (270, 390)]
        for lo, hi in bins:
            s = TD[(TD["tod"] >= lo) & (TD["tod"] < hi)]
            if not len(s):
                continue
            r = s["ret"] - slip
            t0 = pd.Timestamp("2000-01-01 09:30") + pd.Timedelta(minutes=lo)
            t1 = pd.Timestamp("2000-01-01 09:30") + pd.Timedelta(minutes=hi)
            rows.append([f"{t0:%H:%M}~{t1:%H:%M}", len(s), f"{int((s['side'] == 1).sum())}/{int((s['side'] == -1).sum())}",
                         pct((r > 0).mean(), 0, False), pct(s["hit"].mean(), 0, False), pct(r.mean(), 3)])
        A(md_table(["진입 시각 (뉴욕)", "거래 수", "매수/매도", "승률", "방향 적중률", "거래당 순수익"], rows) + "\n")

    # ---------- 9. 다중 비교
    A("## 여러 기법을 한꺼번에 시험할 때의 우연\n")
    for scope, sname in (("t", "검증일"), ("o", f"다른 {n_other}거래일")):
        if scope == "o" and n_other <= 0:
            continue
        for win, title in (("open90", "개장 후 90분"), ("full", "정규장 전체")):
            p = col(R, scope, win, "p").dropna()
            if not len(p):
                continue
            A(f"- {sname}, {title}: p값이 계산된 기법 {len(p)}개 중 p<0.05는 {int((p < 0.05).sum())}개 "
              f"(우연만으로 기대되는 수는 많아야 약 {len(p) * 0.05:.1f}개), p<0.01은 {int((p < 0.01).sum())}개 (많아야 약 {len(p) * 0.01:.1f}개), "
              f"가장 작은 p값 {pval(float(p.min()))}, 본페로니 기준 {0.05 / len(p):.4f}")
            nn = col(R, scope, win, "c0_n").fillna(0)
            p5 = col(R, scope, win, "p")[nn >= 5].dropna()
            if len(p5):
                A(f"  - 신호가 서너 건 이하인 기법은 전부 맞혀도 p<0.05가 나오기 어려워 위 기대 개수는 과대평가다. 신호 5건 이상인 {len(p5)}개만 세면 "
                  f"p<0.05는 {int((p5 < 0.05).sum())}개(많아야 약 {len(p5) * 0.05:.1f}개 기대), p<0.01은 {int((p5 < 0.01).sum())}개, 본페로니 기준 {0.05 / len(p5):.4f}")
    A("")

    # ---------- 10. 거래 없음 / 오류
    n_t = col(R, "t", "full", "c0_n").fillna(0)
    none = R[n_t == 0]
    A("## 검증일에 신호가 한 번도 나오지 않은 기법\n")
    A(", ".join(f"{r['name']} (`{r['id']}`)" for _, r in none.iterrows()) if len(none) else "없음.")
    A("")
    if len(err):
        A("## 계산 오류로 빠진 기법\n")
        for _, r in err.iterrows():
            A(f"- `{r['id']}` {r['name']}: {r['error']}")
        A("")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {md_path}: {len(L)} blocks")


if __name__ == "__main__":
    main()
