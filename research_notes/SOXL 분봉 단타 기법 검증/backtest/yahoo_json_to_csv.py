"""download_minute_bars.ps1 이 받은 Yahoo 차트 JSON을 검증 코드가 읽는 CSV로 바꾼다.

사용법: python3 -I yahoo_json_to_csv.py <JSON 폴더> <CSV를 쓸 폴더>

- <종목>_1m_<번호>.json 여러 개 -> <종목>_1m.csv (ts, open, high, low, close, volume; 시각은 UTC)
- SOXL_1d.json -> SOXL_1d.csv (date, open, high, low, close, volume; 날짜는 뉴욕 기준)
JSON 폴더의 파일은 자료로만 읽는다.
"""
import glob
import json
import os
import re
import sys

import pandas as pd


def read_chart(path):
    """Yahoo v8 chart 응답 하나를 (시각 초, 시가, 고가, 저가, 종가, 거래량) 표로 바꾼다."""
    try:
        d = json.load(open(path, encoding="utf-8-sig"))
        ch = d["chart"]
        if ch.get("error") or not ch.get("result"):
            return None, f"응답에 자료 없음 ({ch.get('error')})"
        r = ch["result"][0]
        ts = r.get("timestamp") or []
        q = (r.get("indicators", {}).get("quote") or [{}])[0]
        if not ts or not q:
            return None, "봉 없음"
        df = pd.DataFrame({"t": ts, "open": q.get("open"), "high": q.get("high"), "low": q.get("low"),
                           "close": q.get("close"), "volume": q.get("volume")})
    except Exception as exc:  # 깨진 파일은 건너뛴다
        return None, f"읽기 실패 ({exc!r})"
    df = df.dropna(subset=["open", "high", "low", "close"])
    df["volume"] = df["volume"].fillna(0)
    return df, ""


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    groups = {}
    for p in sorted(glob.glob(os.path.join(src, "*_1m_*.json"))):
        m = re.fullmatch(r"([A-Z]{1,6})_1m_\d+\.json", os.path.basename(p))
        if m:
            groups.setdefault(m.group(1), []).append(p)
    for sym, paths in sorted(groups.items()):
        parts = []
        for p in paths:
            df, why = read_chart(p)
            if df is None:
                print(f"  {os.path.basename(p)}: {why}")
            elif len(df):
                parts.append(df)
        if not parts:
            print(f"{sym}: 쓸 수 있는 자료 없음")
            continue
        df = pd.concat(parts)
        df["t"] = (df["t"].astype("int64") // 60) * 60  # 진행 중인 마지막 봉은 분 단위로 내림
        df = df.drop_duplicates("t", keep="last").sort_values("t")
        ts = pd.to_datetime(df["t"], unit="s", utc=True)
        out = df[["open", "high", "low", "close", "volume"]].copy()
        out.insert(0, "ts", ts.dt.strftime("%Y-%m-%dT%H:%M:%SZ").values)
        out.to_csv(os.path.join(dst, f"{sym}_1m.csv"), index=False)
        ny = ts.dt.tz_convert("America/New_York")
        rth = (ny.dt.hour * 60 + ny.dt.minute >= 570) & (ny.dt.hour * 60 + ny.dt.minute < 960)
        per_day = ny[rth.values].dt.date.value_counts().sort_index()
        print(f"{sym}_1m.csv: {len(out):,}행, 정규장 {len(per_day)}거래일 ({per_day.index.min()} ~ {per_day.index.max()}), "
              f"하루 정규장 봉 수 최소 {per_day.min()} / 중앙값 {int(per_day.median())}, 정규장 밖 봉 {int((~rth).sum()):,}개")
    p = os.path.join(src, "SOXL_1d.json")
    if os.path.exists(p):
        df, why = read_chart(p)
        if df is None:
            print(f"SOXL_1d.json: {why}")
        else:
            day = pd.to_datetime(df["t"], unit="s", utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
            out = df[["open", "high", "low", "close", "volume"]].copy()
            out.insert(0, "date", day.values)
            out = out.drop_duplicates("date", keep="last")
            out.to_csv(os.path.join(dst, "SOXL_1d.csv"), index=False)
            print(f"SOXL_1d.csv: {len(out)}행 ({out['date'].iloc[0]} ~ {out['date'].iloc[-1]})")


if __name__ == "__main__":
    main()
