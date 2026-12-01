"""시세·기술지표 조회 모듈 (yfinance 기반).

한국 주식은 '005930.KS'(코스피), '035720.KQ'(코스닥) 형식, 미국 주식은 'AAPL' 형식.
"""

from dataclasses import dataclass
from typing import Any

import pandas as pd


class MarketDataError(Exception):
    """사용자/모델에게 보여줄 수 있는 시세 조회 오류."""


@dataclass
class Quote:
    ticker: str
    price: float
    prev_close: float | None
    change_pct: float | None
    volume: int | None
    currency: str | None
    name: str | None


def _download(ticker: str, period: str, interval: str = "1d") -> pd.DataFrame:
    import yfinance as yf

    try:
        df = yf.Ticker(ticker).history(period=period, interval=interval, auto_adjust=False)
    except Exception as e:  # 네트워크·파싱 오류는 모두 조회 실패로 취급
        raise MarketDataError(f"{ticker} 시세 조회 실패: {e}") from e
    if df is None or df.empty:
        raise MarketDataError(f"{ticker}: 데이터가 없습니다. 티커를 확인하세요 (예: 005930.KS, AAPL).")
    df = df.dropna(subset=["Close"])
    return df


def get_quote(ticker: str) -> Quote:
    df = _download(ticker, period="5d")
    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else None
    price = float(last["Close"])
    prev_close = float(prev["Close"]) if prev is not None else None
    change_pct = (price / prev_close - 1) * 100 if prev_close else None

    name = currency = None
    try:
        import yfinance as yf

        info = yf.Ticker(ticker).fast_info
        currency = getattr(info, "currency", None)
    except Exception:
        pass

    return Quote(
        ticker=ticker,
        price=price,
        prev_close=prev_close,
        change_pct=change_pct,
        volume=int(last["Volume"]) if not pd.isna(last["Volume"]) else None,
        currency=currency,
        name=name,
    )


def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, float("nan"))
    return 100 - 100 / (1 + rs)


def get_history_summary(ticker: str, period: str = "6mo") -> dict[str, Any]:
    """최근 가격 흐름과 기본 기술지표를 요약해 모델에게 넘길 딕셔너리로 반환."""
    df = _download(ticker, period=period)
    close = df["Close"]

    sma20 = close.rolling(20).mean()
    sma60 = close.rolling(60).mean()
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    rsi = _rsi(close)
    returns = close.pct_change().dropna()

    def pct(n: int) -> float | None:
        if len(close) > n:
            return round((close.iloc[-1] / close.iloc[-1 - n] - 1) * 100, 2)
        return None

    def last(s: pd.Series) -> float | None:
        v = s.iloc[-1]
        return None if pd.isna(v) else round(float(v), 4)

    recent = df.tail(10)
    recent_rows = [
        {
            "date": idx.strftime("%Y-%m-%d"),
            "open": round(float(r["Open"]), 2),
            "high": round(float(r["High"]), 2),
            "low": round(float(r["Low"]), 2),
            "close": round(float(r["Close"]), 2),
            "volume": int(r["Volume"]) if not pd.isna(r["Volume"]) else None,
        }
        for idx, r in recent.iterrows()
    ]

    return {
        "ticker": ticker,
        "period": period,
        "bars": len(df),
        "last_close": round(float(close.iloc[-1]), 2),
        "returns_pct": {"1d": pct(1), "5d": pct(5), "20d": pct(20), "60d": pct(60)},
        "high_52w": round(float(df["High"].tail(252).max()), 2),
        "low_52w": round(float(df["Low"].tail(252).min()), 2),
        "sma20": last(sma20),
        "sma60": last(sma60),
        "price_vs_sma20_pct": round((close.iloc[-1] / sma20.iloc[-1] - 1) * 100, 2) if not pd.isna(sma20.iloc[-1]) else None,
        "rsi14": last(rsi),
        "macd": last(macd),
        "macd_signal": last(signal),
        "volatility_20d_annualized_pct": round(float(returns.tail(20).std() * (252 ** 0.5) * 100), 2) if len(returns) >= 20 else None,
        "avg_volume_20d": int(df["Volume"].tail(20).mean()) if not df["Volume"].tail(20).isna().all() else None,
        "recent_ohlcv": recent_rows,
    }


def get_prices(tickers: list[str]) -> dict[str, float]:
    """여러 종목의 현재가를 한 번에 조회. 실패한 종목은 생략."""
    prices: dict[str, float] = {}
    for t in tickers:
        try:
            prices[t] = get_quote(t).price
        except MarketDataError:
            continue
    return prices
