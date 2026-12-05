"""Step 1: collect news articles from Google News and save them in data/articles.csv"""

import os
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

import feedparser
import pandas as pd

import settings

os.makedirs("data", exist_ok=True)


def google_news_url(phrase):
    query = urllib.parse.quote(f"{phrase} when:{settings.DAYS_BACK}d")
    return f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def clean_html(text):
    # Google News puts small bits of HTML in the summary; remove them.
    import re
    return re.sub(r"<[^>]+>", " ", text or "").replace("&nbsp;", " ").strip()


rows = []
cutoff = datetime.now(timezone.utc) - timedelta(days=settings.DAYS_BACK)

for phrase in settings.SEARCH_TERMS:
    print(f"Searching: {phrase}")
    feed = feedparser.parse(google_news_url(phrase))
    for entry in feed.entries:
        if entry.get("published_parsed"):
            published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            if published < cutoff:
                continue
            date_text = published.strftime("%Y-%m-%d")
        else:
            date_text = ""
        rows.append({
            "date": date_text,
            "title": entry.get("title", ""),
            "source": entry.get("source", {}).get("title", ""),
            "snippet": clean_html(entry.get("summary", "")),
            "link": entry.get("link", ""),
            "search_term": phrase,
        })
    time.sleep(1)

df = pd.DataFrame(rows)
if df.empty:
    print("No articles found. Check your internet connection or try other SEARCH_TERMS.")
    raise SystemExit

# The same article can appear under several search terms; keep it only once.
df = df.drop_duplicates(subset="title")
df = df.sort_values("date", ascending=False).head(settings.MAX_ARTICLES)
df.to_csv("data/articles.csv", index=False)
print(f"\nSaved {len(df)} articles to data/articles.csv")
