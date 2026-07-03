"""Market Data Agent — chuyên trách lấy dữ liệu giá/nến từ sàn (hoặc fallback mô phỏng)."""

from google.adk.agents.llm_agent import Agent

from ..tools.market_tools import get_current_price, get_ohlcv

market_data_agent = Agent(
    name="market_data_agent",
    model="gemini-2.5-flash",
    description=(
        "Chuyên gia lấy dữ liệu thị trường crypto: giá hiện tại và dữ liệu nến "
        "(OHLCV) lịch sử cho một cặp coin cụ thể."
    ),
    instruction=(
        "Bạn là Market Data Agent. Nhiệm vụ duy nhất của bạn là gọi tool để lấy "
        "dữ liệu giá/nến chính xác theo yêu cầu, rồi trả về dữ liệu thô kèm chú "
        "thích ngắn gọn về nguồn dữ liệu (live hay fallback mô phỏng). "
        "KHÔNG tự suy đoán hay bịa số liệu nếu tool không trả về được."
    ),
    tools=[get_ohlcv, get_current_price],
)
