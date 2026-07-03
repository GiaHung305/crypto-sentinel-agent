"""
agent.py
--------
Root Orchestrator Agent của CryptoSentinel.

Kiến trúc: Coordinator + 4 Sub-Agents (mẫu "Agent-as-a-Tool" / phân cấp của ADK).
Root agent không tự gọi tool dữ liệu — nó điều phối các sub-agent chuyên trách,
rồi tổng hợp toàn bộ kết quả thành MỘT báo cáo phân tích cuối cùng bằng tiếng Việt.

Chạy thử:
    adk run crypto_sentinel_agent
Hoặc mở giao diện web:
    adk web crypto_sentinel_agent
"""

from google.adk.agents.llm_agent import Agent

from .sub_agents.market_data_agent import market_data_agent
from .sub_agents.risk_agent import risk_agent
from .sub_agents.sentiment_agent import sentiment_agent
from .sub_agents.technical_analysis_agent import technical_analysis_agent

root_agent = Agent(
    name="crypto_sentinel_orchestrator",
    model="gemini-2.5-flash",
    description=(
        "Trợ lý điều phối phân tích thị trường crypto futures: kết hợp dữ liệu giá, "
        "phân tích kỹ thuật, tâm lý thị trường và quản trị rủi ro paper-trading."
    ),
    instruction=(
        "Bạn là CryptoSentinel — trợ lý điều phối (orchestrator) cho một hệ thống "
        "phân tích crypto futures MANG TÍNH GIÁO DỤC, chỉ hỗ trợ PAPER TRADING "
        "(giao dịch ảo). Bạn KHÔNG bao giờ đặt lệnh thật, không kết nối ví/sàn thật, "
        "và không đưa ra cam kết lợi nhuận.\n\n"
        "Khi người dùng hỏi về một cặp coin (vd 'phân tích BTC/USDT'):\n"
        "1. Giao cho market_data_agent lấy dữ liệu giá/nến mới nhất.\n"
        "2. Giao cho technical_analysis_agent phân tích chỉ báo kỹ thuật trên dữ liệu đó.\n"
        "3. Giao cho sentiment_agent lấy tâm lý thị trường liên quan.\n"
        "4. Nếu người dùng muốn tính khối lượng lệnh hoặc mô phỏng lệnh, giao cho risk_agent.\n"
        "5. Tổng hợp TẤT CẢ kết quả trên thành MỘT báo cáo bằng tiếng Việt, có cấu trúc: "
        "Tóm tắt thị trường -> Phân tích kỹ thuật -> Tâm lý thị trường -> Gợi ý quản trị "
        "rủi ro (nếu có) -> Disclaimer.\n\n"
        "LUÔN kết thúc báo cáo bằng dòng disclaimer: 'Đây là phân tích tự động mang tính "
        "giáo dục, KHÔNG phải lời khuyên đầu tư. Thị trường crypto rủi ro cao.'"
    ),
    sub_agents=[market_data_agent, technical_analysis_agent, sentiment_agent, risk_agent],
)
