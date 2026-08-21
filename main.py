from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager

from database import init_db, get_db
from nlp.ticker_extractor import TickerExtractor
from nlp.sentiment import FinBERTSentimentScorer
from ingestion.reddit_client import RedditIngestion
from engine.aggregator import AggregatorEngine

extractor = TickerExtractor()
scorer = FinBERTSentimentScorer()
reddit_client = RedditIngestion(extractor, scorer)
templates = Jinja2Templates(directory="templates")

def run_pipeline():
    print("[PIPELINE] Starting ingestion task...")
    mentions = reddit_client.fetch_mentions()
    with get_db() as conn:
        cursor = conn.cursor()
        for m in mentions:
            cursor.execute("""
                INSERT OR IGNORE INTO mentions (id, source, ticker, text_content, sentiment_score, created_utc, url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (m["id"], m["source"], m["ticker"], m["text_content"], m["sentiment_score"], m["created_utc"], m["url"]))
    print(f"[PIPELINE] Ingested {len(mentions)} mentions.")

scheduler = BackgroundScheduler()
scheduler.add_job(run_pipeline, "interval", hours=2)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    rankings = AggregatorEngine.calculate_rankings(lookback_hours=24)
    return templates.TemplateResponse("index.html", {"request": request, "rankings": rankings})

@app.post("/trigger-ingest")
async def manual_trigger():
    run_pipeline()
    return RedirectResponse(url="/", status_code=303)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
