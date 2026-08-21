import math
import time
from typing import List, Dict, Any
from database import get_db

class AggregatorEngine:
    @staticmethod
    def calculate_rankings(lookback_hours: int = 24, half_life_hours: float = 12.0) -> List[Dict[str, Any]]:
        now = int(time.time())
        cutoff = now - (lookback_hours * 3600)
        decay_constant = math.log(2) / (half_life_hours * 3600)

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ticker, text_content, sentiment_score, created_utc, url, source
                FROM mentions
                WHERE created_utc >= ?
            """, (cutoff,))
            rows = cursor.fetchall()

        if not rows:
            return []

        ticker_data = {}
        for row in rows:
            ticker = row["ticker"]
            if ticker not in ticker_data:
                ticker_data[ticker] = {
                    "count": 0,
                    "weighted_sentiment_sum": 0.0,
                    "weight_sum": 0.0,
                    "posts": []
                }
            
            # Recency weight decay
            age_seconds = max(0, now - row["created_utc"])
            weight = math.exp(-decay_constant * age_seconds)
            
            ticker_data[ticker]["count"] += 1
            ticker_data[ticker]["weighted_sentiment_sum"] += row["sentiment_score"] * weight
            ticker_data[ticker]["weight_sum"] += weight
            
            if len(ticker_data[ticker]["posts"]) < 3:
                ticker_data[ticker]["posts"].append({
                    "title": row["text_content"],
                    "url": row["url"],
                    "source": row["source"],
                    "sentiment": round(row["sentiment_score"], 2)
                })

        rankings = []
        for ticker, data in ticker_data.items():
            if data["weight_sum"] == 0:
                continue
            avg_sentiment = data["weighted_sentiment_sum"] / data["weight_sum"]
            # Composite score combines volume log-scaling with sentiment direction
            composite_score = avg_sentiment * math.log1p(data["count"])
            
            rankings.append({
                "ticker": ticker,
                "mention_count": data["count"],
                "avg_sentiment": round(avg_sentiment, 3),
                "composite_score": round(composite_score, 3),
                "top_posts": data["posts"]
            })

        return sorted(rankings, key=lambda x: x["composite_score"], reverse=True)
