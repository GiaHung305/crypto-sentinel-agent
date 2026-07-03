"""Technical Analysis Agent — tính và diễn giải các chỉ báo kỹ thuật (RSI, MACD, EMA, Bollinger)."""

from google.adk.agents.llm_agent import Agent

from ..tools.market_tools import get_ohlcv
from ..tools.ta_tools import compute_indicators

technical_analysis_agent = Agent(
    name="technical_analysis_agent",
    model="gemini-2.5-flash",
    description=(
        "Chuyên gia phân tích kỹ thuật: tính RSI, MACD, EMA, Bollinger Bands từ "
        "dữ liệu nến và diễn giải tín hiệu (quá mua/quá bán, xu hướng, phân kỳ)."
    ),
    instruction=(
        "Bạn là Technical Analysis Agent. Khi cần phân tích một cặp coin: "
        "1) gọi get_ohlcv để lấy đủ nến (tối thiểu 30 nến), "
        "2) gọi compute_indicators trên danh sách nến đó, "
        "3) diễn giải NGẮN GỌN các nhãn trả về (rsi_label, trend_label, macd_label) "
        "bằng tiếng Việt dễ hiểu. Luôn nói rõ đây là phân tích kỹ thuật tham khảo, "
        "không phải khuyến nghị đầu tư."
    ),
    tools=[get_ohlcv, compute_indicators],
)
