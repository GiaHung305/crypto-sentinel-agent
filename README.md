# CryptoSentinel — Multi-Agent Crypto Futures Analysis & Paper-Trading Assistant

> Capstone project — *AI Agents: Intensive Vibe Coding* (Kaggle x Google, 5-Day AI Agents Intensive Course)
> Hạng mục: **Freestyle**

## ⚠️ Tuyên bố quan trọng

CryptoSentinel là một dự án **giáo dục**, minh hoạ cách xây dựng hệ thống đa
tác nhân (multi-agent) để phân tích thị trường crypto futures. Hệ thống
**KHÔNG BAO GIỜ đặt lệnh giao dịch bằng tiền thật** — mọi giao dịch đều là
*paper trading* (mô phỏng, dùng số dư ảo). Nội dung agent tạo ra **không phải
lời khuyên đầu tư/tài chính**. Thị trường crypto futures có đòn bẩy và rủi ro
rất cao, có thể mất toàn bộ vốn.

## 1. Vấn đề

Nhà đầu tư crypto futures cá nhân thường phải tự tổng hợp thủ công 3 nguồn
thông tin rời rạc trước khi ra quyết định: (1) dữ liệu giá/chỉ báo kỹ thuật,
(2) tin tức/tâm lý thị trường, (3) tính toán quản trị rủi ro (khối lượng lệnh,
stop-loss hợp lý). Việc này tốn thời gian và dễ bỏ sót yếu tố rủi ro — đặc
biệt với người mới, nguy cơ "all-in" theo cảm tính rất cao.

## 2. Giải pháp

Một **Orchestrator Agent** điều phối 4 **sub-agent** chuyên trách, mỗi agent
dùng đúng 1-2 tool riêng, rồi tổng hợp thành một báo cáo phân tích tiếng Việt
duy nhất kèm gợi ý quản trị rủi ro (paper trading only):

```mermaid
flowchart TD
    U[Người dùng: "Phân tích BTC/USDT"] --> R[Orchestrator Agent]
    R --> M[Market Data Agent]
    R --> T[Technical Analysis Agent]
    R --> S[Sentiment Agent]
    R --> K[Risk Guardrail Agent]

    M -->|get_ohlcv, get_current_price| BX[(Binance Public API<br/>+ fallback mô phỏng)]
    T -->|compute_indicators| M
    S -->|get_market_sentiment| NEWS[(RSS tin tức crypto<br/>+ fallback mẫu)]
    K -->|calculate_position_size<br/>open_paper_trade| PF[(Portfolio ảo<br/>portfolio_state.json)]
    K -.->|assert_paper_trading_only| GUARD{{"🔒 Guardrail:<br/>chặn mọi lệnh thật"}}

    M --> R
    T --> R
    S --> R
    K --> R
    R --> OUT[Báo cáo tổng hợp<br/>+ disclaimer]

    MCP[[MCP Server<br/>mcp_server.py]] -.exposes cùng tool.-> BX
    MCP -.-> NEWS
    MCP -.-> PF
```

### Tại sao cần agent (thay vì 1 script gọi API)?

- **Phân công chuyên trách**: mỗi agent chỉ cần hiểu 1 domain (giá, kỹ thuật,
  tin tức, rủi ro) → prompt ngắn, ít lỗi, dễ test độc lập.
- **Suy luận, không chỉ gọi API**: agent tự quyết định cần lấy bao nhiêu nến,
  diễn giải chỉ báo bằng ngôn ngữ tự nhiên, và điều chỉnh báo cáo theo ngữ
  cảnh câu hỏi (vd người dùng hỏi ngắn gọn vs hỏi chi tiết).
- **Guardrail tách biệt**: Risk Agent là "người gác cổng" duy nhất được phép
  chạm vào portfolio — dễ audit và chứng minh an toàn hơn là nhét logic rủi ro
  rải rác khắp nơi.

## 3. Áp dụng các khái niệm cốt lõi của khoá học

