"""Step 2: let the AI summarise and tag every article. Saves data/analysed.csv

Version 2 changes (after the quality check of version 1 found 25% wrong answers):
- clearer instructions: a "Not a technology" option, a fixed relevance scale,
  no invented facts about TRUMPF, and say so when the headline is too vague
- competitor news is flagged
- the same story from two websites is only analysed once
- if Google refuses a request (free plan limit), the program waits and tries again
"""

import json
import os
import re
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

You only get a news headline. Use only what the headline says. Do not add facts, numbers or names that are not in it.

Headline: {title}
Source: {source}

Answer with JSON only, using exactly these keys:
- "summary": 1 or 2 short sentences in simple English saying what the headline reports. Do not add details.
- "technology": the main technology in 2 to 5 words. If there is no technology, write the topic.
- "category": one of {categories}
- "maturity": one of {maturity_options}
    "Research" = university or lab work
    "Prototype" = tested or shown, but not yet sold or used in production
    "On the market" = a product or production line already sold or running
    "{not_tech}" = the news is about business, money, rules, trade, supply chains or awards, not about a technology
- "relevance": a number from 1 to 5 for the company:
    5 = a laser or machine process used in battery or EV production
    4 = a production technology for batteries or EVs where lasers or machine tools are likely used
    3 = battery or EV production news without a clear link to lasers, or news about a competitor
    2 = general EV or battery market, policy or trade news
    1 = not related
- "competitor": true if the headline names one of these competitors of the company: {competitors}. Otherwise false.
- "confidence": "high" if the headline is clear enough to judge, "low" if it is too vague (for example only a title like "The Missing Dimension").
- "why_relevant": 1 sentence on why this could matter for the company, or why not. Do not claim anything about the company's own products or plans unless the headline says it.
"""


def short_title(title):
    # "Big news - Website A" and "Big news - Website B" are the same story
    return re.sub(r"\s+-\s+[^-]+$", "", str(title)).strip().lower()


def ask_ai(prompt):
    # Try up to 3 times. The free plan sometimes says "too many requests".
    for attempt in range(1, 4):
        try:
            response = client.models.generate_content(
                model=settings.MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            answer = json.loads(response.text)
            if isinstance(answer, list):          # sometimes the AI wraps its answer in a list
                answer = answer[0] if answer and isinstance(answer[0], dict) else {}
            return answer if isinstance(answer, dict) else {}
        except Exception as error:
            if attempt == 3:
                print(f"   Problem with this article, skipped: {error}")
                return {}
            wait = 20 * attempt
            print(f"   Google said no ({str(error)[:60]}...). Waiting {wait} s and trying again.")
            time.sleep(wait)


df = pd.read_csv("data/articles.csv")
before = len(df)
df["story"] = df["title"].apply(short_title)
df = df.drop_duplicates(subset="story").drop(columns="story").reset_index(drop=True)
print(f"{before} articles, {before - len(df)} duplicate stories removed, {len(df)} left.\n")

maturity_options = settings.MATURITY_LEVELS + [settings.NOT_TECH]

# Every answer is saved at once in this file, so a crash never loses work.
# If you run the program again, it only asks the AI about articles that have no answer yet.
SAVED_ANSWERS = "data/ai_answers.json"
saved = json.load(open(SAVED_ANSWERS, encoding="utf-8")) if os.path.exists(SAVED_ANSWERS) else {}

results = []
for i, row in df.iterrows():
    print(f"[{i + 1}/{len(df)}] {row['title'][:70]}")
    if saved.get(row["title"]):
        print("   already answered, using the saved answer")
        results.append(saved[row["title"]])
        continue
    prompt = PROMPT.format(
        company=settings.COMPANY, topic=settings.TOPIC,
        title=row["title"], source=row["source"],
        categories=settings.CATEGORIES, maturity_options=maturity_options,
        not_tech=settings.NOT_TECH, competitors=", ".join(settings.COMPETITORS),
    )
    answer = ask_ai(prompt)
    results.append(answer)
    if answer:
        saved[row["title"]] = answer
        json.dump(saved, open(SAVED_ANSWERS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    time.sleep(settings.WAIT_SECONDS)

ai = pd.DataFrame(results)
for column in ["summary", "technology", "category", "maturity", "relevance",
               "competitor", "confidence", "why_relevant"]:
    if column not in ai:
        ai[column] = ""
out = pd.concat([df, ai], axis=1)

# Empty columns for your own quality check. Write ok or wrong, and a note.
out["my_check"] = ""
out["my_note"] = ""

out.to_csv("data/analysed.csv", index=False)
failed = (out["summary"].fillna("") == "").sum()
print(f"\nSaved {len(out)} analysed articles to data/analysed.csv ({failed} without an AI answer)")
