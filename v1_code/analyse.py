"""Step 2: let the AI summarise and tag every article. Saves data/analysed.csv"""

import json
import os
import time

import pandas as pd
from dotenv import load_dotenv
from google import genai

import settings

load_dotenv(".env")  # reads your key from the .env file
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("No API key found. Put GEMINI_API_KEY=your-key in the .env file.")
    raise SystemExit

client = genai.Client(api_key=api_key)

PROMPT = """You are a technology scout for {company}.
Topic being scanned: {topic}

Read this news item. You only have the headline and a short snippet, so do not invent details.

Headline: {title}
Source: {source}
Snippet: {snippet}

Answer with JSON only, using exactly these keys:
- "summary": 2 short sentences in simple English saying what happened.
- "technology": the main technology in 2 to 5 words.
- "category": one of {categories}
- "maturity": one of {maturity}. Use "On the market" only if a product or line is already sold or running in production. Use "Research" for university or lab work.
- "relevance": a number from 1 (not relevant) to 5 (very relevant) for the company.
- "why_relevant": 1 sentence on why this could matter for the company, or why not.
"""

df = pd.read_csv("data/articles.csv")
results = []

for i, row in df.iterrows():
    print(f"[{i + 1}/{len(df)}] {row['title'][:70]}")
    prompt = PROMPT.format(
        company=settings.COMPANY, topic=settings.TOPIC,
        title=row["title"], source=row["source"], snippet=row["snippet"],
        categories=settings.CATEGORIES, maturity=settings.MATURITY_LEVELS,
    )
    try:
        response = client.models.generate_content(
            model=settings.MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        answer = json.loads(response.text)
    except Exception as error:
        print(f"   Problem with this article, skipped: {error}")
        answer = {}
    results.append(answer)
    time.sleep(settings.WAIT_SECONDS)

ai = pd.DataFrame(results)
for column in ["summary", "technology", "category", "maturity", "relevance", "why_relevant"]:
    if column not in ai:
        ai[column] = ""
out = pd.concat([df.reset_index(drop=True), ai], axis=1)

# Empty columns for your own quality check. Write ok or wrong, and a note.
out["my_check"] = ""
out["my_note"] = ""

out.to_csv("data/analysed.csv", index=False)
print(f"\nSaved {len(out)} analysed articles to data/analysed.csv")
