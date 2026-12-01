"""리스크 관리: 모델의 판단과 무관하게 코드가 주문을 검증한다.

매도(리스크 축소)는 항상 허용하고, 매수(리스크 확대)만 한도 검사를 거친다.
"""

from dataclasses import dataclass

from .config import RiskConfig
from .portfolio import Portfolio


@dataclass
class RiskDecision:
    allowed: bool
    reason: str = ""
    max_qty: int | None = None  # 거부 시 허용 가능한 최대 수량 (모델이 재시도할 수 있도록)


class RiskManager:
    def __init__(self, config: RiskConfig):
        self.config = config

    def check_buy(
        self,
        portfolio: Portfolio,
        ticker: str,
        qty: int,
        price: float,
        prices: dict[str, float],
        orders_this_session: int,
    ) -> RiskDecision:
        c = self.config
        prices = {**prices, ticker: price}
        equity = portfolio.equity(prices)

        if orders_this_session >= c.max_orders_per_session:
            return RiskDecision(False, f"세션당 주문 한도({c.max_orders_per_session}건)를 초과했습니다.")

        if portfolio.day_start_equity:
            day_ret = equity / portfolio.day_start_equity - 1
            if day_ret <= -c.max_daily_loss:
                return RiskDecision(
                    False,
                    f"당일 손실 {day_ret * 100:.2f}%가 한도(-{c.max_daily_loss * 100:.1f}%)를 넘어 신규 매수가 금지됩니다.",
                )

        if portfolio.peak_equity:
            dd = equity / portfolio.peak_equity - 1
            if dd <= -c.max_drawdown:
                return RiskDecision(
                    False,
                    f"고점 대비 낙폭 {dd * 100:.2f}%가 한도(-{c.max_drawdown * 100:.1f}%)를 넘어 신규 매수가 금지됩니다.",
                )

        if ticker not in portfolio.positions and len(portfolio.positions) >= c.max_positions:
            return RiskDecision(False, f"최대 보유 종목 수({c.max_positions}개)에 도달했습니다. 먼저 일부를 정리하세요.")

        unit_cost = price * (1 + c.commission_rate)
        held = portfolio.positions.get(ticker)
        held_value = held.qty * price if held else 0.0

        # 종목 비중 한도와 최소 현금 비율을 동시에 만족하는 최대 수량
        by_weight = int((equity * c.max_position_weight - held_value) // price)
        by_cash = int((portfolio.cash - equity * c.min_cash_ratio) // unit_cost)
        max_qty = max(0, min(by_weight, by_cash))

        if qty > max_qty:
            limits = (
                f"종목당 최대 비중 {c.max_position_weight * 100:.0f}%, "
                f"최소 현금 비율 {c.min_cash_ratio * 100:.0f}%"
            )
            return RiskDecision(
                False,
                f"요청 {qty}주는 리스크 한도({limits})를 넘습니다. 최대 {max_qty}주까지 가능합니다.",
                max_qty=max_qty,
            )
        return RiskDecision(True)

    def stop_loss_alerts(self, portfolio: Portfolio, prices: dict[str, float]) -> list[dict]:
        """손절선을 넘은 보유 종목 목록."""
        alerts = []
        for ticker, pos in portfolio.positions.items():
            price = prices.get(ticker)
            if price is None:
                continue
            pnl = price / pos.avg_cost - 1
            if pnl <= -self.config.stop_loss:
                alerts.append(
                    {
                        "ticker": ticker,
                        "qty": pos.qty,
                        "unrealized_pnl_pct": round(pnl * 100, 2),
                        "stop_loss_pct": -round(self.config.stop_loss * 100, 2),
                    }
                )
        return alerts
