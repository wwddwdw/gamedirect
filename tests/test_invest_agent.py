"""네트워크·API 키 없이 도는 단위 테스트 (시세와 Claude 클라이언트는 가짜로 대체)."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from invest_agent import market
from invest_agent.agent import InvestmentAgent, SessionResult
from invest_agent.config import AgentConfig, RiskConfig
from invest_agent.portfolio import Portfolio, PortfolioError
from invest_agent.risk import RiskManager

PRICES = {"AAA": 100.0, "BBB": 50.0}


def fake_quote(ticker):
    if ticker not in PRICES:
        raise market.MarketDataError(f"{ticker}: 데이터가 없습니다.")
    return market.Quote(ticker, PRICES[ticker], None, None, None, None, None)


def fake_prices(tickers):
    return {t: PRICES[t] for t in tickers if t in PRICES}


class PortfolioTest(unittest.TestCase):
    def test_buy_sell_and_pnl(self):
        p = Portfolio.new(10_000)
        p.buy("AAA", 10, 100.0, commission_rate=0.001)
        self.assertAlmostEqual(p.cash, 10_000 - 1001)
        self.assertAlmostEqual(p.positions["AAA"].avg_cost, 100.1)
        p.sell("AAA", 10, 110.0, commission_rate=0.001, sell_tax_rate=0.002)
        self.assertNotIn("AAA", p.positions)
        self.assertAlmostEqual(p.realized_pnl, 1100 - 3.3 - 1001)
        self.assertAlmostEqual(p.cash, 10_000 + p.realized_pnl)

    def test_rejects_overdraft_and_short(self):
        p = Portfolio.new(1_000)
        with self.assertRaises(PortfolioError):
            p.buy("AAA", 11, 100.0, 0.0)
        with self.assertRaises(PortfolioError):
            p.sell("AAA", 1, 100.0, 0.0)

    def test_save_load_roundtrip(self):
        p = Portfolio.new(10_000)
        p.buy("AAA", 5, 100.0, 0.0, "테스트")
        p.add_journal("요약", "전망")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sub" / "portfolio.json"
            p.save(path)
            q = Portfolio.load(path)
        self.assertEqual(q.positions["AAA"].qty, 5)
        self.assertEqual(q.trades[0]["reason"], "테스트")
        self.assertEqual(q.journal[0]["summary"], "요약")


class RiskTest(unittest.TestCase):
    def setUp(self):
        self.risk = RiskManager(RiskConfig(max_position_weight=0.25, min_cash_ratio=0.05, commission_rate=0.0))
        self.p = Portfolio.new(10_000)

    def test_position_weight_limit(self):
        d = self.risk.check_buy(self.p, "AAA", 30, 100.0, {}, 0)
        self.assertFalse(d.allowed)
        self.assertEqual(d.max_qty, 25)
        self.assertTrue(self.risk.check_buy(self.p, "AAA", 25, 100.0, {}, 0).allowed)

    def test_min_cash_limit(self):
        risk = RiskManager(RiskConfig(max_position_weight=1.0, min_cash_ratio=0.05, commission_rate=0.0))
        d = risk.check_buy(self.p, "AAA", 100, 100.0, {}, 0)
        self.assertFalse(d.allowed)
        self.assertEqual(d.max_qty, 95)

    def test_daily_loss_blocks_buys(self):
        self.p.buy("AAA", 25, 100.0, 0.0)
        d = self.risk.check_buy(self.p, "BBB", 1, 50.0, {"AAA": 80.0}, 0)  # 평가액 -5%
        self.assertFalse(d.allowed)
        self.assertIn("당일 손실", d.reason)

    def test_order_count_and_max_positions(self):
        risk = RiskManager(RiskConfig(max_positions=1, max_orders_per_session=2, commission_rate=0.0))
        self.assertFalse(risk.check_buy(self.p, "AAA", 1, 100.0, {}, 2).allowed)
        self.p.buy("AAA", 1, 100.0, 0.0)
        self.assertFalse(risk.check_buy(self.p, "BBB", 1, 50.0, {"AAA": 100.0}, 0).allowed)

    def test_stop_loss_alert(self):
        self.p.buy("AAA", 10, 100.0, 0.0)
        self.assertEqual(self.risk.stop_loss_alerts(self.p, {"AAA": 95.0}), [])
        alerts = self.risk.stop_loss_alerts(self.p, {"AAA": 90.0})
        self.assertEqual(alerts[0]["ticker"], "AAA")


@mock.patch.object(market, "get_prices", fake_prices)
@mock.patch.object(market, "get_quote", fake_quote)
class AgentToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = AgentConfig(data_dir=Path(self.tmp.name), risk=RiskConfig(commission_rate=0.0))
        Portfolio.new(10_000).save(self.cfg.data_dir / "portfolio.json")
        self.client = mock.MagicMock()
        self.agent = InvestmentAgent(self.cfg, client=self.client, log=lambda s: None)

    def _tools(self, dry_run=False):
        portfolio = self.agent.load_portfolio()
        result = SessionResult(report="")
        tools = {getattr(t, "name", None) or t["name"]: t for t in self.agent._build_tools(portfolio, result, dry_run)}
        return portfolio, result, tools

    def test_order_fills_at_live_price_and_persists(self):
        portfolio, result, tools = self._tools()
        out = json.loads(tools["place_order"].call({"ticker": "aaa", "side": "buy", "quantity": 10, "reason": "r"}))
        self.assertEqual(out["status"], "filled")
        self.assertEqual(out["trade"]["price"], 100.0)
        saved = self.agent.load_portfolio()
        self.assertEqual(saved.positions["AAA"].qty, 10)

    def test_risk_rejection_returns_max_quantity(self):
        _, result, tools = self._tools()
        out = json.loads(tools["place_order"].call({"ticker": "AAA", "side": "buy", "quantity": 99, "reason": "r"}))
        self.assertEqual(out["status"], "rejected")
        self.assertEqual(out["max_quantity"], 25)
        self.assertEqual(len(result.rejected), 1)
        self.assertEqual(self.agent.load_portfolio().positions, {})

    def test_unknown_ticker_and_short_sell_rejected(self):
        _, result, tools = self._tools()
        self.assertIn("주문 거부", tools["place_order"].call({"ticker": "ZZZ", "side": "buy", "quantity": 1, "reason": "r"}))
        out = json.loads(tools["place_order"].call({"ticker": "AAA", "side": "sell", "quantity": 1, "reason": "r"}))
        self.assertEqual(out["status"], "rejected")

    def test_dry_run_does_not_touch_portfolio(self):
        _, result, tools = self._tools(dry_run=True)
        tools["place_order"].call({"ticker": "AAA", "side": "buy", "quantity": 5, "reason": "r"})
        tools["write_journal"].call({"summary": "s", "outlook": "o"})
        saved = self.agent.load_portfolio()
        self.assertEqual(saved.positions, {})
        self.assertEqual(saved.journal, [])
        self.assertEqual(len(result.orders), 1)

    def test_run_session_wires_request_and_saves(self):
        text = SimpleNamespace(type="text", text="최종 보고")
        usage = SimpleNamespace(input_tokens=10, output_tokens=5, cache_read_input_tokens=0, cache_creation_input_tokens=0)
        self.client.beta.messages.tool_runner.return_value = iter(
            [SimpleNamespace(content=[text], stop_reason="end_turn", usage=usage)]
        )
        result = self.agent.run_session(watchlist=["aaa"], note="테스트")
        self.assertEqual(result.report, "최종 보고")
        self.assertEqual(result.usage["input_tokens"], 10)
        kwargs = self.client.beta.messages.tool_runner.call_args.kwargs
        self.assertEqual(kwargs["model"], "claude-opus-5-5")
        self.assertIn("AAA", kwargs["messages"][0]["content"])
        self.assertIn("web_search", [getattr(t, "name", None) or t["name"] for t in kwargs["tools"]])
        self.assertEqual(len(self.agent.load_portfolio().equity_curve), 1)


if __name__ == "__main__":
    unittest.main()