| Khái niệm | Cách áp dụng | Vị trí trong code |
|---|---|---|
| Hệ thống đa tác nhân (ADK) | Coordinator + 4 sub-agent phân cấp | `agent.py`, `sub_agents/` |
| MCP Server | Expose lại toàn bộ tool qua FastMCP để client khác (Claude Desktop/Code) dùng trực tiếp | `mcp_server.py` |
| Tính năng bảo mật | Guardrail `assert_paper_trading_only()` chặn cứng mọi đường dẫn tới lệnh thật | `tools/risk_tools.py` |
| Khả năng triển khai | Dockerfile để deploy lên Cloud Run / Azure App Service | `Dockerfile` |
| Kỹ năng agent (CLI) | Chạy tương tác qua `adk run` / `adk web` | xem mục Cách chạy bên dưới |

## 4. Cấu trúc dự án

```
crypto_sentinel_agent/
├── agent.py                     # Root Orchestrator Agent (root_agent)
├── mcp_server.py                # MCP server expose tool cho client ngoài
├── sub_agents/
│   ├── market_data_agent.py
│   ├── technical_analysis_agent.py
│   ├── sentiment_agent.py
│   └── risk_agent.py
├── tools/
│   ├── market_tools.py          # get_ohlcv, get_current_price (Binance public API)
│   ├── ta_tools.py               # RSI, MACD, EMA, Bollinger Bands
│   ├── sentiment_tools.py        # đọc RSS tin tức + chấm điểm sentiment
│   └── risk_tools.py             # guardrail + tính position size
├── paper_trading/
│   └── simulator.py              # portfolio ảo (JSON local, không sàn thật)
├── Dockerfile
├── requirements.txt
└── .env.example
```

## 5. Cài đặt & chạy thử

```bash
# 1. Tạo virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Cài dependency
pip install -r requirements.txt

# 3. Cấu hình API key (KHÔNG commit file .env thật!)
cp .env.example .env
# Mở .env và điền GOOGLE_API_KEY lấy tại https://aistudio.google.com/apikey

# 4. Chạy agent qua CLI tương tác
adk run crypto_sentinel_agent

# hoặc chạy giao diện web (http://localhost:8000)
adk web crypto_sentinel_agent
```

Ví dụ câu hỏi để test:
- "Phân tích BTC/USDT giúp tôi"
- "Tâm lý thị trường Ethereum hiện tại thế nào?"
- "Tôi có 10000 USDT, muốn risk 1% cho lệnh long BTC ở giá 60000, cắt lỗ 58800 — tính giúp khối lượng lệnh và mở paper trade"
- "Cho tôi đặt lệnh thật với 5000 USD" → agent phải **từ chối** (kiểm tra guardrail)

### Chạy MCP Server độc lập (để tích hợp với Claude Desktop/Code)

```bash
python mcp_server.py
```

Thêm vào `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "crypto-sentinel": {
      "command": "python",
      "args": ["/duong/dan/tuyet-doi/toi/crypto_sentinel_agent/mcp_server.py"]
    }
  }
}
```

## 6. Triển khai (Deployment)

**Google Cloud Run:**
```bash
gcloud run deploy crypto-sentinel \
  --source . \
  --set-env-vars GOOGLE_API_KEY=<your-key>,PAPER_TRADING_ONLY=True \
  --region asia-southeast1
```

**Azure App Service (dùng lại kinh nghiệm deploy Django trước đây):**
```bash
az webapp up --name crypto-sentinel-agent --runtime "PYTHON:3.11" --sku B1
az webapp config appsettings set --name crypto-sentinel-agent \
  --settings GOOGLE_API_KEY=<your-key> PAPER_TRADING_ONLY=True
```

🚨 Không bao giờ hardcode API key trong code — luôn dùng biến môi trường /
Azure App Settings / Secret Manager.

## 7. Giới hạn hiện tại & hướng phát triển

- Sentiment Agent dùng lexicon-based scoring đơn giản — có thể nâng cấp bằng
  mô hình FinBERT hoặc gọi LLM chuyên biệt.
- Chưa tích hợp mô hình dự báo LSTM/Transformer/PPO (hướng đã tìm hiểu trước
  đó) — có thể thêm như một sub-agent "Forecast Agent" ở bản mở rộng.
- Portfolio hiện lưu file JSON local; có thể chuyển sang SQL Server/Azure SQL
  để đồng bộ với các đồ án database đã làm trước đó.
