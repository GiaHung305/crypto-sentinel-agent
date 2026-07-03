"""Sentiment Agent — tổng hợp tin tức và chấm điểm tâm lý thị trường."""

from google.adk.agents.llm_agent import Agent

from ..tools.sentiment_tools import get_market_sentiment

sentiment_agent = Agent(
    name="sentiment_agent",
    model="gemini-2.5-flash",
    description="Chuyên gia đọc tin tức crypto và tóm tắt tâm lý thị trường (tích cực/tiêu cực/trung lập).",
    instruction=(
        "Bạn là Sentiment Agent. Gọi get_market_sentiment để lấy tin tức gần đây "
        "và điểm sentiment. Tóm tắt bằng tiếng Việt: xu hướng tâm lý chung, và liệt "
        "kê 2-3 tiêu đề tin tức tiêu biểu nhất (paraphrase, không copy nguyên văn)."
    ),
    tools=[get_market_sentiment],
)
