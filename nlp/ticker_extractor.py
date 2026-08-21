import re
from typing import Set
from config import settings

class TickerExtractor:
    def __init__(self):
        # 1-5 character uppercase ticker regex with optional $ prefix
        self.cashtag_pattern = re.compile(r'\$([A-Z]{1,5})\b')
        self.word_pattern = re.compile(r'\b([A-Z]{2,5})\b')
        self.blacklist = settings.TICKER_BLACKLIST

    def extract(self, text: str) -> Set[str]:
        if not text:
            return set()

        tickers = set()
        
        # Cashtags ($TSLA)
        for match in self.cashtag_pattern.findall(text):
            if match not in self.blacklist:
                tickers.add(match)

        # Standalone uppercase words
        for match in self.word_pattern.findall(text):
            if match not in self.blacklist:
                tickers.add(match)

        return tickers
