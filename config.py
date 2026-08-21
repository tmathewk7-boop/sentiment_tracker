from pydantic_settings import BaseSettings
from typing import List, Set

class Settings(BaseSettings):
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "MarketSentimentBot/1.0"
    
    DATABASE_URL: str = "sqlite:///./sentiment.db"
    SUBREDDITS: List[str] = ["wallstreetbets", "stocks", "investing"]
    
    # Exclude ambiguous abbreviations matching ticker symbols
    TICKER_BLACKLIST: Set[str] = {
        "A", "AI", "ALL", "AM", "AN", "AND", "ANY", "ARE", "AS", "AT", "ATH", "BE", 
        "BIG", "CAN", "CEO", "CFO", "DD", "DO", "DONT", "EST", "EV", "EYE", "FOR", 
        "FREE", "GO", "GOOD", "GROW", "HAS", "HE", "HOLD", "IMO", "IN", "IS", "IT", 
        "ITS", "JOB", "JUST", "K", "LOW", "ME", "NEW", "NEXT", "NO", "NOT", "NOW", 
        "ON", "ONE", "OR", "OUT", "PAY", "PE", "POST", "PUMP", "PUT", "REAL", "RH", 
        "RUN", "SEE", "SELL", "SO", "STAY", "SUB", "TALK", "TEAM", "THE", "TIME", 
        "TOO", "TOP", "TRUE", "TWO", "UP", "US", "USA", "VALE", "VERY", "VS", "WHY", 
        "WIN", "WSB", "YOLO"
    }

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
