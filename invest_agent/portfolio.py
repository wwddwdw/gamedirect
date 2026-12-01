"""모의투자 포트폴리오: 현금·보유종목·거래내역을 관리하고 JSON으로 저장한다."""

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class PortfolioError(Exception):
    """잔고 부족 등 주문을 체결할 수 없는 경우."""


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


@dataclass
class Position:
    qty: int
    avg_cost: float  # 수수료 포함 평균 매입단가


@dataclass
class Portfolio:
    initial_cash: float
    cash: float
    currency: str = "KRW"
    positions: dict[str, Position] = field(default_factory=dict)
    trades: list[dict[str, Any]] = field(default_factory=list)
    journal: list[dict[str, Any]] = field(default_factory=list)
    equity_curve: list[dict[str, Any]] = field(default_factory=list)
    peak_equity: float = 0.0
    day_start_date: str = ""
    day_start_equity: float = 0.0
    realized_pnl: float = 0.0

    # ---------- 생성 / 저장 ----------

    @classmethod
    def new(cls, initial_cash: float, currency: str = "KRW") -> "Portfolio":
        return cls(
            initial_cash=initial_cash,
            cash=initial_cash,
            currency=currency,
            peak_equity=initial_cash,
            day_start_date=_today(),
            day_start_equity=initial_cash,
        )

    @classmethod
    def load(cls, path: Path) -> "Portfolio":
        raw = json.loads(path.read_text(encoding="utf-8"))
        raw["positions"] = {t: Position(**p) for t, p in raw.get("positions", {}).items()}
        return cls(**raw)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)  # 쓰는 도중 중단돼도 기존 파일이 깨지지 않도록 원자적 교체

    # ---------- 평가 ----------

    def market_value(self, prices: dict[str, float]) -> float:
        # 시세를 못 가져온 종목은 매입단가로 평가한다
        return sum(p.qty * prices.get(t, p.avg_cost) for t, p in self.positions.items())

    def equity(self, prices: dict[str, float]) -> float:
        return self.cash + self.market_value(prices)

    def mark(self, prices: dict[str, float]) -> float:
        """현재가로 평가하고 고점·일일 기준점·수익곡선을 갱신한다."""
        eq = self.equity(prices)
        today = _today()
        if self.day_start_date != today:
            self.day_start_date = today
            self.day_start_equity = eq
        self.peak_equity = max(self.peak_equity, eq)
        point = {"date": today, "equity": round(eq, 2)}
        if self.equity_curve and self.equity_curve[-1]["date"] == today:
            self.equity_curve[-1] = point
        else:
            self.equity_curve.append(point)
        return eq

    def snapshot(self, prices: dict[str, float]) -> dict[str, Any]:
        eq = self.equity(prices)
        rows = []
        for t, p in sorted(self.positions.items()):
            price = prices.get(t)
            value = p.qty * (price if price is not None else p.avg_cost)
            rows.append(
                {
                    "ticker": t,
                    "qty": p.qty,
                    "avg_cost": round(p.avg_cost, 2),
                    "price": round(price, 2) if price is not None else None,
                    "value": round(value, 2),
                    "weight_pct": round(value / eq * 100, 2) if eq else 0.0,
                    "unrealized_pnl_pct": round((price / p.avg_cost - 1) * 100, 2) if price else None,
                }
            )
        return {
            "currency": self.currency,
            "cash": round(self.cash, 2),
            "cash_ratio_pct": round(self.cash / eq * 100, 2) if eq else 0.0,
            "equity": round(eq, 2),
            "initial_cash": self.initial_cash,
            "total_return_pct": round((eq / self.initial_cash - 1) * 100, 2),
            "realized_pnl": round(self.realized_pnl, 2),
            "day_return_pct": round((eq / self.day_start_equity - 1) * 100, 2) if self.day_start_equity else 0.0,
            "drawdown_from_peak_pct": round((eq / self.peak_equity - 1) * 100, 2) if self.peak_equity else 0.0,
            "positions": rows,
        }

    # ---------- 체결 ----------

    def buy(self, ticker: str, qty: int, price: float, commission_rate: float, reason: str = "") -> dict[str, Any]:
        if qty <= 0:
            raise PortfolioError("수량은 1 이상이어야 합니다.")
        fee = qty * price * commission_rate
        cost = qty * price + fee
        if cost > self.cash + 1e-6:
            raise PortfolioError(f"현금 부족: 필요 {cost:,.0f}, 보유 {self.cash:,.0f}")
        pos = self.positions.get(ticker)
        if pos:
            total = pos.qty * pos.avg_cost + cost
            pos.qty += qty
            pos.avg_cost = total / pos.qty
        else:
            self.positions[ticker] = Position(qty=qty, avg_cost=cost / qty)
        self.cash -= cost
        return self._log("BUY", ticker, qty, price, fee, 0.0, reason)

    def sell(
        self, ticker: str, qty: int, price: float, commission_rate: float,
        sell_tax_rate: float = 0.0, reason: str = "",
    ) -> dict[str, Any]:
        pos = self.positions.get(ticker)
        if qty <= 0:
            raise PortfolioError("수량은 1 이상이어야 합니다.")
        if not pos or pos.qty < qty:
            held = pos.qty if pos else 0
            raise PortfolioError(f"보유 수량 부족: {ticker} 보유 {held}주, 매도 요청 {qty}주 (공매도 불가)")
        fee = qty * price * (commission_rate + sell_tax_rate)
        proceeds = qty * price - fee
        pnl = proceeds - qty * pos.avg_cost
        pos.qty -= qty
        if pos.qty == 0:
            del self.positions[ticker]
        self.cash += proceeds
        self.realized_pnl += pnl
        return self._log("SELL", ticker, qty, price, fee, pnl, reason)

    def _log(self, side: str, ticker: str, qty: int, price: float, fee: float, pnl: float, reason: str) -> dict[str, Any]:
        trade = {
            "time": _now(),
            "side": side,
            "ticker": ticker,
            "qty": qty,
            "price": round(price, 4),
            "fee": round(fee, 2),
            "realized_pnl": round(pnl, 2),
            "reason": reason,
        }
        self.trades.append(trade)
        return trade

    def add_journal(self, summary: str, outlook: str = "") -> None:
        self.journal.append({"time": _now(), "summary": summary, "outlook": outlook})
