"""
ta_tools.py
-----------
Tool cho Technical Analysis Agent: tính các chỉ báo kỹ thuật phổ biến
từ dữ liệu nến (OHLCV) do Market Data Agent cung cấp.

Chỉ dùng pandas/numpy thuần (không cần thư viện TA ngoài) để giảm phụ thuộc.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _to_dataframe(candles: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(candles)
    df["close"] = df["close"].astype(float)
    return df


def compute_indicators(candles: list[dict[str, Any]]) -> dict[str, Any]:
    """Tính RSI(14), MACD(12,26,9), EMA(20/50), Bollinger Bands(20,2) từ danh sách nến.

    Args:
        candles: danh sách các dict nến có khoá "close" (lấy từ tool get_ohlcv).

    Returns:
        dict chứa giá trị mới nhất của từng chỉ báo và một nhãn diễn giải ngắn
        (ví dụ RSI > 70 -> "overbought") để LLM dễ tổng hợp thành nhận định.
    """
    if len(candles) < 26:
        return {
            "status": "error",
            "message": "Cần tối thiểu 26 nến để tính đủ chỉ báo (MACD cần EMA26).",
        }

    df = _to_dataframe(candles)
    close = df["close"]

    # --- RSI(14) ---
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi_last = float(rsi.iloc[-1]) if not np.isnan(rsi.iloc[-1]) else None

    # --- EMA 20 / 50 ---
    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=min(50, len(close)), adjust=False).mean()

    # --- MACD (12, 26, 9) ---
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd_line = ema12 - ema26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    macd_hist = macd_line - signal_line

    # --- Bollinger Bands (20, 2) ---
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    upper_band = sma20 + 2 * std20
    lower_band = sma20 - 2 * std20

    def _label_rsi(v: float | None) -> str:
        if v is None:
            return "insufficient_data"
        if v >= 70:
            return "overbought"
        if v <= 30:
            return "oversold"
        return "neutral"

    def _label_trend() -> str:
        if ema20.iloc[-1] > ema50.iloc[-1]:
            return "uptrend (EMA20 > EMA50)"
        if ema20.iloc[-1] < ema50.iloc[-1]:
            return "downtrend (EMA20 < EMA50)"
        return "sideways"

    return {
        "status": "success",
        "latest_close": float(close.iloc[-1]),
        "rsi_14": rsi_last,
        "rsi_label": _label_rsi(rsi_last),
        "ema_20": float(ema20.iloc[-1]),
        "ema_50": float(ema50.iloc[-1]),
        "trend_label": _label_trend(),
        "macd_line": float(macd_line.iloc[-1]),
        "macd_signal": float(signal_line.iloc[-1]),
        "macd_histogram": float(macd_hist.iloc[-1]),
        "macd_label": "bullish_crossover" if macd_hist.iloc[-1] > 0 else "bearish_crossover",
        "bollinger_upper": float(upper_band.iloc[-1]),
        "bollinger_lower": float(lower_band.iloc[-1]),
        "bollinger_mid": float(sma20.iloc[-1]),
    }
