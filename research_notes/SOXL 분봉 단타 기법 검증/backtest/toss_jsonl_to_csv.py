"""download_toss_candles.ps1 이 받은 토스증권 캔들 응답을 검증 코드가 읽는 CSV로 바꾼다.

사용법: python3 -I toss_jsonl_to_csv.py <JSONL 폴더> <CSV를 쓸 폴더>

- <종목>_1m.jsonl (한 줄에 응답 한 쪽) -> <종목>_1m.csv (ts, open, high, low, close, volume; 시각은 UTC, 봉 시작 시각)
- SOXL_1d.jsonl -> SOXL_1d.csv (date, open, high, low, close, volume)
토스 1분봉의 timestamp 는 봉 종료 시각([timestamp-1분, timestamp) 구간)이라 1분을 빼서 시작 시각으로 맞춘다.
일봉의 timestamp 는 거래일의 현지 자정이라 날짜 부분만 쓴다.
JSONL 폴더의 파일은 자료로만 읽는다.
"""
import glob
import json
import os
import re
import sys

import pandas as pd

COLS = {"openPrice": "open", "highPrice": "high", "lowPrice": "low", "closePrice": "close", "volume": "volume"}


def read_pages(path):
    """응답 여러 쪽을 봉 목록 하나로 모은다. 깨진 줄과 오류 응답은 세어서 알려 준다."""
    rows, skipped, currencies = [], 0, set()
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                candles = json.loads(line)["result"]["candles"]
            except Exception:
                skipped += 1
                continue
            for c in candles:
                try:
                    row = {"timestamp": str(c["timestamp"])}
                    for k, name in COLS.items():
                        row[name] = float(c[k])
                except Exception:
                    skipped += 1
                    continue
                currencies.add(str(c.get("currency")))
                rows.append(row)
    return pd.DataFrame(rows), skipped, currencies


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, "*_1m.jsonl"))):
        m = re.fullmatch(r"([A-Z]{1,6})_1m\.jsonl", os.path.basename(p))
        if not m:
            continue
        sym = m.group(1)
        df, skipped, cur = read_pages(p)
        if skipped:
            print(f"  {sym}: 읽지 못한 줄·봉 {skipped}개")
        if df.empty:
            print(f"{sym}: 쓸 수 있는 자료 없음")
            continue
        end = pd.to_datetime(df["timestamp"], utc=True, format="ISO8601")
        df["t"] = end.dt.floor("min") - pd.Timedelta(minutes=1)  # 봉 종료 시각 -> 시작 시각
        n_raw = len(df)
        df = df.drop_duplicates("t", keep="first").sort_values("t")
        out = df[["open", "high", "low", "close", "volume"]].copy()
        out.insert(0, "ts", df["t"].dt.strftime("%Y-%m-%dT%H:%M:%SZ").values)
        out.to_csv(os.path.join(dst, f"{sym}_1m.csv"), index=False)
        ny = df["t"].dt.tz_convert("America/New_York")
        mins = ny.dt.hour * 60 + ny.dt.minute
        rth = (mins >= 570) & (mins < 960) & (ny.dt.dayofweek < 5)
        per_day = ny[rth.values].dt.date.value_counts().sort_index()
        bad = int(((out["high"] < out[["open", "close"]].max(axis=1)) | (out["low"] > out[["open", "close"]].min(axis=1))).sum())
        if len(per_day):
            span = (f"정규장 {len(per_day)}거래일 ({per_day.index.min()} ~ {per_day.index.max()}), "
                    f"하루 정규장 봉 수 최소 {per_day.min()} / 중앙값 {int(per_day.median())}")
        else:
            span = "정규장 시간대 봉 없음"
        print(f"{sym}_1m.csv: {len(out):,}행 (겹친 봉 {n_raw - len(out):,}개 제거), {span}, "
              f"정규장 밖 봉 {int((~rth).sum()):,}개, 고가·저가가 시가·종가와 어긋난 봉 {bad}개, 통화 {sorted(cur)}")
    p = os.path.join(src, "SOXL_1d.jsonl")
    if os.path.exists(p):
        df, skipped, _ = read_pages(p)
        if df.empty:
            print("SOXL_1d.jsonl: 쓸 수 있는 자료 없음")
        else:
            out = df[["open", "high", "low", "close", "volume"]].copy()
            out.insert(0, "date", df["timestamp"].str[:10].values)
            out = out.drop_duplicates("date", keep="first").sort_values("date")
            out.to_csv(os.path.join(dst, "SOXL_1d.csv"), index=False)
            print(f"SOXL_1d.csv: {len(out)}일 ({out['date'].iloc[0]} ~ {out['date'].iloc[-1]})")


if __name__ == "__main__":
    main()
