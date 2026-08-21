import praw
import time
from typing import List, Dict, Any
from config import settings
from nlp.ticker_extractor import TickerExtractor
from nlp.sentiment import FinBERTSentimentScorer

class RedditIngestion:
    def __init__(self, extractor: TickerExtractor, scorer: FinBERTSentimentScorer):
        self.reddit = praw.Reddit(
            client_id=settings.REDDIT_CLIENT_ID,
            client_secret=settings.REDDIT_CLIENT_SECRET,
            user_agent=settings.REDDIT_USER_AGENT
        )
        self.extractor = extractor
        self.scorer = scorer

    def fetch_mentions(self, limit_per_sub: int = 25) -> List[Dict[str, Any]]:
        mentions = []
        for sub_name in settings.SUBREDDITS:
            try:
                subreddit = self.reddit.subreddit(sub_name)
                for post in subreddit.hot(limit=limit_per_sub):
                    full_text = f"{post.title}. {post.selftext}"
                    tickers = self.extractor.extract(full_text)
                    
                    if tickers:
                        sentiment = self.scorer.score_text(full_text)
                        for ticker in tickers:
                            mentions.append({
                                "id": f"reddit_post_{post.id}_{ticker}",
                                "source": f"r/{sub_name}",
                                "ticker": ticker,
                                "text_content": post.title[:300],
                                "sentiment_score": sentiment,
                                "created_utc": int(post.created_utc),
                                "url": f"https://reddit.com{post.permalink}"
                            })
            except Exception as e:
                print(f"[ERROR] Ingesting r/{sub_name}: {e}")
        return mentions
