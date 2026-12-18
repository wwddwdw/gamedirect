"""SOXL 등 1분봉 내려받기 (내 PC에서 실행하는 용도).

사용법 (명령 프롬프트 또는 PowerShell):
    pip install yfinance
    python download_minute_bars.py

실행하면 같은 폴더에 soxl_minute_data.zip 파일이 만들어집니다.
이 파일을 Claude 대화창에 올려 주세요.

받는 자료 (Yahoo Finance, 최근 약 4주):
  - SOXL 1분봉 (프리장·애프터장 포함)
  - SOXS, SOXX, QQQ, NVDA 1분봉 (정규장)
  - SOXL 일봉 6개월
"""
import datetime as dt
import pathlib
import sys
import zipfile

try:
    import yfinance as yf
except ImportError:
    sys.exit("yfinance가 없습니다. 먼저  pip install yfinance  를 실행해 주세요.")

WITH_EXTENDED = ["SOXL"]
REGULAR_ONLY = ["SOXS", "SOXX", "QQQ", "NVDA"]
OUT = pathlib.Path(__file__).resolve().parent / "soxl_minute_data.zip"


def minute_bars(symbol: str, prepost: bool):
    ticker = yf.Ticker(symbol)
    now = dt.datetime.now(dt.timezone.utc)
    parts = []
    for k in range(4):  # 7일씩 4번 = 최근 약 28일 (Yahoo는 1분봉을 최근 30일만 제공)
        end = now - dt.timedelta(days=7 * k)
        start = end - dt.timedelta(days=7)
        try:
            df = ticker.history(start=start, end=end, interval="1m", prepost=prepost, auto_adjust=False)
        except Exception as exc:  # 한 구간이 실패해도 나머지는 계속 받는다
            print(f"  {symbol} {start:%m-%d}~{end:%m-%d}: 실패 ({exc})")
            continue
        if len(df):
            parts.append(df)
    if not parts:
        return None
    import pandas as pd

    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df.index = df.index.tz_convert("UTC")
    out = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    out.columns = ["open", "high", "low", "close", "volume"]
    out.index.name = "ts"
    return out


def main():
    files = {}
    for sym in WITH_EXTENDED + REGULAR_ONLY:
        print(f"{sym} 1분봉 받는 중...")
        df = minute_bars(sym, prepost=sym in WITH_EXTENDED)
        if df is None or not len(df):
            print(f"  {sym}: 받은 자료가 없습니다.")
            continue
        print(f"  {sym}: {len(df):,}행, {df.index[0]:%Y-%m-%d %H:%M} ~ {df.index[-1]:%Y-%m-%d %H:%M} (UTC)")
        files[f"{sym}_1m.csv"] = df.to_csv(date_format="%Y-%m-%dT%H:%M:%SZ")
    print("SOXL 일봉 받는 중...")
    try:
        d = yf.Ticker("SOXL").history(period="6mo", interval="1d", auto_adjust=False)
        d = d[["Open", "High", "Low", "Close", "Volume"]]
        d.columns = ["open", "high", "low", "close", "volume"]
        d.index = d.index.strftime("%Y-%m-%d")
        d.index.name = "date"
        files["SOXL_1d.csv"] = d.to_csv()
        print(f"  SOXL 일봉: {len(d)}행")
    except Exception as exc:
        print(f"  SOXL 일봉 실패 ({exc})")
    if "SOXL_1m.csv" not in files:
        sys.exit("SOXL 1분봉을 받지 못했습니다. 잠시 뒤 다시 실행해 주세요.")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(name, text)
    print(f"\n완료: {OUT}")
    print("이 zip 파일을 Claude 대화창에 올려 주세요.")


if __name__ == "__main__":
    main()
