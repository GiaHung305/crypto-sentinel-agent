"""
risk_tools.py
-------------
Tool cho Risk Guardrail Agent.

ĐÂY LÀ TÍNH NĂNG BẢO MẬT CỐT LÕI của dự án (tiêu chí "Tính năng bảo mật"):
- Toàn bộ hệ thống chỉ được phép PAPER TRADING (giao dịch ảo, không tiền thật).
- Hàm assert_paper_trading_only() được gọi ở MỌI nơi trước khi mô phỏng đặt lệnh.
  Nếu biến môi trường PAPER_TRADING_ONLY bị đổi thành False, hoặc có bất kỳ
  tham số nào cố tình yêu cầu "real_order=True", hệ thống sẽ raise lỗi và
  từ chối thực thi — không có đường vòng nào để đặt lệnh thật qua agent này.
"""

from __future__ import annotations

import os
from typing import Any


class RealTradingBlockedError(RuntimeError):
    """Raised khi có nỗ lực đặt lệnh giao dịch thật qua hệ thống này."""


def assert_paper_trading_only(real_order: bool = False) -> None:
    """Guardrail bắt buộc: chặn cứng mọi đường dẫn tới giao dịch tiền thật.

    Gọi hàm này ở đầu MỌI tool có khả năng "đặt lệnh". Nếu bị vi phạm,
    raise exception thay vì âm thầm bỏ qua, để lỗi luôn hiện rõ trong log.
    """
    paper_only = os.getenv("PAPER_TRADING_ONLY", "True").strip().lower() != "false"
    if real_order or not paper_only:
        raise RealTradingBlockedError(
            "Bị chặn: hệ thống CryptoSentinel chỉ hỗ trợ paper trading (mô phỏng). "
            "Không được cấu hình hoặc gọi để đặt lệnh giao dịch thật."
        )


def calculate_position_size(
    account_balance: float,
    entry_price: float,
    stop_loss_price: float,
    risk_pct_per_trade: float = 1.0,
) -> dict[str, Any]:
    """Tính khối lượng lệnh (paper) theo nguyên tắc quản trị rủi ro cố định %/lệnh.

    Args:
        account_balance: số dư tài khoản ảo hiện tại (USDT).
        entry_price: giá dự kiến vào lệnh.
        stop_loss_price: giá cắt lỗ dự kiến.
        risk_pct_per_trade: % vốn tối đa chấp nhận mất cho MỖI lệnh (mặc định 1%).
            Đây là con số giáo dục/tham khảo, không phải khuyến nghị đầu tư.

    Returns:
        dict gồm risk_amount, price_risk_per_unit, suggested_position_size,
        và cảnh báo nếu tham số đầu vào không hợp lệ.
    """
    assert_paper_trading_only()  # guardrail luôn chạy trước, kể cả với tool chỉ tính toán

    if entry_price <= 0 or stop_loss_price <= 0:
        return {"status": "error", "message": "Giá vào lệnh và giá cắt lỗ phải > 0."}
    if entry_price == stop_loss_price:
        return {"status": "error", "message": "Giá cắt lỗ không được trùng giá vào lệnh."}

    risk_amount = account_balance * (risk_pct_per_trade / 100)
    price_risk_per_unit = abs(entry_price - stop_loss_price)
    position_size = risk_amount / price_risk_per_unit

    return {
        "status": "success",
        "mode": "PAPER_TRADING_ONLY",
        "account_balance": account_balance,
        "risk_pct_per_trade": risk_pct_per_trade,
        "risk_amount_usdt": round(risk_amount, 2),
        "price_risk_per_unit": round(price_risk_per_unit, 4),
        "suggested_position_size_units": round(position_size, 6),
        "disclaimer": (
            "Đây là công cụ giáo dục để tập quản trị rủi ro, KHÔNG phải lời khuyên "
            "đầu tư. Thị trường crypto biến động mạnh và có thể mất toàn bộ vốn."
        ),
    }
