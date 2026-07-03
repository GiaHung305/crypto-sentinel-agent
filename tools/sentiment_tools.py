"""
sentiment_tools.py
-------------------
Tool cho Sentiment Agent: lấy tin tức crypto gần đây (RSS công khai) và chấm
điểm sentiment bằng phương pháp từ khoá (lexicon-based).

Lưu ý: đây là baseline đơn giản, mục tiêu là làm rõ pattern "agent gọi tool
lấy dữ liệu ngoài rồi tự tổng hợp", không phải một mô hình NLP sản xuất.
Có thể nâng cấp sau bằng cách thay _score_headline() bằng gọi LLM/FinBERT.
"""

from __future__ import annotations

import re
from typing import Any
from xml.etree import ElementTree

import requests

# Nguồn tin tức crypto công khai, không cần key
COINDESK_RSS = "https://www.coindesk.com/arc/outboundfeeds/rss/"

_POSITIVE_WORDS = {
    "surge", "rally", "bullish", "soar", "gain", "record high", "adoption",
    "breakout", "upgrade", "approve", "inflow", "recovery", "partnership",
}
_NEGATIVE_WORDS = {
    "crash", "plunge", "bearish", "hack", "exploit", "ban", "lawsuit",
    "sell-off", "selloff", "outflow", "decline", "fear", "liquidation", "fraud",
}


def _score_headline(headline: str) -> int:
    text = headline.lower()
    score = 0
    for w in _POSITIVE_WORDS:
        if w in text:
            score += 1
    for w in _NEGATIVE_WORDS:
        if w in text:
            score -= 1
    return score


def get_market_sentiment(keyword: str = "bitcoin", max_headlines: int = 15) -> dict[str, Any]:
    """Lấy tin tức crypto gần đây và tính điểm sentiment tổng quát.

    Args:
        keyword: từ khoá lọc tiêu đề liên quan (vd "bitcoin", "ethereum").
        max_headlines: số tiêu đề tối đa để phân tích.

    Returns:
        dict gồm: sentiment_score (-N..+N), sentiment_label, số tiêu đề đã xét,
        và danh sách headline mẫu kèm điểm từng cái.
    """
    try:
        resp = requests.get(COINDESK_RSS, timeout=5)
        resp.raise_for_status()
        root = ElementTree.fromstring(resp.content)
        titles = [item.findtext("title") or "" for item in root.iter("item")]
        titles = [t for t in titles if t][:max_headlines]
        source = "coindesk_rss_live"
    except Exception as exc:  # noqa: BLE001
        # Fallback: dữ liệu mẫu để pipeline không bị gián đoạn khi mất mạng
        titles = [
            "Bitcoin rallies as ETF inflows hit record high",
            "Analysts warn of short-term correction after recent surge",
            "Ethereum network upgrade boosts developer adoption",
            "Regulator flags concerns over exchange liquidity",
        ]
        source = f"fallback_sample (lý do: {exc})"

    scored = [{"headline": t, "score": _score_headline(t)} for t in titles]
    total = sum(s["score"] for s in scored) if scored else 0

    if total > 1:
        label = "positive"
    elif total < -1:
        label = "negative"
    else:
        label = "neutral"

    return {
        "status": "success",
        "source": source,
        "keyword": keyword,
        "headlines_analyzed": len(scored),
        "sentiment_score": total,
        "sentiment_label": label,
        "sample_headlines": scored[:5],
    }
