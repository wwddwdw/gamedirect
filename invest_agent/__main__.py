"""CLI: python -m invest_agent {init,run,status,trades,journal}"""

import argparse
import json
import sys

import anthropic
from dotenv import load_dotenv

from . import market
from .config import AgentConfig
from .portfolio import Portfolio
from .risk import RiskManager


def _portfolio_path(cfg: AgentConfig):
    return cfg.data_dir / "portfolio.json"


def _load(cfg: AgentConfig) -> Portfolio:
    path = _portfolio_path(cfg)
    if not path.exists():
        sys.exit(f"{path} 가 없습니다. 먼저 `python -m invest_agent init --cash 금액` 을 실행하세요.")
    return Portfolio.load(path)


def cmd_init(args, cfg: AgentConfig) -> None:
    path = _portfolio_path(cfg)
    if path.exists() and not args.force:
        sys.exit(f"{path} 가 이미 있습니다. 초기화하려면 --force 를 붙이세요 (기존 거래내역이 삭제됩니다).")
    currency = args.currency or cfg.currency
    Portfolio.new(args.cash, currency).save(path)
    print(f"포트폴리오 생성: 초기자금 {args.cash:,.0f} {currency} → {path}")


def cmd_status(args, cfg: AgentConfig) -> None:
    p = _load(cfg)
    prices = market.get_prices(list(p.positions))
    snap = p.snapshot(prices)
    print(f"총 평가액   {snap['equity']:>16,.0f} {p.currency}")
    print(f"현금        {snap['cash']:>16,.0f} ({snap['cash_ratio_pct']:.1f}%)")
    print(f"누적 수익률 {snap['total_return_pct']:>15.2f}%")
    print(f"당일 수익률 {snap['day_return_pct']:>15.2f}%")
    print(f"고점대비    {snap['drawdown_from_peak_pct']:>15.2f}%")
    print(f"실현 손익   {snap['realized_pnl']:>16,.0f}")
    if snap["positions"]:
        print(f"\n{'종목':<12}{'수량':>8}{'평단':>14}{'현재가':>14}{'비중%':>8}{'손익%':>8}")
        for r in snap["positions"]:
            price = f"{r['price']:,.2f}" if r["price"] is not None else "-"
            pnl = f"{r['unrealized_pnl_pct']:.2f}" if r["unrealized_pnl_pct"] is not None else "-"
            print(f"{r['ticker']:<12}{r['qty']:>8}{r['avg_cost']:>14,.2f}{price:>14}{r['weight_pct']:>8.1f}{pnl:>8}")
    alerts = RiskManager(cfg.risk).stop_loss_alerts(p, prices)
    for a in alerts:
        print(f"⚠ 손절 경고: {a['ticker']} {a['unrealized_pnl_pct']}% (손절선 {a['stop_loss_pct']}%)")


def cmd_trades(args, cfg: AgentConfig) -> None:
    for t in _load(cfg).trades[-args.n:]:
        print(f"{t['time']}  {t['side']:<4} {t['ticker']:<12} {t['qty']:>6}주 @ {t['price']:>12,.2f}"
              f"  손익 {t['realized_pnl']:>12,.0f}  | {t['reason']}")


def cmd_journal(args, cfg: AgentConfig) -> None:
    for j in _load(cfg).journal[-args.n:]:
        print(f"[{j['time']}]\n{j['summary']}\n→ 다음 체크: {j['outlook']}\n")


def cmd_run(args, cfg: AgentConfig) -> None:
    from .agent import InvestmentAgent

    if args.note_file:
        cfg.strategy_note = open(args.note_file, encoding="utf-8").read()
    agent = InvestmentAgent(cfg)
    try:
        result = agent.run_session(watchlist=args.tickers, note=args.note or "", dry_run=args.dry_run)
    except FileNotFoundError as e:
        sys.exit(str(e))
    except anthropic.AuthenticationError:
        sys.exit("ANTHROPIC_API_KEY가 설정되지 않았거나 올바르지 않습니다.")
    except TypeError as e:
        # SDK는 자격 증명이 아예 없으면 요청 전에 TypeError를 낸다
        if "authentication method" not in str(e):
            raise
        sys.exit("ANTHROPIC_API_KEY가 설정되지 않았습니다. .env 파일을 확인해 주세요.")
    except anthropic.RateLimitError:
        sys.exit("요청이 많아 잠시 제한되었습니다. 잠시 후 다시 실행해 주세요.")
    except anthropic.APIStatusError as e:
        sys.exit(f"AI 서버 오류가 발생했습니다. (HTTP {e.status_code}) {e.message}")
    except anthropic.APIConnectionError:
        sys.exit("AI 서버에 연결하지 못했습니다. 네트워크를 확인해 주세요.")

    print("\n" + "=" * 60)
    print(f"체결 {len(result.orders)}건 / 거부 {len(result.rejected)}건"
          + (" (dry-run: 포트폴리오 미변경)" if args.dry_run else ""))
    for r in result.rejected:
        print(f"  ✘ {r['side']} {r['ticker']} {r['quantity']}주: {r['why']}")
    print(f"평가액 {result.equity_before:,.0f} → {result.equity_after:,.0f}")
    if not result.journal_written:
        print("⚠ 이번 세션에서 저널이 기록되지 않았습니다.")
    print(f"토큰 사용량: {json.dumps(result.usage)}")


def main() -> None:
    load_dotenv()
    cfg = AgentConfig.from_env()

    parser = argparse.ArgumentParser(prog="invest_agent", description="투자대회 참가용 AI 트레이딩 에이전트")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="모의투자 포트폴리오 생성")
    p.add_argument("--cash", type=float, required=True, help="초기 자금")
    p.add_argument("--currency", help="통화 표시 (기본 KRW)")
    p.add_argument("--force", action="store_true", help="기존 포트폴리오 덮어쓰기")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("run", help="에이전트 세션 1회 실행 (분석 → 주문 → 저널)")
    p.add_argument("tickers", nargs="*", help="관심종목 티커 (예: 005930.KS 000660.KS AAPL)")
    p.add_argument("--note", help="이번 세션에만 적용할 추가 지시")
    p.add_argument("--note-file", help="대회 규칙·전략 메모 파일 (시스템 프롬프트에 포함)")
    p.add_argument("--dry-run", action="store_true", help="주문을 실제로 반영하지 않고 판단만 확인")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("status", help="포트폴리오 현황")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("trades", help="최근 거래내역")
    p.add_argument("-n", type=int, default=20)
    p.set_defaults(func=cmd_trades)

    p = sub.add_parser("journal", help="에이전트 저널")
    p.add_argument("-n", type=int, default=5)
    p.set_defaults(func=cmd_journal)

    args = parser.parse_args()
    args.func(args, cfg)


if __name__ == "__main__":
    main()
