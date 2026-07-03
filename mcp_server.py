"""
mcp_server.py
-------------
Expose các tool cốt lõi của CryptoSentinel qua một MCP Server (Model Context
Protocol), để bất kỳ MCP client nào (Claude Desktop, Claude Code, các agent
framework khác...) cũng có thể gọi trực tiếp mà không cần chạy qua ADK.

Chạy server (stdio transport, dùng để add vào Claude Desktop / Claude Code):
    python mcp_server.py

Cấu hình mẫu cho Claude Desktop (claude_desktop_config.json):
{
  "mcpServers": {
    "crypto-sentinel": {
      "command": "python",
      "args": ["/duong/dan/toi/crypto_sentinel_agent/mcp_server.py"]
    }
  }
}
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from paper_trading.simulator import get_portfolio_summary, open_paper_trade
from tools.market_tools import get_current_price, get_ohlcv
from tools.risk_tools import calculate_position_size
from tools.sentiment_tools import get_market_sentiment
from tools.ta_tools import compute_indicators

mcp = FastMCP("crypto-sentinel")

# Đăng ký lại từng hàm tool đã viết trong tools/ và paper_trading/ thành MCP tool.
# Giữ nguyên docstring gốc vì MCP dùng docstring để mô tả tool cho LLM client.
mcp.tool()(get_ohlcv)
mcp.tool()(get_current_price)
mcp.tool()(compute_indicators)
mcp.tool()(get_market_sentiment)
mcp.tool()(calculate_position_size)
mcp.tool()(open_paper_trade)
mcp.tool()(get_portfolio_summary)


if __name__ == "__main__":
    # stdio transport: phù hợp để add trực tiếp vào Claude Desktop / Claude Code
    mcp.run(transport="stdio")
