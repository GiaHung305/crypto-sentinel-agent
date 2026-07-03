FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Mặc định chạy ADK web UI để có thể demo qua trình duyệt sau khi deploy
# (vd lên Google Cloud Run, Azure App Service, v.v.)
EXPOSE 8000
ENV PAPER_TRADING_ONLY=True

CMD ["adk", "web", "--host", "0.0.0.0", "--port", "8000", "."]
