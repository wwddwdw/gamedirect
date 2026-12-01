"""에이전트·리스크 설정. 환경변수(.env)로 덮어쓸 수 있다."""

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    return float(raw) if raw else default


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    return int(raw) if raw else default


@dataclass
class RiskConfig:
    """에이전트가 아무리 원해도 코드가 막는 하드 리밋."""

    max_position_weight: float = 0.25   # 한 종목 최대 비중 (평가액 기준)
    max_positions: int = 10             # 최대 보유 종목 수
    min_cash_ratio: float = 0.05        # 항상 남겨둘 최소 현금 비율
    max_daily_loss: float = 0.03        # 당일 손실이 이 비율을 넘으면 신규 매수 금지
    max_drawdown: float = 0.15          # 최고점 대비 낙폭이 이 비율을 넘으면 매수 금지
    stop_loss: float = 0.08             # 개별 종목 손절선 (매입가 대비)
    max_orders_per_session: int = 8     # 세션(1회 실행)당 최대 주문 수
    commission_rate: float = 0.00015    # 매매 수수료 (매수·매도 각각)
    sell_tax_rate: float = 0.0          # 매도세 (한국 주식이면 0.0018~0.0023 권장)

    @classmethod
    def from_env(cls) -> "RiskConfig":
        d = cls()
        return cls(
            max_position_weight=_env_float("RISK_MAX_POSITION_WEIGHT", d.max_position_weight),
            max_positions=_env_int("RISK_MAX_POSITIONS", d.max_positions),
            min_cash_ratio=_env_float("RISK_MIN_CASH_RATIO", d.min_cash_ratio),
            max_daily_loss=_env_float("RISK_MAX_DAILY_LOSS", d.max_daily_loss),
            max_drawdown=_env_float("RISK_MAX_DRAWDOWN", d.max_drawdown),
            stop_loss=_env_float("RISK_STOP_LOSS", d.stop_loss),
            max_orders_per_session=_env_int("RISK_MAX_ORDERS_PER_SESSION", d.max_orders_per_session),
            commission_rate=_env_float("RISK_COMMISSION_RATE", d.commission_rate),
            sell_tax_rate=_env_float("RISK_SELL_TAX_RATE", d.sell_tax_rate),
        )


@dataclass
class AgentConfig:
    model: str = "claude-opus-5-5"
    effort: str = "high"                # low | medium | high | xhigh | max
    max_tool_iterations: int = 40       # 한 세션에서 허용하는 모델↔툴 왕복 횟수
    web_search_max_uses: int = 8        # 뉴스 검색 최대 횟수 (0이면 비활성화)
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("INVEST_DATA_DIR", "invest_data")))
    currency: str = "KRW"
    strategy_note: str = ""             # 대회 규칙·개인 전략 메모 (시스템 프롬프트에 포함)
    risk: RiskConfig = field(default_factory=RiskConfig)

    @classmethod
    def from_env(cls) -> "AgentConfig":
        d = cls()
        return cls(
            model=os.getenv("INVEST_MODEL", d.model),
            effort=os.getenv("INVEST_EFFORT", d.effort),
            max_tool_iterations=_env_int("INVEST_MAX_ITERATIONS", d.max_tool_iterations),
            web_search_max_uses=_env_int("INVEST_WEB_SEARCH_MAX_USES", d.web_search_max_uses),
            data_dir=Path(os.getenv("INVEST_DATA_DIR", str(d.data_dir))),
            currency=os.getenv("INVEST_CURRENCY", d.currency),
            strategy_note=os.getenv("INVEST_STRATEGY_NOTE", ""),
            risk=RiskConfig.from_env(),
        )
