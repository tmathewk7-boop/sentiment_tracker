import sqlite3
from datetime import datetime
from contextlib import contextmanager

DB_PATH = "sentiment.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Raw ingested mentions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mentions (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                ticker TEXT NOT NULL,
                text_content TEXT NOT NULL,
                sentiment_score REAL NOT NULL,
                created_utc INTEGER NOT NULL,
                url TEXT NOT NULL,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Aggregated daily/hourly ranks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ticker_snapshots (
                id INTEGER PRIMARY KEY AUTOBACKWARD,
                ticker TEXT NOT NULL,
                snapshot_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                mention_count INTEGER NOT NULL,
                avg_sentiment REAL NOT NULL,
                composite_score REAL NOT NULL
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mentions_ticker ON mentions(ticker);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_mentions_created ON mentions(created_utc);")
