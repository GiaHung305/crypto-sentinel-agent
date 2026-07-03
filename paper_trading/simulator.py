"""
simulator.py
------------
Danh mục paper trading (ảo), lưu trạng thái trong bộ nhớ / file JSON local.
KHÔNG kết nối tới bất kỳ sàn giao dịch thật nào, KHÔNG cần API key giao dịch.

Đây là nơi Report Agent / Risk Agent ghi nhận các lệnh "giả lập" để người dùng
theo dõi hiệu suất chiến lược qua thời gian mà không rủi ro mất tiền thật.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

try:
    # Trường hợp được import như một submodule của package crypto_sentinel_agent
    # (vd khi `adk web`/`adk run` load agent.py -> sub_agents -> ... -> đây)
    from ..tools.risk_tools import assert_paper_trading_only
except ImportError:
    # Trường hợp chạy như module top-level (vd mcp_server.py chạy trực tiếp
    # bằng `python mcp_server.py` từ trong thư mục crypto_sentinel_agent)
    from tools.risk_tools import assert_paper_trading_only

_STATE_FILE = os.path.join(os.path.dirname(__file__), "portfolio_state.json")


@dataclass
class PaperTrade:
    symbol: str
    side: str  # "long" | "short"
    entry_price: float
    size: float
    stop_loss: float
    take_profit: float
    opened_at: str
    status: str = "open"  # "open" | "closed"
    closed_price: float | None = None
    pnl_usdt: float | None = None


@dataclass
class PortfolioState:
    balance_usdt: float
    trades: list[PaperTrade] = field(default_factory=list)


def _load_state() -> PortfolioState:
    if os.path.exists(_STATE_FILE):
        with open(_STATE_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        trades = [PaperTrade(**t) for t in raw.get("trades", [])]
        return PortfolioState(balance_usdt=raw.get("balance_usdt", 10_000.0), trades=trades)
    initial_balance = float(os.getenv("PAPER_TRADING_INITIAL_BALANCE", "10000"))
    return PortfolioState(balance_usdt=initial_balance)


def _save_state(state: PortfolioState) -> None:
    with open(_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {"balance_usdt": state.balance_usdt, "trades": [asdict(t) for t in state.trades]},
            f,
            indent=2,
            ensure_ascii=False,
        )


def open_paper_trade(
    symbol: str, side: str, entry_price: float, size: float, stop_loss: float, take_profit: float
) -> dict[str, Any]:
    """Mở một lệnh PAPER (ảo). Không gửi bất kỳ request nào tới sàn thật.

    Args:
        symbol: cặp coin, vd "BTC/USDT".
        side: "long" hoặc "short".
        entry_price: giá vào lệnh giả định.
        size: khối lượng (units), nên lấy từ calculate_position_size().
        stop_loss: giá cắt lỗ.
        take_profit: giá chốt lời.
    """
    assert_paper_trading_only()  # guardrail bảo mật bắt buộc

    if side not in ("long", "short"):
        return {"status": "error", "message": "side phải là 'long' hoặc 'short'."}

    state = _load_state()
    trade = PaperTrade(
        symbol=symbol,
        side=side,
        entry_price=entry_price,
        size=size,
        stop_loss=stop_loss,
        take_profit=take_profit,
        opened_at=datetime.now(timezone.utc).isoformat(),
    )
    state.trades.append(trade)
    _save_state(state)

    return {
        "status": "success",
        "mode": "PAPER_TRADING_ONLY",
        "message": f"Đã mở lệnh PAPER {side.upper()} {symbol} @ {entry_price} (size={size}).",
        "trade": asdict(trade),
        "portfolio_balance_usdt": state.balance_usdt,
    }


def get_portfolio_summary() -> dict[str, Any]:
    """Trả về tổng quan danh mục paper trading hiện tại (số dư, lệnh mở/đóng)."""
    state = _load_state()
    open_trades = [t for t in state.trades if t.status == "open"]
    closed_trades = [t for t in state.trades if t.status == "closed"]
    realized_pnl = sum(t.pnl_usdt or 0 for t in closed_trades)

    return {
        "status": "success",
        "mode": "PAPER_TRADING_ONLY",
        "balance_usdt": state.balance_usdt,
        "open_trades_count": len(open_trades),
        "closed_trades_count": len(closed_trades),
        "realized_pnl_usdt": round(realized_pnl, 2),
        "open_trades": [asdict(t) for t in open_trades],
    }
