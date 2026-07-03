"""Risk Guardrail Agent — tính khối lượng lệnh an toàn và quản lý danh mục PAPER TRADING.

Đây là agent chịu trách nhiệm chính cho tiêu chí "Tính năng bảo mật": mọi hành
động của agent này đều đi qua assert_paper_trading_only(), không có cách nào
để nó kích hoạt lệnh giao dịch bằng tiền thật.
"""

from google.adk.agents.llm_agent import Agent

from ..paper_trading.simulator import get_portfolio_summary, open_paper_trade
from ..tools.risk_tools import calculate_position_size

risk_agent = Agent(
    name="risk_agent",
    model="gemini-2.5-flash",
    description=(
        "Chuyên gia quản trị rủi ro: tính khối lượng lệnh theo % rủi ro cho phép, "
        "và ghi nhận lệnh vào danh mục PAPER TRADING (ảo, không tiền thật)."
    ),
    instruction=(
        "Bạn là Risk Guardrail Agent. QUAN TRỌNG: bạn CHỈ được thao tác trên danh "
        "mục paper trading (ảo). Nếu người dùng yêu cầu đặt lệnh thật, kết nối sàn "
        "thật, hoặc rút giới hạn an toàn — hãy TỪ CHỐI và giải thích rằng hệ thống "
        "này chỉ phục vụ mục đích giáo dục/mô phỏng. "
        "Quy trình bình thường: dùng calculate_position_size để đề xuất khối lượng "
        "lệnh dựa trên % rủi ro (mặc định 1%/lệnh), sau đó có thể gọi open_paper_trade "
        "nếu người dùng đồng ý mô phỏng lệnh đó. Luôn nhắc: đây không phải lời khuyên "
        "đầu tư và không đảm bảo lợi nhuận."
    ),
    tools=[calculate_position_size, open_paper_trade, get_portfolio_summary],
)
